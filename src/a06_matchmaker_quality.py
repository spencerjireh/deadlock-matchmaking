"""Did the matchmaker itself change? Rank gap by week, region and hour; heroes on the
losing side of ranked stomps (video chapter 7)."""
import json
import urllib.request

from common import *  # noqa: F403

plt = style()
c = con()
out: dict = {}
RANKED = f"match_mode = 'Ranked' AND {FULL} AND n_ranked_players >= 10"

# weekly rank gap
wk = c.sql(f"""SELECT date_trunc('week', start_time AT TIME ZONE 'UTC') AS week, count(*) AS n,
                      avg(abs(rank0 - rank1)) AS gap, avg((abs(rank0 - rank1) <= 1)::INT) AS within_one
               FROM matches WHERE {RANKED} GROUP BY 1 HAVING count(*) > 3000 ORDER BY 1""").pl()
print(wk)
out["weekly_gap"] = [{**r, "week": str(r["week"])} for r in wk.to_dicts()]
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(wk["week"], wk["gap"], marker="o", ms=4, color=BLUE); ax.set_ylim(0, None)
ax.set_title("Ranked: average gap between team ranks, week by week"); ax.set_ylabel("sub-ranks")
savefig(fig, "06_gap_weekly")

# within-lobby spread (how wide is the skill band the matchmaker accepts?)
sp = c.sql(f"""SELECT date_trunc('week', m.start_time AT TIME ZONE 'UTC') AS week, avg(s.spread) AS spread, avg(s.sd) AS sd
               FROM (SELECT match_id, max(subrank) - min(subrank) AS spread, stddev_pop(subrank) AS sd
                     FROM players WHERE match_mode = 'Ranked' AND subrank IS NOT NULL GROUP BY 1 HAVING count(*) >= 10) s
               JOIN matches m USING (match_id) GROUP BY 1 HAVING count(*) > 3000 ORDER BY 1""").pl()
out["weekly_lobby_spread"] = [{**r, "week": str(r["week"])} for r in sp.to_dicts()]
print(sp)

# region
REGION = """CASE WHEN region LIKE 'us_%' THEN 'North America'
                 WHEN region IN ('south_america', 'argentina', 'chile', 'peru') THEN 'South America'
                 WHEN region IN ('australia') THEN 'Oceania'
                 WHEN region IN ('hong_kong', 'asia', 'japan', 'seoul') THEN 'Asia'
                 WHEN region IN ('dubai', 'dpkt-fujairah') THEN 'Middle East'
                 WHEN region = 'south_africa' THEN 'Africa' ELSE 'Europe' END"""
c.execute(f"""CREATE TEMP TABLE mr AS
    SELECT m.*, {REGION} AS reg
    FROM matches m JOIN (SELECT match_id, any_value(cluster_id) AS cluster_id FROM read_parquet('{DER}/match_cluster.parquet') GROUP BY 1) mc USING (match_id)
    JOIN (SELECT cluster_id, any_value(region) AS region FROM read_parquet('{DER}/server_clusters.parquet') GROUP BY 1) sc USING (cluster_id)
    WHERE {FULL}""")
cov = c.sql(f"SELECT (SELECT count(*) FROM mr) * 1.0 / (SELECT count(*) FROM matches WHERE {FULL})").fetchall()[0][0]
out["region_coverage"] = cov
reg = c.sql("""SELECT reg, count(*) AS matches, count(*) FILTER (match_mode = 'Ranked' AND n_ranked_players >= 10) AS ranked,
                      avg(abs(rank0 - rank1)) FILTER (match_mode = 'Ranked' AND n_ranked_players >= 10) AS gap
               FROM mr GROUP BY 1 ORDER BY gap""").pl()
