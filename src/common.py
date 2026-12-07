"""Shared loaders and helpers for the analyses."""
from __future__ import annotations

import json
import os
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
FIG = ROOT / "figures"
RES = ROOT / "results"
PLAYERS = f"read_parquet('{DER}/players/*.parquet')"
MATCHES = f"read_parquet('{DER}/matches/*.parquet')"
# DL_WINDOW=recent restricts every analysis to the last 30 days of data. Results then go
# to results/recent/ and no figures are written.
RECENT = os.environ.get("DL_WINDOW") == "recent"
RECENT_DAYS = 30
# Only full 6v6 lobbies count as "games" in the analyses
FULL = "n0 = 6 AND n1 = 6"


def con() -> duckdb.DuckDBPyConnection:
    c = duckdb.connect()
    c.execute(f"SET memory_limit='10GB'; SET temp_directory='{DER}/tmp'; SET enable_progress_bar=false; SET TimeZone='UTC'")
    w = ""
    if RECENT:
        last = c.sql(f"SELECT max(start_time) FROM {MATCHES}").fetchall()[0][0]
        w = f" WHERE start_time >= TIMESTAMPTZ '{last}' - INTERVAL {RECENT_DAYS} DAY"
    c.execute(f"CREATE VIEW players AS SELECT * FROM {PLAYERS}{w}")
    c.execute(f"CREATE VIEW matches AS SELECT * FROM {MATCHES}{w}")
    return c


def save(name: str, obj: dict, recent_keys: list[str] | None = None) -> None:
    """Write results. In the recent window only `recent_keys` are kept: the parts of an
    analysis that still mean the same thing on a 30-day slice."""
    out = RES
    if RECENT:
        out = RES / "recent"
        obj = {k: obj[k] for k in (recent_keys or []) if k in obj}
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.json").write_text(json.dumps(obj, indent=2, default=float))


def load_seq(mode: str, refresh: bool = False) -> dict[str, np.ndarray]:
    """Per-player game sequences for one mode ('Ranked' or 'Unranked').

    Arrays are sorted by (account_id, start_time, match_id). Keys:
    acc, match, t (unix s), won, team, season (rank_interval; 0 in Unranked),
    subrank (0 = none), plus derived: first (bool, first row of each player),
    idx (0-based game number for the player), n (player's total games),
    wins (player's total wins), streak (signed streak going INTO the game:
    +k after k straight wins, -k after k straight losses, 0 for first game).
    """
    cache = DER / f"seq_{mode}{'_recent' if RECENT else ''}.npz"
    if cache.exists() and not refresh:
        return dict(np.load(cache))
    c = con()
    tbl = c.sql(
        f"""SELECT account_id, match_id, epoch(start_time)::INTEGER AS t, won, team,
                   coalesce(rank_interval, 0)::UTINYINT AS season,
                   coalesce(subrank, 0)::UTINYINT AS subrank
            FROM players WHERE match_mode = '{mode}' AND account_id > 0"""
    ).fetchnumpy()
    acc = tbl["account_id"].astype(np.uint32)
    match = tbl["match_id"].astype(np.uint32)
    t = tbl["t"].astype(np.int32)
    order = np.lexsort((match, t, acc))
    d = {
        "acc": acc[order], "match": match[order], "t": t[order],
        "won": np.asarray(tbl["won"]).astype(bool)[order],
        "team": np.asarray(tbl["team"]).astype(np.uint8)[order],
        "season": np.asarray(tbl["season"]).astype(np.uint8)[order],
        "subrank": np.asarray(tbl["subrank"]).astype(np.uint8)[order],
    }
    del tbl, acc, match, t, order
    d.update(derive(d["acc"], d["won"]))
    np.savez(cache, **d)
    return d


def derive(acc: np.ndarray, won: np.ndarray) -> dict[str, np.ndarray]:
    n_rows = len(acc)
    first = np.ones(n_rows, bool)
    first[1:] = acc[1:] != acc[:-1]
    starts = np.flatnonzero(first)
    sizes = np.diff(np.append(starts, n_rows))
    idx = np.arange(n_rows) - np.repeat(starts, sizes)
    wins = np.add.reduceat(won.astype(np.int64), starts)
    return {
        "first": first, "idx": idx.astype(np.int32),
        "n": np.repeat(sizes, sizes).astype(np.int32),
        "wins": np.repeat(wins, sizes).astype(np.int32),
        "streak": streak_before(first, won),
    }


def run_lengths(first: np.ndarray, won: np.ndarray) -> np.ndarray:
    """Length of the current same-outcome run up to and including each game."""
    n = len(won)
    new_run = first.copy()
    new_run[1:] |= won[1:] != won[:-1]
    run_start = np.maximum.accumulate(np.where(new_run, np.arange(n), 0))
    return (np.arange(n) - run_start + 1).astype(np.int32)


def streak_before(first: np.ndarray, won: np.ndarray) -> np.ndarray:
    """Signed streak entering each game (0 for a player's first game)."""
    rl = run_lengths(first, won)
    signed = np.where(won, rl, -rl)
    out = np.zeros(len(won), np.int32)
    out[1:] = signed[:-1]
    out[first] = 0
    return out


def max_loss_streak(first: np.ndarray, won: np.ndarray) -> np.ndarray:
    """Longest losing streak per player (one value per player, in player order)."""
    rl = np.where(won, 0, run_lengths(first, won))
    return np.maximum.reduceat(rl, np.flatnonzero(first))


# ---- plotting -----------------------------------------------------------------
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
MODE_COLOR = {"Ranked": BLUE, "Unranked": ORANGE}
MODE_LABEL = {"Ranked": "Ranked", "Unranked": "Standard"}


def style():
    import matplotlib as mpl
    import matplotlib.pyplot as plt
    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "text.color": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "lines.linewidth": 2, "legend.frameon": False,
        "axes.prop_cycle": mpl.cycler(color=[BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]),
        "ytick.major.size": 0, "xtick.major.size": 3, "date.converter": "concise", "figure.constrained_layout.use": True,
    })
    return plt


def savefig(fig, name: str) -> None:
    import matplotlib.pyplot as plt
    if not RECENT:
        FIG.mkdir(exist_ok=True)
        fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def bar_labels(ax, bars, fmt="{:.1f}", dy=3):
    for b in bars:
        h = b.get_height()
        ax.annotate(fmt.format(h), (b.get_x() + b.get_width() / 2, h), xytext=(0, dy if h >= 0 else -dy - 9),
                    textcoords="offset points", ha="center", fontsize=9, color=INK)
