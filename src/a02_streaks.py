"""Forced 50% / loser's queue: streak tests (video chapters 1-2).

1. Pure coin flips: how common are long losing streaks in 100 games?
2. FrankyDL's test at scale: what share of losing streaks start right after a win streak?
3. Replay every player as coin flips at their own win rate: long-streak counts real vs luck.
4. The game after a streak: win rate beyond what the player's own record predicts.
5. How strong is the next lobby (other 11 players' long-run win rate) by streak going in?
6. Share of players finishing near 50% vs coin flips.
"""
import sys

from common import *  # noqa: F403

plt = style()
rng = np.random.default_rng(7)
out: dict = {}

# 1 ---------------------------------------------------------------------------
flips = rng.random((10_000, 100)) < 0.5
first = np.zeros(flips.size, bool); first[::100] = True
mls = max_loss_streak(first, flips.ravel())
out["coin_100_games"] = {f"ge{k}": float((mls >= k).mean()) for k in (5, 6, 7, 10)}
print("coin flips, 100 games:", out["coin_100_games"], "(video: 82% >=5, a third >=7, 1 in 20 >=10)")


def shuffle_within_player(d, rng):
    """Permute each player's outcomes: keeps record and game count, kills any order."""
    key = d["acc"].astype(np.float64) + rng.random(len(d["acc"]))
    perm = np.argsort(key, kind="stable")  # acc is already sorted, so this shuffles within player
    return d["won"][perm]


def franky(first, won, min_loss=3, min_win=3):
    """Losing streaks of >= min_loss; share that begin right after a win streak >= min_win."""
    rl = run_lengths(first, won)
    n = len(won)
    run_end = np.ones(n, bool); run_end[:-1] = first[1:] | (won[1:] != won[:-1])
    is_loss_end = run_end & ~won & (rl >= min_loss)
    start = np.flatnonzero(is_loss_end) - rl[is_loss_end] + 1  # first game of the losing streak
    has_prev = ~first[start]
    prev = start[has_prev] - 1
    after_win = np.zeros(len(start), bool)
    after_win[has_prev] = won[prev] & (rl[prev] >= min_win)
    return len(start), float(after_win.mean())


