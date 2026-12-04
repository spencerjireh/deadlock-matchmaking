#!/bin/sh
# Re-run every analysis on the derived tables. Extraction/build are separate:
#   uv run python src/extract.py && uv run python src/build.py && (cd src && uv run python extract_prior.py)
set -e
cd "$(dirname "$0")"
mkdir -p logs
for s in a01_overview a02_streaks a03_teams a04_stomps a05_smurfs_leavers a06_matchmaker_quality a07_climb a08_experiments a09_memory_kernel; do
  echo "== $s"
  uv run python src/$s.py > logs/$s.log 2>&1
done
