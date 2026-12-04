"""Smurfs and leavers (video chapters 5-6)."""
from scipy import stats

from common import *  # noqa: F403

plt = style()
c = con()
out: dict = {}

# --- smurfs: ranked accounts that start low and win 14 of their first 20 -----------
c.execute("""
CREATE TEMP TABLE first_games AS
SELECT account_id,
       count(*) AS games,
       sum(won::INT) FILTER (k <= 10) AS w10, sum(won::INT) FILTER (k <= 20) AS w20,
       sum(won::INT) FILTER (k > 10 AND k <= 20) AS w11_20, count(*) FILTER (k > 10 AND k <= 20) AS g11_20,
       arg_min(display_rank, k) FILTER (display_rank > 10) AS first_badge,
       min(k) FILTER (display_rank > 10) AS first_badge_game
FROM (SELECT *, row_number() OVER (PARTITION BY account_id ORDER BY start_time, match_id) AS k
      FROM players WHERE match_mode = 'Ranked' AND account_id > 0)
WHERE k <= 20 GROUP BY 1
""")
low = "first_badge IS NOT NULL AND first_badge // 10 <= 4"
r = c.sql(f"""SELECT count(*) FILTER (games = 20) AS accounts_20_games,
                     count(*) FILTER (games = 20 AND {low}) AS low_start,
                     count(*) FILTER (games = 20 AND {low} AND w20 >= 14) AS low_start_14_of_20,
                     count(*) FILTER (games = 20 AND w20 >= 14) AS any_14_of_20
              FROM first_games""").pl().to_dicts()[0]
p14 = float(stats.binom.sf(13, 20, 0.5))
r["luck_expected_low_start"] = r["low_start"] * p14
r["excess"] = r["low_start_14_of_20"] - r["luck_expected_low_start"]
out["smurfs"] = r
print(r, "(video: found 18,718 vs luck 13,200 -> ~5,500 likely smurfs)")
nxt = c.sql("""SELECT w10, count(*) AS accounts, sum(w11_20) / sum(g11_20) AS next10_wr
               FROM first_games WHERE games = 20 GROUP BY 1 ORDER BY 1""").pl()
print(nxt)
out["next10_by_first10"] = nxt.to_dicts()
hot = c.sql("SELECT sum(w11_20) / sum(g11_20) FROM first_games WHERE games = 20 AND w10 >= 7").fetchall()[0][0]
out["next10_wr_after_7plus_of_10"] = hot
print("won >= 7 of first 10 -> next 10 win rate", hot, "(video: about 54%)")
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.plot(nxt["w10"], nxt["next10_wr"] * 100, marker="o", color=BLUE)
ax.axhline(50, color=INK2, lw=1, ls="--"); ax.set_xticks(range(11))
ax.set_title("Ranked: a hot start does carry over, a bit"); ax.set_xlabel("wins in first 10 ranked games"); ax.set_ylabel("win rate in games 11-20, %")
savefig(fig, "05_hot_start")

# --- leavers -------------------------------------------------------------------------
lv = c.sql(f"""SELECT match_mode, count(*) AS games, avg((leavers0 + leavers1 > 0)::INT) AS any_leaver,
                      avg(((leavers0 > 0) <> (leavers1 > 0))::INT) AS one_team_only
               FROM matches WHERE {FULL} GROUP BY 1""").pl()
print(lv, "(video: ranked 1 in 20, standard 1 in 9)")
out["leaver_rate"] = lv.to_dicts()
wr = c.sql(f"""
    SELECT match_mode,
           CASE WHEN t < 600 THEN '0-10' WHEN t < 900 THEN '10-15' WHEN t < 1200 THEN '15-20'
                WHEN t < 1800 THEN '20-30' ELSE '30+' END AS minute, min(t) AS lo,
           count(*) AS n, avg(won) AS short_team_wr
    FROM (SELECT match_mode, coalesce(first_leave0, first_leave1) AS t,
                 ((CASE WHEN leavers0 > 0 THEN 0 ELSE 1 END) = winning_team)::INT AS won
          FROM matches WHERE {FULL} AND (leavers0 > 0) <> (leavers1 > 0))
    GROUP BY 1, 2 ORDER BY 1, lo""").pl()
print(wr)
out["short_team_wr_by_leave_minute"] = wr.drop("lo").to_dicts()
tot = c.sql(f"""SELECT match_mode, avg(((CASE WHEN leavers0 > 0 THEN 0 ELSE 1 END) = winning_team)::INT) AS wr
                FROM matches WHERE {FULL} AND (leavers0 > 0) <> (leavers1 > 0) GROUP BY 1""").fetchall()
out["short_team_wr"] = dict(tot)
print(tot, "(video: ranked 12% overall, 5% if first 10 minutes, under 1 in 5 after minute 30)")
# caveat check: how late relative to the end do people leave? (rage-quits when already lost)
late = c.sql(f"""SELECT match_mode, median(duration_s - coalesce(first_leave0, first_leave1)) / 60 AS median_min_before_end,
                        avg((duration_s - coalesce(first_leave0, first_leave1) < 120)::INT) AS within_2min_of_end
                 FROM matches WHERE {FULL} AND (leavers0 > 0) <> (leavers1 > 0) GROUP BY 1""").pl()
print(late); out["leave_timing"] = late.to_dicts()
fig, ax = plt.subplots(figsize=(7, 3.8))
x = np.arange(5)
for i, mode in enumerate(("Ranked", "Unranked")):
    s = wr.filter(wr["match_mode"] == mode)
    bars = ax.bar(x + (i - 0.5) * 0.38, s["short_team_wr"] * 100, width=0.36, color=MODE_COLOR[mode], label=MODE_LABEL[mode])
    bar_labels(ax, bars, "{:.0f}%")
ax.set_xticks(x, ["0-10", "10-15", "15-20", "20-30", "30+"]); ax.legend()
ax.set_title("Win rate of the team that loses a player"); ax.set_xlabel("minute the first player left")
savefig(fig, "05_leavers")
save("a05_smurfs_leavers", out)