for mode in ("Ranked", "Unranked"):
    d = load_seq(mode)
    acc, won, firstm, n, wins, streak = d["acc"], d["won"], d["first"], d["n"], d["wins"], d["streak"]
    o = out[mode] = {"player_games": int(len(won)), "players": int(firstm.sum())}
    shuf = [shuffle_within_player(d, rng) for _ in range(3)]

    # 2 -----------------------------------------------------------------------
    o["franky"] = {}
    for ml, mw in ((2, 2), (3, 3), (3, 2), (4, 3), (5, 3)):
        k, share = franky(firstm, won, ml, mw)
        null = float(np.mean([franky(firstm, s, ml, mw)[1] for s in shuf]))
        o["franky"][f"loss>={ml}_after_win>={mw}"] = {"streaks": k, "real": share, "shuffled": null}
        print(mode, f"losing streaks >= {ml}: {k:,}; start after win streak >= {mw}: real {share:.3f} vs luck {null:.3f}")

    # 3 -----------------------------------------------------------------------
    real = max_loss_streak(firstm, won)
    p_player = (wins / n)
    sims = [max_loss_streak(firstm, rng.random(len(won)) < p_player) for _ in range(5)]
    o["max_loss_streak"] = {}
    for k in (5, 7, 10, 15):
        r_ = int((real >= k).sum()); s_ = float(np.mean([(s >= k).sum() for s in sims]))
        o["max_loss_streak"][f"ge{k}"] = {"real": r_, "coin": s_, "ratio": r_ / s_ if s_ else None}
        print(mode, f"players with a losing streak >= {k}: real {r_:,} vs coin {s_:,.0f} ({r_/s_:.2f}x)")
    o["longest"] = {"real": int(real.max()), "coin": int(max(s.max() for s in sims))}
    print(mode, "longest losing streak", o["longest"])
    # split-half robustness (random half of the players)
    half = (np.flatnonzero(firstm) % 2 == 0)
    o["max_loss_streak_ge10_halves"] = [
        {"real": int((real[h] >= 10).sum()), "coin": float(np.mean([(s[h] >= 10).sum() for s in sims]))}
        for h in (half, ~half)]

    # 4 -----------------------------------------------------------------------
    # Under "pure luck given your record" (random order of your own W/L), the chance of
    # winning the game after k straight losses is wins/(n-k); after k wins, (wins-k)/(n-k).
    o["after_streak"] = {}
    o["next_lobby"] = {}
    # 5: lobby strength = mean long-run win rate of the other 11 players (players with >= 20 games)
    wr = np.where(n >= 20, wins / n, np.nan)
    ordm = np.argsort(d["match"], kind="stable")
    ms = d["match"][ordm]
    mstart = np.flatnonzero(np.r_[True, ms[1:] != ms[:-1]])
    msize = np.diff(np.r_[mstart, len(ms)])
    wr_m = wr[ordm]
    ok = ~np.isnan(wr_m)
    sum_m = np.repeat(np.add.reduceat(np.where(ok, wr_m, 0.0), mstart), msize)
    cnt_m = np.repeat(np.add.reduceat(ok.astype(np.int32), mstart), msize)
    others = np.empty(len(won)); others[ordm] = (sum_m - np.where(ok, wr_m, 0.0)) / np.maximum(cnt_m - ok, 1)
    full = np.empty(len(won), bool); full[ordm] = np.repeat(msize, msize) == 12
    # split: teammates vs enemies
    tm = d["team"][ordm]
    sum_t1 = np.repeat(np.add.reduceat(np.where(ok & (tm == 1), wr_m, 0.0), mstart), msize)
    cnt_t1 = np.repeat(np.add.reduceat((ok & (tm == 1)).astype(np.int32), mstart), msize)
    own_sum = np.where(tm == 1, sum_t1, sum_m - sum_t1); own_cnt = np.where(tm == 1, cnt_t1, cnt_m - cnt_t1)
    mates = np.empty(len(won)); mates[ordm] = (own_sum - np.where(ok, wr_m, 0.0)) / np.maximum(own_cnt - ok, 1)
    enemies = np.empty(len(won)); enemies[ordm] = (sum_m - own_sum) / np.maximum(cnt_m - own_cnt, 1)
    halfrow = (acc % 2 == 0)
    buckets = {"5+ losses": (streak <= -5, 5, 0), "3 losses": (streak == -3, 3, 0), "1 loss": (streak == -1, 1, 0),
               "1 win": (streak == 1, 1, 1), "3 wins": (streak == 3, 3, 1), "5+ wins": (streak >= 5, 5, 1)}
    for name, (mask, k, w) in buckets.items():
        mask = mask & (n > k + 5)
        exp = (wins - w * k) / (n - k)
        delta = won[mask].astype(float) - exp[mask]
        halves = [float((won[mask & h].astype(float) - exp[mask & h]).mean() * 100) for h in (halfrow, ~halfrow)]
        o["after_streak"][name] = {"games": int(mask.sum()), "excess_pts": float(delta.mean() * 100),
                                   "se_pts": float(delta.std() / np.sqrt(mask.sum()) * 100), "halves": halves,
                                   "raw_wr": float(won[mask].mean())}
        lm = mask & full
        o["next_lobby"][name] = {"others": float(np.nanmean(others[lm])), "teammates": float(np.nanmean(mates[lm])),
                                 "enemies": float(np.nanmean(enemies[lm]))}
        print(mode, f"after {name:10s}: {delta.mean()*100:+.2f} pts (halves {halves[0]:+.2f}/{halves[1]:+.2f}), "
                    f"n={mask.sum():,}; next lobby others WR {np.nanmean(others[lm])*100:.2f}% "
                    f"mates {np.nanmean(mates[lm])*100:.2f}% enemies {np.nanmean(enemies[lm])*100:.2f}%")

    # full curve by streak for the figure
    ks = np.arange(-8, 9)
    curve = []
    for k in ks:
        if k == 0:
            curve.append(np.nan); continue
        a = abs(k); mask = (streak == k) & (n > a + 5)
        exp = (wins - (k > 0) * a) / (n - a)
        curve.append(float((won[mask] - exp[mask]).mean() * 100))
    o["after_streak_curve"] = dict(zip(map(int, ks), curve))

    # 6 -----------------------------------------------------------------------
    o["near_50"] = {}
    seasons = (1, 2) if mode == "Ranked" else (0,)
    for season in seasons:
        sel = d["season"] == season if mode == "Ranked" else np.ones(len(won), bool)
        ids, inv = np.unique(acc[sel], return_inverse=True)
        g = np.bincount(inv); w = np.bincount(inv, weights=won[sel])
        for min_games in (20, 50, 100):
            m = g >= min_games
            real_share = float((((w[m] / g[m]) >= 0.45) & ((w[m] / g[m]) <= 0.55)).mean())
            sim = rng.binomial(g[m], 0.5) / g[m]
            coin_share = float(((sim >= 0.45) & (sim <= 0.55)).mean())
            o["near_50"][f"season{season}_min{min_games}"] = {"players": int(m.sum()), "real": real_share, "coin": coin_share}
            print(mode, f"season {season} >= {min_games} games: 45-55% real {real_share:.3f} vs coin {coin_share:.3f} ({m.sum():,} players)")
    del d
    sys.stdout.flush()

