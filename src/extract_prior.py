"""Count each account's games BEFORE 2026-07-30 (any mode) from the older lake files.

Needed to tell a genuinely new account from a veteran whose first game in our
window merely happens to be after the cutoff. Output: data/derived/prior_games.parquet
(account_id, prior_games, first_seen).
"""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import duckdb

from extract import BASE_URL, ROOT, SINCE

TMP = ROOT / "data" / "prior_tmp"


def pull(f: dict) -> str:
    name = f["key"].split("match_player/")[1].replace("/", "__")
    dst = TMP / name
    if dst.exists():
        return name
    for attempt in range(5):
        try:
            c = duckdb.connect()
            c.execute("LOAD httpfs; SET enable_progress_bar=false; SET threads=2;")
            c.execute(f"""COPY (SELECT account_id, count(*) AS n, min(start_time) AS first_seen
                                FROM read_parquet('{BASE_URL}{f['key']}')
                                WHERE start_time < TIMESTAMPTZ '{SINCE.isoformat()}' AND account_id > 0
                                GROUP BY 1) TO '{dst}.tmp' (FORMAT parquet)""")
            (TMP / (name + ".tmp")).rename(dst)
            return name
        except Exception:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(name)


def main() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    files = json.loads((ROOT / "data" / "manifest.json").read_text())["tables"]["match_player"]["files"]
    t0 = SINCE.timestamp()
    files = [f for f in files if f["kind"] != "base" or f["min_start_time"] < t0]
    print(len(files), "files", flush=True)
    done = 0
    with ThreadPoolExecutor(10) as ex:
        for fut in as_completed([ex.submit(pull, f) for f in files]):
            fut.result()
            done += 1
            if done % 100 == 0:
                print(done, flush=True)
    c = duckdb.connect()
    c.execute(f"""COPY (SELECT account_id, sum(n)::INTEGER AS prior_games, min(first_seen) AS first_seen
                        FROM read_parquet('{TMP}/*.parquet') GROUP BY 1)
                  TO '{ROOT}/data/derived/prior_games.parquet' (FORMAT parquet, COMPRESSION zstd)""")
    print(c.sql(f"SELECT count(*), sum(prior_games) FROM '{ROOT}/data/derived/prior_games.parquet'").fetchall())


if __name__ == "__main__":
    main()
