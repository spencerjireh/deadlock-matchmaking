"""'My team is always worse', loser's-queue teammates, new players, and how
predictable a game is from the lobby (video chapter 3)."""
from common import *  # noqa: F403

plt = style()
c = con()
out: dict = {}

# --- Ranked lobbies where all 12 players have a visible rank ---------------------
c.execute(f"""
CREATE TEMP TABLE rk AS
SELECT p.match_id, p.account_id, p.team, p.won, p.subrank,
       row_number() OVER (PARTITION BY p.match_id ORDER BY p.subrank DESC, hash(p.account_id, p.match_id)) AS pos,
       m.rank0, m.rank1, m.winning_team,
       (sum(p.subrank) OVER tw - p.subrank) / nullif(count(*) OVER tw - 1, 0) AS mates,
       (sum(p.subrank) OVER mw - sum(p.subrank) OVER tw) / nullif(count(*) OVER mw - count(*) OVER tw, 0) AS enemies,
       max(p.subrank) OVER mw AS mx, min(p.subrank) OVER mw AS mn
FROM players p JOIN matches m USING (match_id)
WHERE m.match_mode = 'Ranked' AND {FULL} AND m.n_ranked_players >= 10 AND p.subrank IS NOT NULL
WINDOW tw AS (PARTITION BY p.match_id, p.team), mw AS (PARTITION BY p.match_id)
""")
c.execute("""CREATE TEMP TABLE rk2 AS SELECT *, count(*) FILTER (subrank = mx) OVER (PARTITION BY match_id) AS n_top,
                    count(*) FILTER (subrank = mn) OVER (PARTITION BY match_id) AS n_bottom FROM rk""")
pos = c.sql("""
    SELECT pos, count(*) AS n,
           avg(CASE WHEN mates < enemies THEN 1.0 WHEN mates = enemies THEN 0.5 ELSE 0.0 END) AS team_weaker,
           avg(CASE WHEN (CASE WHEN team = 0 THEN rank0 - rank1 ELSE rank1 - rank0 END) < 0 THEN 1.0
                    WHEN rank0 = rank1 THEN 0.5 ELSE 0.0 END) AS team_weaker_incl_you,
           avg(won::INT) AS wr
    FROM rk GROUP BY 1 ORDER BY 1""").pl()
print(pos)
out["team_weaker_by_rank_order"] = pos.to_dicts()
print("(video: best player's team is weaker 88%, 3rd 70%, 6th 57%, 7th 40%, 9th 37%, 12th 11%)")
worst_on_best = c.sql("""SELECT avg((a.team = b.team)::INT) FROM rk2 a JOIN rk2 b USING (match_id) WHERE a.pos = 1 AND b.pos = 12 AND a.n_top = 1 AND b.n_bottom = 1""").fetchall()[0][0]
out["worst_player_on_best_players_team"] = worst_on_best
print("worst player lands on the best player's team:", worst_on_best, "(video: 4 in 5)")

fig, ax = plt.subplots(figsize=(7, 3.8))
bars = ax.bar(pos["pos"], pos["team_weaker"] * 100, width=0.7, color=[RED if v > 0.5 else AQUA for v in pos["team_weaker"]])
bar_labels(ax, bars, "{:.0f}%")
ax.axhline(50, color=INK2, lw=1, ls="--"); ax.set_xticks(range(1, 13))
ax.set_title("Ranked: how often are your five teammates lower-rated than the enemy six?"); ax.set_xlabel("your rank order in the lobby (1 = highest rank)")
savefig(fig, "03_team_weaker_by_position")

# --- does the higher-rated team win? ---------------------------------------------
gap = c.sql(f"""
    SELECT CASE WHEN g < 0.5 THEN 'under 0.5' WHEN g < 1 THEN '0.5 to 1' WHEN g < 2 THEN '1 to 2'
                WHEN g < 3 THEN '2 to 3' WHEN g < 5 THEN '3 to 5' ELSE '5+' END AS gap, min(g) AS lo,
           count(*) AS n, avg(better_won) AS better_wr
    FROM (SELECT abs(rank0 - rank1) AS g, ((rank1 > rank0)::INT = winning_team)::INT AS better_won
          FROM matches WHERE match_mode = 'Ranked' AND {FULL} AND n_ranked_players >= 10 AND rank0 <> rank1)
    GROUP BY 1 ORDER BY lo""").pl()
print(gap)
out["better_team_wr_by_gap"] = gap.drop("lo").to_dicts()
summ = c.sql(f"""SELECT count(*) AS n, avg((abs(rank0-rank1) <= 1)::INT) AS within_one, avg(abs(rank0-rank1)) AS mean_gap,
                        avg(CASE WHEN rank0 = rank1 THEN NULL ELSE ((rank1 > rank0)::INT = winning_team)::INT END) AS better_wr
                 FROM matches WHERE match_mode='Ranked' AND {FULL} AND n_ranked_players >= 10""").pl().to_dicts()[0]
out["ranked_team_gap"] = summ
print(summ, "(video: 95% within one sub-rank; higher-rated team wins 50.7%; most lopsided ~59%)")
fig, ax = plt.subplots(figsize=(6.5, 3.8))
bars = ax.bar(gap["gap"], gap["better_wr"] * 100, width=0.6, color=BLUE)
bar_labels(ax, bars, "{:.1f}%"); ax.set_ylim(45, 70); ax.axhline(50, color=INK2, lw=1, ls="--")
ax.set_title("Ranked: does the higher-rated team win?"); ax.set_xlabel("gap between team average ranks, sub-ranks")
savefig(fig, "03_better_team_winrate")