save("a02_streaks", out)

# figures -----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    cur = out[mode]["after_streak_curve"]
    ks = [k for k in cur if k != 0]
    vals = [cur[k] for k in ks]
    ax.bar(ks, vals, width=0.7, color=[RED if k < 0 else AQUA for k in ks])
    ax.axhline(0, color=AXIS, lw=1)
    ax.set_title(f"{MODE_LABEL[mode]}: the game after a streak")
    ax.set_xlabel("streak going in (negative = losses, positive = wins)")
    ax.set_xticks(ks)
axes[0].set_ylabel("win rate vs own record, points")
fig.suptitle("Win rate beyond what your own record and luck predict", x=0.01, ha="left", fontsize=10, color=INK2)
savefig(fig, "02_after_streak")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    m = out[mode]["max_loss_streak"]
    ks = ["ge5", "ge7", "ge10", "ge15"]
    ratios = [m[k]["ratio"] * 100 if m[k]["ratio"] else 0 for k in ks]
    bars = ax.bar(["5+", "7+", "10+", "15+"], ratios, width=0.55, color=MODE_COLOR[mode])
    bar_labels(ax, bars, "{:.0f}%")
    ax.axhline(100, color=INK2, lw=1, ls="--"); ax.text(3.45, 101, "pure luck", ha="right", fontsize=8, color=INK2)
    ax.set_title(f"{MODE_LABEL[mode]}: players with a losing streak this long")
    ax.set_ylabel("real count as % of coin-flip count"); ax.set_xlabel("longest losing streak")
savefig(fig, "02_streaks_vs_luck")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    nl = out[mode]["next_lobby"]; names = list(nl)
    x = np.arange(len(names))
    ax.plot(x, [nl[k]["teammates"] * 100 for k in names], marker="o", color=BLUE, label="your 5 teammates")
    ax.plot(x, [nl[k]["enemies"] * 100 for k in names], marker="o", color=ORANGE, label="the 6 enemies")
    ax.set_xticks(x, names, rotation=20); ax.set_title(f"{MODE_LABEL[mode]}: how strong is your next lobby?")
    ax.legend()
axes[0].set_ylabel("mean long-run win rate, %")
savefig(fig, "02_next_lobby")
