"""EDA: what is in the data set? Coverage, volume, durations, ranks."""
from common import *  # noqa: F403

plt = style()
c = con()
out = {}

tot = c.sql(f"""SELECT match_mode, count(*) AS matches, count(*) FILTER ({FULL}) AS full_lobbies,
                       min(start_time) AS first, max(start_time) AS last,
                       avg(duration_s) / 60 AS mean_min, median(duration_s) / 60 AS median_min
                FROM matches GROUP BY 1 ORDER BY 2 DESC""").pl()
print(tot)
n_matches = int(tot["matches"].sum())
n_players = c.sql("SELECT count(DISTINCT account_id) FROM players WHERE account_id > 0").fetchall()[0][0]
by_mode_players = dict(c.sql("SELECT match_mode, count(DISTINCT account_id) FROM players WHERE account_id>0 GROUP BY 1").fetchall())
print(f"matches {n_matches:,}  players {n_players:,}  ")
out.update(matches=n_matches, players=n_players, players_by_mode=by_mode_players,
           by_mode={r["match_mode"]: {k: r[k] for k in ("matches", "full_lobbies", "mean_min", "median_min")}
                    for r in tot.iter_rows(named=True)},
           ranked_share=float(tot.filter(tot["match_mode"] == "Ranked")["matches"][0] / n_matches))
print("ranked share", out["ranked_share"])

# daily volume
d = c.sql("""SELECT date_trunc('day', start_time AT TIME ZONE 'UTC') AS day, match_mode, count(*) AS n
             FROM matches GROUP BY 1, 2 ORDER BY 1""").pl()
out["daily"] = [{"day": str(r["day"])[:10], "match_mode": r["match_mode"], "n": r["n"]} for r in d.to_dicts()]
rng_ = c.sql("SELECT min(start_time), max(start_time) FROM matches").fetchall()[0]
out["first_match"], out["last_match"] = str(rng_[0]), str(rng_[1])
fig, ax = plt.subplots(figsize=(9, 3.6))
for mode in ("Unranked", "Ranked"):
    s = d.filter(d["match_mode"] == mode)
    ax.plot(s["day"], s["n"] / 1e3, color=MODE_COLOR[mode], label=MODE_LABEL[mode])
ax.set_title("Matches per day since the July 30 matchmaking update")
ax.set_ylabel("thousand matches / day")
ax.legend()
savefig(fig, "01_daily_volume")

# games per player (log-log survival)
g = c.sql("""SELECT match_mode, n, count(*) AS players FROM (
               SELECT match_mode, account_id, count(*) AS n FROM players WHERE account_id>0 GROUP BY 1,2)
             GROUP BY 1, 2 ORDER BY 1, 2""").pl()
fig, ax = plt.subplots(figsize=(6.5, 4))
for mode in ("Unranked", "Ranked"):
    s = g.filter(g["match_mode"] == mode)
    n, p = s["n"].to_numpy(), s["players"].to_numpy()
    surv = p[::-1].cumsum()[::-1] / p.sum()
    ax.plot(n, surv, color=MODE_COLOR[mode], label=MODE_LABEL[mode])
    out[f"median_games_{mode}"] = float(n[np.searchsorted(-surv, -0.5)])
    out[f"share_players_ge100_{mode}"] = float(surv[min(np.searchsorted(n, 100), len(n) - 1)])
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_title("Share of players with at least N games")
ax.set_xlabel("games played since July 30"); ax.legend()
savefig(fig, "01_games_per_player")

# duration distribution
dur = c.sql(f"""SELECT match_mode, (duration_s // 60) AS m, count(*) AS n FROM matches
               WHERE {FULL} GROUP BY 1, 2 ORDER BY 1, 2""").pl()
fig, ax = plt.subplots(figsize=(7, 3.6))
for mode in ("Unranked", "Ranked"):
    s = dur.filter(dur["match_mode"] == mode)
    ax.plot(s["m"], s["n"] / s["n"].sum() * 100, color=MODE_COLOR[mode], label=MODE_LABEL[mode])
ax.set_xlim(0, 80); ax.set_title("Match length"); ax.set_xlabel("minutes"); ax.set_ylabel("% of matches"); ax.legend()
savefig(fig, "01_duration")

# ranked rank distribution by season
r = c.sql("""SELECT rank_interval AS season, subrank, count(*) AS n FROM players
             WHERE match_mode='Ranked' AND subrank IS NOT NULL GROUP BY 1,2 ORDER BY 1,2""").pl()
fig, ax = plt.subplots(figsize=(8, 3.6))
for season, col in ((1, BLUE), (2, AQUA)):
    s = r.filter(r["season"] == season)
    if len(s):
        ax.plot(s["subrank"], s["n"] / s["n"].sum() * 100, color=col, label=f"Season {season}")
tiers = ["Initiate", "Seeker", "Acolyte", "Sentinel", "Mystic", "Ritualist", "Emissary", "Oracle", "Phantom", "Ascendant", "Eternus"]
ax.set_xticks([i * 6 + 3.5 for i in range(11)], tiers, rotation=30, ha="right")
ax.set_title("Rank of players in Ranked games (player-games)"); ax.set_ylabel("% of player-games"); ax.legend()
savefig(fig, "01_rank_distribution")

# win rate of team 0 / side balance, and outcome flags
side = c.sql(f"SELECT match_mode, avg((winning_team=0)::INT) AS team0_wr FROM matches WHERE {FULL} GROUP BY 1").fetchall()
out["team0_winrate"] = dict(side)
seasons = c.sql("""SELECT rank_interval, min(start_time), max(start_time), count(*) FROM matches
                   WHERE match_mode='Ranked' GROUP BY 1 ORDER BY 1""").fetchall()
out["seasons"] = [[s[0], str(s[1]), str(s[2]), s[3]] for s in seasons]
print(side, seasons)
save("a01_overview", out)
