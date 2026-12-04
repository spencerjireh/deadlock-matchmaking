"""Turn data/raw/*.parquet into two tidy derived tables, one file per match_id million.

data/derived/players/part-N.parquet  one row per (match, player), scalars only
data/derived/matches/part-N.parquet  one row per match, with team soul curves

Rows are de-duplicated on (match_id, account_id), keeping the latest created_at
(delta/residual files can re-state rows already present in base files).

Usage: uv run python src/build.py [--parts 140 141] [--force]
"""
from __future__ import annotations

import argparse
import glob
import re
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "derived"

# badge = tier*10 + subrank(1..6); linear sub-rank index 1..66, NULL when unranked (0)
SUBRANK = "CASE WHEN {c} > 10 THEN (({c} // 10) - 1) * 6 + ({c} % 10) END"


def build_part(con: duckdb.DuckDBPyConnection, part: int, other: list[str]) -> tuple[int, int]:
    base = sorted(glob.glob(str(RAW / f"g3__base__part-{part}__*.parquet")))
    lo, hi = part * 1_000_000, (part + 1) * 1_000_000
    con.execute(
        f"""
        CREATE OR REPLACE TEMP TABLE p AS
        SELECT * EXCLUDE (team, winning_team),
               (team = 'Team1')::UTINYINT AS team,
               (winning_team = 'Team1')::UTINYINT AS winning_team
        FROM read_parquet({base + other}, union_by_name = true)
        WHERE match_id >= {lo} AND match_id < {hi}
          AND team IN ('Team0', 'Team1') AND match_outcome = 'TeamWin'
        QUALIFY row_number() OVER (PARTITION BY match_id, account_id ORDER BY created_at DESC) = 1
        """
    )
    pdir, mdir = OUT / "players", OUT / "matches"
    pdir.mkdir(parents=True, exist_ok=True)
    mdir.mkdir(parents=True, exist_ok=True)
    sub = SUBRANK.format(c="player_rank_initial_display_rank")
    con.execute(
        f"""
        COPY (
            SELECT match_id, start_time, duration_s, match_mode, account_id, team,
                   won, hero_id, player_slot, kills, deaths, assists, net_worth,
                   player_level, assigned_lane, abandon_match_time_s,
                   player_match_outcome, rank_interval,
                   player_rank_initial_display_rank AS display_rank,
                   {sub} AS subrank,
                   player_rank_initial_flat_progress::INTEGER AS flat_before,
                   player_rank_final_flat_progress::INTEGER AS flat_after,
                   player_rank_desired_progress_change AS desired_change,
                   player_rank_initial_calibration_games AS calibration_games,
                   player_rank_initial_demotion_protection_games AS shield_games,
                   player_rank_consumed_demotion_protection AS shield_used,
                   player_rank_initial_win_streak AS win_streak_before,
                   low_pri_pool, new_player_pool, not_scored
            FROM p ORDER BY match_id, player_slot
        ) TO '{pdir}/part-{part}.parquet' (FORMAT parquet, COMPRESSION zstd)
        """
    )
    con.execute(
        f"""
        COPY (
            WITH souls AS (
                SELECT match_id, i,
                       sum(nw_series[i]) FILTER (team = 0) AS s0,
                       sum(nw_series[i]) FILTER (team = 1) AS s1,
                       any_value(ts_s[i]) AS t
                FROM (SELECT match_id, team, nw_series, ts_s,
                             generate_subscripts(nw_series, 1) AS i FROM p)
                GROUP BY match_id, i
            ), curves AS (
                SELECT match_id, list(t ORDER BY i) AS ts_s,
                       list(s0 ORDER BY i) AS souls0, list(s1 ORDER BY i) AS souls1
                FROM souls GROUP BY match_id
            ), m AS (
                SELECT match_id,
                       any_value(start_time) AS start_time,
                       any_value(duration_s) AS duration_s,
                       any_value(match_mode) AS match_mode,
                       any_value(winning_team) AS winning_team,
                       any_value(rank_interval) AS rank_interval,
                       any_value(average_badge) AS average_badge,
                       bool_or(not_scored) AS not_scored,
                       bool_or(new_player_pool) AS new_player_pool,
                       bool_or(low_pri_pool) AS low_pri_pool,
                       count(*) FILTER (team = 0) AS n0,
                       count(*) FILTER (team = 1) AS n1,
                       avg({sub}) FILTER (team = 0) AS rank0,
                       avg({sub}) FILTER (team = 1) AS rank1,
                       count({sub}) AS n_ranked_players,
                       sum(net_worth) FILTER (team = 0) AS final_souls0,
                       sum(net_worth) FILTER (team = 1) AS final_souls1,
                       count(*) FILTER (team = 0 AND abandon_match_time_s > 0) AS leavers0,
                       count(*) FILTER (team = 1 AND abandon_match_time_s > 0) AS leavers1,
                       min(abandon_match_time_s) FILTER (team = 0 AND abandon_match_time_s > 0) AS first_leave0,
                       min(abandon_match_time_s) FILTER (team = 1 AND abandon_match_time_s > 0) AS first_leave1
                FROM p GROUP BY match_id
            )
            SELECT m.*, c.ts_s, c.souls0, c.souls1
            FROM m LEFT JOIN curves c USING (match_id) ORDER BY match_id
        ) TO '{mdir}/part-{part}.parquet' (FORMAT parquet, COMPRESSION zstd)
        """
    )
    rows = con.execute("SELECT count(*), count(DISTINCT match_id) FROM p").fetchone()
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", type=int, nargs="*")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    con = duckdb.connect()
    con.execute(f"SET memory_limit='10GB'; SET temp_directory='{OUT}/tmp'; SET preserve_insertion_order=false; SET enable_progress_bar=false")
    other = sorted(glob.glob(str(RAW / "g3__delta__*.parquet")) + glob.glob(str(RAW / "g3__residual__*.parquet")))
    parts = a.parts or sorted({int(re.search(r"part-(\d+)__", f).group(1)) for f in glob.glob(str(RAW / "g3__base__*.parquet"))})
    # delta/residual rows can belong to partitions newer than any base file
    if not a.parts and other:
        mx = con.execute(f"SELECT max(match_id) // 1000000 FROM read_parquet({other})").fetchone()[0]
        parts = sorted(set(parts) | set(range(max(parts) + 1, mx + 1)))
    tot_r = tot_m = 0
    for part in parts:
        if (OUT / "matches" / f"part-{part}.parquet").exists() and not a.force:
            continue
        t = time.time()
        r, m = build_part(con, part, other)
        tot_r += r
        tot_m += m
        print(f"part {part}: {r:,} player rows, {m:,} matches, {time.time()-t:.0f}s", flush=True)
    print(f"done: {tot_r:,} rows, {tot_m:,} matches")


if __name__ == "__main__":
    main()
