"""Experiments beyond the video.

E1. Is Standard's correction streak-driven or record-driven? Same last-5 record,
    different order (e.g. LLWWW vs WWWLL).
E2. How predictable is a game from the lobby? Pick the team whose players have the
    higher long-run win rate (leave-this-game-out). Tests the "90% predictable" claim
    with a deliberately generous predictor (it even peeks at future games).
E3. Tilt / session effects: win rate right after a loss, by how long the player waited.
E4. How long does the Standard correction last? Lobby strength k games after a streak ends.
"""
from common import *  # noqa: F403

plt = style()
out: dict = {}

for mode in ("Ranked", "Unranked"):
    d = load_seq(mode)
    acc, won, first, n, wins, idx, t = d["acc"], d["won"], d["first"], d["n"], d["wins"], d["idx"], d["t"]
    o = out[mode] = {}
    N = len(won)

    # lobby strength per row (others' leave-one-out win rate), as in a02 but LOO
    loo = np.where(n >= 21, (wins - won) / np.maximum(n - 1, 1), np.nan)
    ordm = np.argsort(d["match"], kind="stable")
    ms = d["match"][ordm]; tm = d["team"][ordm]; w_m = loo[ordm]; won_m = won[ordm]
    mstart = np.flatnonzero(np.r_[True, ms[1:] != ms[:-1]]); msize = np.diff(np.r_[mstart, N])
    ok = ~np.isnan(w_m)
    red = lambda x: np.add.reduceat(x, mstart)
    s_all, c_all = red(np.where(ok, w_m, 0.0)), red(ok.astype(int))
    s1, c1 = red(np.where(ok & (tm == 1), w_m, 0.0)), red((ok & (tm == 1)).astype(int))
    s0, c0 = s_all - s1, c_all - c1
    team1_won = red((won_m & (tm == 1)).astype(int)) > 0
    full = (msize == 12)

    # E2 -----------------------------------------------------------------------
    good = full & (c0 >= 5) & (c1 >= 5)
    diff = (s1 / np.maximum(c1, 1) - s0 / np.maximum(c0, 1))[good]
    y = team1_won[good]
    acc_rule = float(((diff > 0) == y)[diff != 0].mean())
    order = np.argsort(diff); ys = y[order]
    # AUC via rank-sum
    ranks = np.empty(len(diff)); ranks[order] = np.arange(1, len(diff) + 1)
    auc = float((ranks[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum()))
    a = np.abs(diff); fav_won = (diff > 0) == y
    qs = np.quantile(a, [0.5, 0.9, 0.99, 0.999])
    o["predictability"] = {"matches": int(good.sum()), "accuracy_pick_higher_wr_team": acc_rule, "auc": auc,
                           "favourite_wr_top10pct_gap": float(fav_won[a >= qs[1]].mean()),
                           "favourite_wr_top1pct_gap": float(fav_won[a >= qs[2]].mean()),
                           "favourite_wr_top0.1pct_gap": float(fav_won[a >= qs[3]].mean())}
    print(mode, "predict winner from lobby long-run win rates:", o["predictability"])
    edges = np.quantile(diff, np.linspace(0, 1, 41))
    b = np.clip(np.searchsorted(edges, diff) - 1, 0, 39)
    o["calibration"] = {"diff": [float(diff[b == i].mean()) for i in range(40)], "team1_wr": [float(y[b == i].mean()) for i in range(40)]}

    # per-row lobby strength of the other 11
    rep = lambda x: np.repeat(x, msize)
    okf = ok.astype(float); wz = np.where(ok, w_m, 0.0)
    oth_m = (rep(s_all) - wz) / np.maximum(rep(c_all) - okf, 1)
    others = np.empty(N); others[ordm] = np.where(rep(full), oth_m, np.nan)
    own_s = np.where(tm == 1, rep(s1), rep(s0)); own_c = np.where(tm == 1, rep(c1), rep(c0))
    edge_m = (own_s - wz) / np.maximum(own_c - okf, 1) - (rep(s_all) - own_s) / np.maximum(rep(c_all) - own_c, 1)
    edge = np.empty(N); edge[ordm] = np.where(rep(full), edge_m, np.nan)  # teammates minus enemies

    # E1 -----------------------------------------------------------------------
    # last five results as a 5-bit code (most recent game = lowest bit), only when idx >= 5
    code = np.zeros(N, np.int32)
    for k in range(1, 6):
        prev = np.zeros(N, bool); prev[k:] = won[:-k]
        code |= prev.astype(np.int32) << (k - 1)
    valid = (idx >= 5) & (n >= 30)
    exp_base = wins / n
    o["last5_order"] = {}
    for label, pattern in {"WWWLL (3 wins then 2 losses)": "WWWLL", "LLWWW (2 losses then 3 wins)": "LLWWW",
                           "WLWLW": "WLWLW", "LWLWL": "LWLWL", "WWLLL": "WWLLL", "LLLWW": "LLLWW"}.items():
        # pattern is oldest -> newest
        c_ = sum((ch == "W") << i for i, ch in enumerate(reversed(pattern)))
        m = valid & (code == c_)
        w5 = pattern.count("W")
        expd = (wins[m] - w5) / (n[m] - 5)
        o["last5_order"][label] = {"n": int(m.sum()), "excess_pts": float((won[m] - expd).mean() * 100),
                                   "others_wr": float(np.nanmean(others[m]) * 100), "team_edge_pts": float(np.nanmean(edge[m]) * 100)}
        print(mode, f"last five {label}: next game {o['last5_order'][label]['excess_pts']:+.2f} pts, lobby {o['last5_order'][label]['others_wr']:.2f}%, "
                    f"teammates-enemies {o['last5_order'][label]['team_edge_pts']:+.3f}, n={m.sum():,}")

    # E3 -----------------------------------------------------------------------
    gap = np.zeros(N, np.int64); gap[1:] = t[1:].astype(np.int64) - t[:-1]
    prev_won = np.zeros(N, bool); prev_won[1:] = won[:-1]
    v = ~first & (n >= 30)
    o["tilt"] = {}
    for label, lo, hi in (("< 50 min (back to back)", 0, 3000), ("50-90 min", 3000, 5400), ("1.5-6 h", 5400, 21600), ("6-24 h", 21600, 86400), ("1 day+", 86400, 10**9)):
        row = {}
        for nm, pw in (("after_loss", False), ("after_win", True)):
            m = v & (prev_won == pw) & (gap >= lo) & (gap < hi)
            expd = (wins[m] - pw) / (n[m] - 1)
            row[nm] = float((won[m] - expd).mean() * 100); row[nm + "_n"] = int(m.sum())
        o["tilt"][label] = row
        print(mode, f"gap {label}: after loss {row['after_loss']:+.2f} pts, after win {row['after_win']:+.2f} pts")

    # E4 -----------------------------------------------------------------------
    streak = d["streak"]
    o["decay"] = {}
    for label, cond in (("after 5+ losses", streak <= -5), ("after 5+ wins", streak >= 5)):
        start = np.flatnonzero(cond & (n >= 40))
        vals = []
        for k in range(0, 8):
            j = start + k
            j = j[j < N]; j = j[acc[j] == acc[j - k]]
            vals.append(float(np.nanmean(others[j]) * 100))
        o["decay"][label] = vals
        print(mode, label, "lobby strength k games later:", [round(x, 2) for x in vals])
    o["baseline_others_wr"] = float(np.nanmean(others[n >= 40]) * 100)
    del d

save("a08_experiments", out)

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    cal = out[mode]["calibration"]
    ax.plot(np.array(cal["diff"]) * 100, np.array(cal["team1_wr"]) * 100, color=MODE_COLOR[mode], marker="o", ms=3)
    ax.axhline(50, color=AXIS, lw=1); ax.axvline(0, color=AXIS, lw=1)
    p = out[mode]["predictability"]
    ax.set_title(f"{MODE_LABEL[mode]}: lobby-based pick is right {p['accuracy_pick_higher_wr_team']*100:.1f}%")
    ax.set_xlabel("team B minus team A: players' long-run win rate, points")
axes[0].set_ylabel("team B win rate, %")
savefig(fig, "08_predictability")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    for (label, vals), col in zip(out[mode]["decay"].items(), (RED, AQUA)):
        ax.plot(range(8), vals, marker="o", color=col, label=label)
    ax.axhline(out[mode]["baseline_others_wr"], color=INK2, lw=1, ls="--")
    ax.set_title(f"{MODE_LABEL[mode]}: how long does the lobby adjustment last?"); ax.set_xlabel("games after the streak was reached"); ax.legend()
axes[0].set_ylabel("other 11 players' long-run win rate, %")
savefig(fig, "08_decay")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for ax, mode in zip(axes, ("Ranked", "Unranked")):
    tl = out[mode]["tilt"]; x = np.arange(len(tl))
    ax.plot(x, [r["after_loss"] for r in tl.values()], marker="o", color=RED, label="after a loss")
    ax.plot(x, [r["after_win"] for r in tl.values()], marker="o", color=AQUA, label="after a win")
    ax.axhline(0, color=AXIS, lw=1); ax.set_xticks(x, [k.split(" (")[0] for k in tl], rotation=15)
    ax.set_title(f"{MODE_LABEL[mode]}: does queueing straight after a loss hurt?"); ax.legend()
axes[0].set_ylabel("next-game win rate vs own record, points")
savefig(fig, "08_tilt")