# --- loser's queue: are ranked teammates worse after a win streak? -----------------
d = load_seq("Ranked")
ordm = np.argsort(d["match"], kind="stable")
ms = d["match"][ordm]; sr = d["subrank"][ordm].astype(float); tm = d["team"][ordm]
mstart = np.flatnonzero(np.r_[True, ms[1:] != ms[:-1]]); msize = np.diff(np.r_[mstart, len(ms)])
has = sr > 0
rep = lambda x: np.repeat(np.add.reduceat(x, mstart), msize)
tot_s, tot_c = rep(np.where(has, sr, 0)), rep(has.astype(int))
t1_s, t1_c = rep(np.where(has & (tm == 1), sr, 0)), rep((has & (tm == 1)).astype(int))
own_s = np.where(tm == 1, t1_s, tot_s - t1_s); own_c = np.where(tm == 1, t1_c, tot_c - t1_c)
mates = np.full(len(ms), np.nan); enemies = np.full(len(ms), np.nan)
okm = (tot_c >= 10) & has & (np.repeat(msize, msize) == 12)
okm &= (own_c >= 2) & (tot_c - own_c >= 1)
mates[okm] = (own_s[okm] - sr[okm]) / (own_c[okm] - 1); enemies[okm] = (tot_s[okm] - own_s[okm]) / (tot_c[okm] - own_c[okm])
M = np.empty(len(ms)); E = np.empty(len(ms)); M[ordm] = mates; E[ordm] = enemies
streak = d["streak"]; own = np.where(d["subrank"] > 0, d["subrank"], np.nan).astype(float)
base = np.nanmean(M - E)
out["losers_queue"] = {"baseline_mates_minus_enemies": float(base)}
for name, mask in {"5+ losses": streak <= -5, "3-4 losses": (streak <= -3) & (streak > -5), "3-4 wins": (streak >= 3) & (streak < 5), "5+ wins": streak >= 5}.items():
    v = float(np.nanmean((M - E)[mask])); vm = float(np.nanmean((M - own)[mask]))
    out["losers_queue"][name] = {"mates_minus_enemies": v, "mates_minus_you": vm, "n": int(np.isfinite(M[mask]).sum())}
    print(f"ranked, after {name}: teammates minus enemies {v:+.3f} sub-ranks (all games {base:+.3f}); teammates minus you {vm:+.3f}")
print("(video: after a ranked win streak teammates are 0.01 sub-rank worse)")
del d

# --- brand new players in Standard -------------------------------------------------
prior = DER / "prior_games.parquet"
pj = f"LEFT JOIN read_parquet('{prior}') pr USING (account_id)" if prior.exists() else ""
pcol = "coalesce(pr.prior_games, 0)" if prior.exists() else "0"
out["prior_history_used"] = prior.exists()
c.execute(f"""
CREATE TEMP TABLE exp AS
SELECT p.match_id, p.team, p.won,
       {pcol} + row_number() OVER (PARTITION BY p.account_id ORDER BY p.start_time, p.match_id) - 1 AS games_before
FROM players p {pj}
WHERE p.account_id > 0
""")
c.execute(f"""
CREATE TEMP TABLE lob AS
SELECT e.match_id, any_value(m.winning_team) AS winning_team,
       count(*) FILTER (e.team = 0 AND games_before < 10) AS new0,
       count(*) FILTER (e.team = 1 AND games_before < 10) AS new1,
       max(games_before) AS max_exp, min(games_before) AS min_exp
FROM exp e JOIN matches m USING (match_id)
WHERE m.match_mode = 'Unranked' AND {FULL}
GROUP BY 1 HAVING count(*) = 12
""")
nw = c.sql("""
    SELECT diff, count(*) AS n, avg(won) AS wr FROM (
        SELECT abs(new0 - new1) AS diff, ((CASE WHEN new0 > new1 THEN 0 ELSE 1 END) = winning_team)::INT AS won
        FROM lob WHERE new0 <> new1) GROUP BY 1 ORDER BY 1""").pl()
print(nw, "(video: 1 more new player 46%, 2 more 41%, 3 more 36%, 4 more 30%)")
out["new_player_team_wr"] = nw.to_dicts()
one = c.sql("""SELECT count(*) AS n, avg(((CASE WHEN new0 = 1 THEN 0 ELSE 1 END) = winning_team)::INT) AS wr
               FROM lob WHERE new0 + new1 = 1""").pl().to_dicts()[0]
mix = c.sql("SELECT avg((min_exp < 10 AND max_exp >= 200)::INT) AS new_vs_200, avg((new0 + new1 > 0)::INT) AS any_new FROM lob").pl().to_dicts()[0]
out["exactly_one_new_player"] = one; out["lobby_mix"] = mix
print("exactly one new player in lobby:", one, mix, "(video: 46%; 1 in 12 lobbies has a new player and a 200-game player)")
fig, ax = plt.subplots(figsize=(6, 3.8))
s4 = nw.filter(nw["diff"] <= 4)
bars = ax.bar([f"{k} more" for k in s4["diff"]], s4["wr"] * 100, width=0.6, color=ORANGE)
bar_labels(ax, bars, "{:.1f}%"); ax.axhline(50, color=INK2, lw=1, ls="--"); ax.set_ylim(0, 55)
ax.set_title("Standard: win rate of the team with more brand-new players"); ax.set_xlabel("extra players in their first 10 games")
savefig(fig, "03_new_players")
save("a03_teams", out)
