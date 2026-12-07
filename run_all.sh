#!/bin/sh
# Re-run every analysis on the derived tables: once on everything since July 30, then
# the time-sensitive ones again on the last 30 days (results/recent/).
set -e
cd "$(dirname "$0")"
mkdir -p logs
for s in a01_overview a02_streaks a03_teams a04_stomps a05_smurfs_leavers a06_matchmaker_quality a07_climb a08_experiments a09_memory_kernel; do
  echo "== $s"
  uv run python src/$s.py > logs/$s.log 2>&1
done
rm -f data/derived/seq_*_recent.npz
for s in a02_streaks a03_teams a04_stomps a05_smurfs_leavers a06_matchmaker_quality; do
  echo "== $s (last 30 days)"
  DL_WINDOW=recent uv run python src/$s.py > logs/${s}_recent.log 2>&1
done
