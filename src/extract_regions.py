"""Server region lookup: which cluster hosted each match, and where each cluster is.

Writes data/derived/match_cluster.parquet and data/derived/server_clusters.parquet from
the data lake's match_salts and server_clusters snapshots listed in data/manifest.json.

Usage: uv run python src/extract_regions.py [path/to/manifest.json]
"""
import json
import sys
from pathlib import Path

import duckdb

from extract import BASE_URL, ROOT

MIN_MATCH_ID = 96_000_000  # well before the first match of July 30


def main() -> None:
    manifest = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "manifest.json"
    tables = json.loads(manifest.read_text())["tables"]
    der = ROOT / "data" / "derived"
    der.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; SET enable_progress_bar=false")

    def urls(table):
        return [BASE_URL + f["key"] for f in tables[table]["files"]]

    for name, sql in (
        ("match_cluster", f"SELECT match_id, cluster_id FROM read_parquet({urls('match_salts')}) WHERE match_id >= {MIN_MATCH_ID}"),
        ("server_clusters", f"SELECT * FROM read_parquet({urls('server_clusters')})"),
    ):
        tmp = der / f"{name}.parquet.tmp"
        con.execute(f"COPY ({sql}) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)")
        n = con.execute(f"SELECT count(*) FROM read_parquet('{tmp}')").fetchall()[0][0]
        tmp.rename(der / f"{name}.parquet")
        print(f"{name}: {n:,} rows")


if __name__ == "__main__":
    main()
