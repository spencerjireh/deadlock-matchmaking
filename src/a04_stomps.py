"""Stomps, snowballing and comebacks from team soul curves (video chapter 4),
plus the week-by-week one-sided share around the comeback-soul patches (chapter 7)."""
from common import *  # noqa: F403

plt = style()
c = con()
out: dict = {}

# One row per full-lobby match with the minute-20 lead of the eventual winner.
c.execute(f"""
CREATE TEMP TABLE g AS
SELECT match_id, match_mode, start_time, duration_s, winning_team,
       leavers0 + leavers1 AS leavers,
       list_position(ts_s, 1200) AS i20,
       souls0, souls1, ts_s
FROM matches WHERE {FULL} AND souls0 IS NOT NULL
""")
c.execute("""
CREATE TEMP TABLE s AS
SELECT *,
       CASE WHEN i20 IS NOT NULL THEN souls0[i20] END AS a20,
       CASE WHEN i20 IS NOT NULL THEN souls1[i20] END AS b20,
       -- winner minus loser at every sample
       list_transform(range(1, len(ts_s) + 1),
                      lambda i: CASE WHEN winning_team = 0 THEN souls0[i] - souls1[i] ELSE souls1[i] - souls0[i] END) AS wlead
FROM g
""")
c.execute("""
CREATE TEMP TABLE t AS
SELECT *, greatest(a20, b20) / least(a20, b20) - 1 AS lead20,
       (CASE WHEN a20 > b20 THEN 0 ELSE 1 END) = winning_team AS ahead_won,
       list_min(wlead[:len(wlead) - 1]) AS worst_deficit,   -- ignore the final sample
       list_position(wlead, list_min(wlead)) AS worst_i
FROM s
""")