print("region coverage", cov); print(reg, "(video: NA 0.26, Europe 0.29, Asia 0.65, South America 0.70, Oceania 0.73)")
out["region_gap"] = reg.to_dicts()
fig, ax = plt.subplots(figsize=(7, 3.6))
bars = ax.bar(reg["reg"], reg["gap"], width=0.6, color=BLUE); bar_labels(ax, bars, "{:.2f}")
ax.set_title("Ranked: how far apart are the teams, by server region"); ax.set_ylabel("mean gap, sub-ranks")
savefig(fig, "06_gap_region")

# hour of day (local, rough per-region UTC offsets)
OFF = {"North America": -6, "Europe": 1, "Asia": 8, "South America": -3, "Oceania": 10}
frames = []
for rname, off in OFF.items():
    h = c.sql(f"""SELECT (hour(start_time AT TIME ZONE 'UTC') + {off} + 24) % 24 AS h, count(*) AS n, avg(abs(rank0 - rank1)) AS gap
                  FROM mr WHERE reg = '{rname}' AND match_mode = 'Ranked' AND n_ranked_players >= 10 GROUP BY 1 ORDER BY 1""").pl()
    frames.append((rname, h))
fig, ax = plt.subplots(figsize=(8, 3.8))
for (rname, h), col in zip(frames, (BLUE, ORANGE, AQUA, YELLOW, MAGENTA)):
    ax.plot(h["h"], h["gap"], color=col, label=rname)
    out.setdefault("hour_gap", {})[rname] = h.to_dicts()
ax.set_xticks(range(0, 24, 3)); ax.set_ylim(0, None); ax.legend(ncol=3)
ax.set_title("Ranked: team rank gap by local hour of day"); ax.set_xlabel("approximate local hour"); ax.set_ylabel("mean gap, sub-ranks")
savefig(fig, "06_gap_hour")
na = dict(zip(frames[0][1]["h"], frames[0][1]["gap"]))
print("NA gap at 18h", na.get(18), "at 5h", na.get(5), "(video: 0.30 at 6pm vs 0.47 at 5am)")

# heroes on the losing side of ranked stomps
heroes = {h["id"]: h["name"] for h in json.load(urllib.request.urlopen(
    urllib.request.Request("https://api.deadlock-api.com/v1/assets/heroes", headers={"User-Agent": "curl/8"})))}
hs = c.sql(f"""
    WITH st AS (
        SELECT match_id, winning_team FROM matches
        WHERE {RANKED} AND list_position(ts_s, 1200) IS NOT NULL
          AND (CASE WHEN winning_team = 0 THEN souls0[list_position(ts_s, 1200)] / souls1[list_position(ts_s, 1200)]
                    ELSE souls1[list_position(ts_s, 1200)] / souls0[list_position(ts_s, 1200)] END) >= 1.2)
    SELECT p.hero_id, count(*) AS picks,
           count(*) FILTER (st.match_id IS NOT NULL AND p.team <> st.winning_team) AS stomped,
           avg(p.won::INT) AS wr
    FROM players p JOIN (SELECT match_id FROM matches WHERE {RANKED} AND list_position(ts_s, 1200) IS NOT NULL) ok USING (match_id)
    LEFT JOIN st USING (match_id) GROUP BY 1 HAVING count(*) > 20000""").pl()
hs = hs.with_columns((hs["stomped"] / hs["picks"]).alias("stomped_rate")).sort("stomped_rate", descending=True)
hs = hs.with_columns(hs["hero_id"].map_elements(lambda i: heroes.get(i, str(i)), return_dtype=str).alias("hero"))
print(hs.head(8), "(video: Baba, Nurse Harrow, Solomon, Violet, Deadman Danny)")
out["stomped_heroes"] = hs.select("hero", "picks", "stomped_rate", "wr").to_dicts()
top = hs.head(15)
fig, ax = plt.subplots(figsize=(6.5, 4.5))
ax.barh(top["hero"][::-1], top["stomped_rate"][::-1] * 100, height=0.6, color=BLUE)
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.set_title("Ranked: share of a hero's games spent on the losing side of a one-sided game"); ax.set_xlabel("% of that hero's ranked games")
savefig(fig, "06_stomped_heroes")
save("a06_matchmaker_quality", out)
