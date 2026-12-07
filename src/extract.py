"""Pull the columns we need from the public Deadlock API data lake.

Reads data/manifest.json (https://data.deadlock-api.com/v1/manifest.json), selects
every match_player parquet file that can hold matches started on/after 2026-07-30
(Valve's matchmaking update), and copies a column subset for Ranked + Unranked
"Normal" (6v6) games into data/raw/<name>.parquet. Only the needed column chunks
are fetched over HTTP range requests. Resumable: finished files are skipped.

Usage: uv run python src/extract.py [--workers 8] [--limit N]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE_URL = "https://data.deadlock-api.com/"
SINCE = dt.datetime(2026, 7, 30, tzinfo=dt.timezone.utc)

COLUMNS = """
    match_id, start_time, duration_s, match_mode, game_mode,
    average_badge_team0, average_badge_team1, winning_team, match_outcome,
    is_high_skill_range_parties, low_pri_pool, new_player_pool, not_scored,
    account_id, player_slot, team, kills, deaths, assists, net_worth, hero_id,
    party, assigned_lane, player_level, abandon_match_time_s, won, created_at,
    ranked_type, rank_interval, player_match_outcome,
    player_rank_initial_display_rank, player_rank_initial_flat_progress,
    player_rank_final_flat_progress, player_rank_desired_progress_change,
    player_rank_initial_calibration_games,
    player_rank_initial_demotion_protection_games,
    player_rank_consumed_demotion_protection, player_rank_initial_win_streak,
    average_badge,
    "stats.time_stamp_s" AS ts_s, "stats.net_worth" AS nw_series
"""


def select_files(manifest: dict) -> list[dict]:
    files = manifest["tables"]["match_player"]["files"]
    t0 = SINCE.timestamp()
    out = []
    for f in files:
        if f["kind"] == "base":
            if f["max_start_time"] >= t0:
                out.append(f)
        else:  # delta / residual files are keyed by created_at; keep them all
            out.append(f)
    return out


def pull(f: dict) -> tuple[str, int, float]:
    name = f["key"].split("match_player/")[1].replace("/", "__")
    dst = RAW / name
    if dst.exists():
        return name, -1, 0.0
    tmp = dst.with_suffix(".tmp")
    t = time.time()
    last = None
    for attempt in range(5):
        try:
            con = duckdb.connect()
            con.execute("LOAD httpfs; SET enable_progress_bar=false; SET threads=2;")
            con.execute(
                f"""COPY (
                    SELECT {COLUMNS}
                    FROM read_parquet('{BASE_URL}{f['key']}')
                    WHERE game_mode = 'Normal'
                      AND match_mode IN ('Ranked', 'Unranked')
                      AND start_time >= TIMESTAMPTZ '{SINCE.isoformat()}'
                ) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)"""
            )
            n = con.execute(f"SELECT count(*) FROM read_parquet('{tmp}')").fetchone()[0]
            con.close()
            tmp.rename(dst)
            return name, n, time.time() - t
        except Exception as e:  # network hiccups: back off and retry
            last = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"{name}: {last}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    duckdb.connect().execute("INSTALL httpfs")
    files = select_files(json.loads((ROOT / "data" / "manifest.json").read_text()))
    files.sort(key=lambda f: f["key"], reverse=True)  # newest first
    if a.limit:
        files = files[: a.limit]
    print(f"{len(files)} files to consider", flush=True)
    if not a.limit:
        # The lake folds hourly delta files into base files under new names. Drop local
        # copies of files that are no longer listed so they do not pile up.
        keep = {f["key"].split("match_player/")[1].replace("/", "__") for f in files}
        stale = [p for p in RAW.glob("*.parquet") if p.name not in keep]
        for p in stale:
            p.unlink()
        print(f"removed {len(stale)} local files no longer in the manifest", flush=True)
    done = rows = failed = 0
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(pull, f) for f in files]
        for fut in as_completed(futs):
            try:
                name, n, secs = fut.result()
            except Exception as e:
                print("FAILED", e, file=sys.stderr, flush=True)
                failed += 1
                continue
            done += 1
            rows += max(n, 0)
            if done % 20 == 0 or done == len(files):
                print(f"{done}/{len(files)} files, {rows/1e6:.1f}M new rows, "
                      f"{time.time()-t0:.0f}s", flush=True)
    if failed:
        sys.exit(f"{failed} files could not be downloaded; run again to retry them")


if __name__ == "__main__":
    main()
