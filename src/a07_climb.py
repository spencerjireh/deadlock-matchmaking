"""Can you climb? Rank points, win-streak bonuses, demotion shields (video chapter 8).
Season 2 = rank_interval 2."""
from common import *  # noqa: F403

plt = style()
c = con()
out: dict = {}
S2 = "match_mode = 'Ranked' AND rank_interval = 2 AND account_id > 0"
PLACED = f"{S2} AND calibration_games = 0 AND subrank IS NOT NULL AND player_match_outcome IN ('Win', 'Loss')"

# what a win pays, by win streak going in
win = c.sql(f"""SELECT least(win_streak_before, 6) AS streak, count(*) AS n, avg(flat_after - flat_before) AS gained,
                       mode(flat_after - flat_before) AS typical
                FROM players WHERE {PLACED} AND won GROUP BY 1 ORDER BY 1""").pl()
print(win, "(video: 350, then +70/+90/+110/+130 bonus: 420, 440, 460, 480)")
out["win_points_by_streak"] = win.to_dicts()

loss = c.sql(f"""SELECT count(*) AS losses, avg(desired_change) AS without_shields, avg(flat_after - flat_before) AS actual,
                        avg(shield_used::INT) AS shield_used_share,
                        avg((flat_after - flat_before > desired_change)::INT) AS softened_share
                 FROM players WHERE {PLACED} AND NOT won""").pl().to_dicts()[0]
print(loss, "(video: -331 without shields, -217 actual, shields on 36% of losses)")
out["loss_points"] = loss
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
bars = axes[0].bar(["none", "1", "2", "3", "4", "5", "6+"][: len(win)], win["gained"], width=0.6, color=AQUA)
bar_labels(axes[0], bars, "+{:.0f}"); axes[0].set_title("Season 2: what a ranked win pays"); axes[0].set_xlabel("wins in a row going in")
bars = axes[1].bar(["without shields", "what you actually lose"], [loss["without_shields"], loss["actual"]], width=0.5, color=[MUTED, RED])
bar_labels(axes[1], bars, "{:.0f}"); axes[1].set_title("Season 2: what a ranked loss costs")
savefig(fig, "07_points")

# flat progress -> sub-rank boundaries, learned from the data
bounds = c.sql(f"""SELECT subrank, quantile_cont(flat_before, 0.005) AS lo, count(*) AS n
                   FROM players WHERE {PLACED} GROUP BY 1 HAVING count(*) > 500 ORDER BY 1""").pl()
out["subrank_floor_points"] = bounds.to_dicts()
print(bounds.head(8))
c.register("bounds", bounds.to_arrow())

# season records
c.execute(f"""
CREATE TEMP TABLE season AS
SELECT account_id, count(*) AS games, sum(won::INT) AS wins,
       arg_min(flat_before, (start_time, match_id)) AS start_pts,
       arg_max(flat_after, (start_time, match_id)) AS end_pts,
       arg_min(subrank, (start_time, match_id)) AS start_sub,
       sum(CASE WHEN won THEN 350 ELSE -350 END) AS plain_pts,
       sum(CASE WHEN won THEN 350 ELSE desired_change END) AS no_bonus_no_shield_pts
FROM players WHERE {PLACED} GROUP BY 1
""")
c.execute("""CREATE TEMP TABLE s2 AS
    SELECT s.*, wins * 1.0 / games AS wr,
           (SELECT max(subrank) FROM bounds b WHERE b.lo <= s.end_pts) AS end_sub
    FROM season s""")
rec = c.sql("""
    SELECT CASE WHEN wr < 0.45 THEN 'under 45%' WHEN wr < 0.48 THEN '45 to 48%' WHEN wr < 0.50 THEN '48 to 50%'
                WHEN wr < 0.52 THEN '50 to 52%' WHEN wr < 0.55 THEN '52 to 55%' ELSE '55%+' END AS record, min(wr) AS lo,
           count(*) AS players,
           avg((end_sub > start_sub)::INT) AS ranked_up, avg((end_pts > start_pts)::INT) AS gained_points,
           avg((plain_pts > 0)::INT) AS would_gain_flat_350, avg(end_pts - start_pts) AS mean_points
    FROM s2 WHERE games >= 20 GROUP BY 1 ORDER BY lo""").pl()
print(rec, "(video: under 45% -> 28% ranked up; 45-48% -> 78%; 48-50% -> 91%; 50-52% -> 95-98%)")
out["ranked_up_by_record"] = rec.drop("lo").to_dicts()
losing = c.sql("""SELECT count(*) AS players, avg((end_sub > start_sub)::INT) AS ranked_up, avg((end_pts > start_pts)::INT) AS gained_points
                  FROM s2 WHERE games >= 20 AND wins * 2 < games""").pl().to_dicts()[0]
out["losing_record"] = losing
print("losing record:", losing, "(video: more than half still ranked up)")
fig, ax = plt.subplots(figsize=(7.5, 3.8))
x = np.arange(len(rec))
bars = ax.bar(x - 0.2, rec["ranked_up"] * 100, width=0.38, color=BLUE, label="finished at a higher sub-rank")
bar_labels(ax, bars, "{:.0f}%")
bars = ax.bar(x + 0.2, rec["would_gain_flat_350"] * 100, width=0.38, color=MUTED, label="would have gained points with a flat 350 per win or loss")
bar_labels(ax, bars, "{:.0f}%")
ax.set_xticks(x, rec["record"]); ax.legend(loc="upper left"); ax.set_ylim(0, 140); ax.set_yticks(range(0, 101, 20))
ax.set_title("Season 2: who ranked up, by season win rate (20+ games)")
savefig(fig, "07_ranked_up_by_record")

# 48-game stretches at 60%+: first 48 placed games
st = c.sql(f"""
    SELECT count(*) AS stretches, avg((gain > 0)::INT) AS gained_points, avg((end_sub > start_sub)::INT) AS ranked_up, avg(gain) AS mean_gain
    FROM (SELECT account_id, sum(won::INT) AS w,
                 arg_max(flat_after, k) - arg_min(flat_before, k) AS gain,
                 arg_min(subrank, k) AS start_sub,
                 (SELECT max(subrank) FROM bounds b WHERE b.lo <= arg_max(flat_after, k)) AS end_sub
          FROM (SELECT *, row_number() OVER (PARTITION BY account_id ORDER BY start_time, match_id) AS k FROM players WHERE {PLACED})
          WHERE k <= 48 GROUP BY 1 HAVING count(*) = 48)
    WHERE w >= 29""").pl().to_dicts()[0]
out["first_48_at_60pct"] = st
print(st, "(video: 8,751 stretches, 100% ranked up, about +7,000 points)")

# break-even win rate implied by the point system
be = c.sql(f"""SELECT avg(flat_after - flat_before) FILTER (won) AS avg_win, avg(flat_after - flat_before) FILTER (NOT won) AS avg_loss
               FROM players WHERE {PLACED}""").fetchall()[0]
out["break_even_wr"] = -be[1] / (be[0] - be[1])
print(f"avg win {be[0]:.0f}, avg loss {be[1]:.0f} -> break-even win rate {out['break_even_wr']:.3f}")
save("a07_climb", out)