for mode in ("All", "Ranked", "Unranked"):
    w = "" if mode == "All" else f"WHERE match_mode = '{mode}'"
    r = c.sql(f"""
        SELECT count(*) AS games,
               avg((lead20 >= 0.20 AND ahead_won)::INT) AS one_sided,
               avg((lead20 >= 0.20 AND ahead_won AND duration_s < 1500)::INT) AS stomp_lt25,
               avg((duration_s < 1200)::INT) AS over_before_20,
               avg((worst_deficit < 0)::INT) AS winner_was_behind,
               avg((worst_deficit <= -10000)::INT) AS winner_down_10k
        FROM t {w}""").pl().to_dicts()[0]
    out[mode] = r
    print(mode, {k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
print("(video: 1 in 8 one-sided = 12.5%; 1 in 20 stomps; 3 in 4 winners behind at some point; 1 in 5 down 10k+)")

# win rate of the team ahead at minute 20, by lead size
bins = c.sql("""
    SELECT CASE WHEN lead20 < .05 THEN '0-5%' WHEN lead20 < .10 THEN '5-10%' WHEN lead20 < .15 THEN '10-15%'
                WHEN lead20 < .20 THEN '15-20%' WHEN lead20 < .30 THEN '20-30%' ELSE '30%+' END AS bin,
           min(lead20) AS lo, count(*) AS n, avg(ahead_won::INT) AS ahead_wr
    FROM t WHERE i20 IS NOT NULL AND a20 <> b20 GROUP BY 1 ORDER BY lo""").pl()
print(bins)
out["ahead_wr_by_lead20"] = bins.drop("lo").to_dicts()
thr = c.sql("""SELECT avg(ahead_won::INT) FILTER (lead20 >= 0.15) AS ge15, avg(ahead_won::INT) FILTER (lead20 >= 0.20) AS ge20,
                      avg(ahead_won::INT) FILTER (lead20 >= 1/0.85 - 1) AS behind15pct, avg(ahead_won::INT) FILTER (lead20 >= 0.25) AS behind20pct
               FROM t WHERE i20 IS NOT NULL""").pl().to_dicts()[0]
out["thresholds"] = thr
print("ahead team win rate at lead thresholds:", thr, "(video: 15% behind -> lose 9 in 10; 20% behind -> win 1 in 30)")

fig, ax = plt.subplots(figsize=(6.5, 3.8))
bars = ax.bar(bins["bin"], bins["ahead_wr"] * 100, width=0.6, color=BLUE)
bar_labels(ax, bars, "{:.0f}%")
ax.set_ylim(40, 105); ax.axhline(50, color=AXIS, lw=1)
ax.set_title("Ahead on souls at minute 20: how often that team wins"); ax.set_xlabel("size of the soul lead at minute 20")
savefig(fig, "04_lead20_winrate")

# finer curve: win prob vs lead at several minutes (snowball map)
curve = c.sql("""
    WITH u AS (SELECT match_id, winning_team, unnest(ts_s) AS ts, unnest(souls0) AS a, unnest(souls1) AS b FROM g)
    SELECT ts // 60 AS minute, round((greatest(a, b) / least(a, b) - 1) * 50) / 50 AS lead,
           count(*) AS n, avg(((CASE WHEN a > b THEN 0 ELSE 1 END) = winning_team)::INT) AS wr
    FROM u WHERE ts IN (360, 540, 900, 1200, 1500, 1800, 2400) AND a <> b AND least(a, b) > 0
    GROUP BY 1, 2 HAVING count(*) >= 2000 ORDER BY 1, 2""").pl()
fig, ax = plt.subplots(figsize=(7, 4))
blues = ["#b7d3f6", "#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#104281", "#0d366b"]
for col, (minute, sdf) in zip(blues, curve.group_by("minute", maintain_order=True)):
    sdf = sdf.filter(sdf["lead"] <= 0.6)
    ax.plot(sdf["lead"] * 100, sdf["wr"] * 100, color=col, label=f"min {minute[0]}")
ax.set_title("How much is a soul lead worth, and when?")
ax.set_xlabel("soul lead, %"); ax.set_ylabel("leading team's win rate, %"); ax.legend(ncol=2, title="lead measured at")
savefig(fig, "04_snowball_curves")
out["snowball_curves"] = curve.to_dicts()

# biggest comebacks with nobody leaving
top = c.sql("""SELECT match_id, match_mode, start_time, duration_s / 60 AS minutes, -worst_deficit AS deficit,
                      ts_s[worst_i] / 60 AS at_minute
               FROM t WHERE leavers = 0 ORDER BY worst_deficit LIMIT 10""").pl()
print(top)
out["biggest_comebacks"] = [{k: (str(v) if k == "start_time" else v) for k, v in r.items()} for r in top.to_dicts()]

# distribution of the winner's worst deficit
dd = c.sql("""SELECT least(-worst_deficit, 60000) // 2500 * 2500 AS deficit, count(*) AS n
              FROM t WHERE worst_deficit < 0 GROUP BY 1 ORDER BY 1""").pl()
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.bar(dd["deficit"] / 1000 + 1.25, dd["n"] / out["All"]["games"] * 100, width=2.2, color=AQUA)
ax.set_title("How far behind were eventual winners at their worst?"); ax.set_xlabel("largest soul deficit of the winning team, thousands (60k+ pooled)")
ax.set_ylabel("% of all games")
savefig(fig, "04_comeback_deficit")

# week by week (chapter 7)
wk = c.sql("""SELECT date_trunc('week', start_time AT TIME ZONE 'UTC') AS week, match_mode, count(*) AS n,
                     avg((lead20 >= 0.20 AND ahead_won)::INT) AS one_sided,
                     avg((worst_deficit < 0)::INT) AS winner_was_behind,
                     avg(duration_s) / 60 AS minutes
              FROM t GROUP BY 1, 2 HAVING count(*) > 5000 ORDER BY 1, 2""").pl()
out["weekly"] = [{**r, "week": str(r["week"])} for r in wk.to_dicts()]
import datetime as dt
fig, ax = plt.subplots(figsize=(9, 4))
for mode in ("Unranked", "Ranked"):
    sdf = wk.filter(wk["match_mode"] == mode)
    ax.plot(sdf["week"], sdf["one_sided"] * 100, color=MODE_COLOR[mode], marker="o", ms=4, label=MODE_LABEL[mode])
for day, lab in ((dt.datetime(2026, 9, 16), "Sep 16: comeback souls cut"), (dt.datetime(2026, 10, 30), "Oct 30: comeback bonus raised")):
    ax.axvline(day, color=INK2, lw=1, ls="--"); ax.text(day, ax.get_ylim()[1], " " + lab, fontsize=8, color=INK2, va="top")
ax.set_title("One-sided games, week by week", pad=22); ax.set_ylabel("% of games")
ax.text(0, 1.02, "Share of games where one team led by 20%+ souls at minute 20 and won", transform=ax.transAxes, fontsize=9, color=INK2); ax.legend(loc="upper left")
savefig(fig, "04_one_sided_weekly")
print(wk.filter(wk["match_mode"] == "Ranked").select("week", "n", "one_sided"))
save("a04_stomps", out)
