"""How far back does the matchmaker 'remember'? Regress the next game's result on each
of the previous 12 results (win = +1, loss = -1), per mode.

Reading the coefficients:
  ranked-style persistence (form / true skill)  -> small positive weights at every lag
  rating-style correction (harder after wins)   -> negative weights that fade slowly
  streak-specific rule                          -> an interaction on top (tested with a
                                                   'last two results equal' term)
A within-player shuffle gives the null (it is slightly negative, because a player's
own record is a fixed budget of wins).
"""
from common import *  # noqa: F403

plt = style()
rng = np.random.default_rng(3)
LAGS = 12
out: dict = {}


def design(won, idx, n):
    N = len(won)
    X = np.zeros((N, LAGS + 2), np.float32)
    s = np.where(won, 1.0, -1.0).astype(np.float32)
    for k in range(1, LAGS + 1):
        X[k:, k - 1] = s[:-k]
    X[:, LAGS] = (X[:, 0] == X[:, 1]) * X[:, 0]          # last two equal: +1 after WW, -1 after LL
    X[:, LAGS + 1] = 1.0
    keep = (idx >= LAGS) & (n >= 50)
    return X[keep], keep


def fit(X, y):
    beta, *_ = np.linalg.lstsq(X.T @ X, X.T @ y, rcond=None)
    return beta * 100  # points of win probability per +1


for mode in ("Ranked", "Unranked"):
    d = load_seq(mode)
    won, idx, n, wins, acc = d["won"], d["idx"], d["n"], d["wins"], d["acc"]
    X, keep = design(won, idx, n)
    y = (won[keep] - wins[keep] / n[keep]).astype(np.float32)
    real = fit(X, y)
    perm = np.argsort(acc.astype(np.float64) + rng.random(len(acc)), kind="stable")
    ws = won[perm]
    Xs, _ = design(ws, idx, n)
    null = fit(Xs, (ws[keep] - wins[keep] / n[keep]).astype(np.float32))
    out[mode] = {"rows": int(keep.sum()), "lag_coef_pts": real[:LAGS].tolist(), "streak2_coef_pts": float(real[LAGS]),
                 "null_lag_coef_pts": null[:LAGS].tolist(), "null_streak2_coef_pts": float(null[LAGS])}
    print(mode, "lag weights (pts per result, net of shuffle null):", np.round(real[:LAGS] - null[:LAGS], 2).tolist(),
          "| last-two-equal term:", round(float(real[LAGS] - null[LAGS]), 2))
    del d, X, Xs
save("a09_memory_kernel", out)

fig, ax = plt.subplots(figsize=(7.5, 3.8))
for mode in ("Ranked", "Unranked"):
    o = out[mode]
    ax.plot(range(1, LAGS + 1), np.array(o["lag_coef_pts"]) - np.array(o["null_lag_coef_pts"]), marker="o",
            color=MODE_COLOR[mode], label=MODE_LABEL[mode])
ax.axhline(0, color=AXIS, lw=1); ax.set_xticks(range(1, LAGS + 1)); ax.legend()
ax.set_title("How much does each past result move your next game?")
ax.set_xlabel("games ago"); ax.set_ylabel("change in win chance per past win, points")
savefig(fig, "09_memory_kernel")
