#!/bin/sh
# Pull new data, rerun everything, check it, rebuild the site, and publish.
#
#   ./refresh.sh               full refresh; publishes only if every check passes
#   ./refresh.sh --no-publish  everything except the deploy
#   ./refresh.sh --site-only   skip the data pull and analyses; rebuild from results/
#
# Needs about 25 GB of free disk. A full refresh takes roughly an hour.
set -e
cd "$(dirname "$0")"
PUBLISH=1; DATA=1
for a in "$@"; do
  case "$a" in
    --no-publish) PUBLISH=0 ;;
    --site-only) DATA=0 ;;
    *) echo "unknown option $a"; exit 2 ;;
  esac
done
mkdir -p logs data

if [ "$DATA" = 1 ]; then
  echo "== manifest"
  curl -fsSL -o data/manifest.json.new https://data.deadlock-api.com/v1/manifest.json
  mv data/manifest.json.new data/manifest.json
  echo "== extract (only files not already downloaded)"
  uv run python src/extract.py > logs/extract.log 2>&1
  uv run python src/extract_regions.py > logs/regions.log 2>&1
  # games before July 30 never change, so this only runs the first time
  [ -f data/derived/prior_games.parquet ] || (cd src && uv run python extract_prior.py > ../logs/prior.log 2>&1)
  echo "== build"
  uv run python src/build.py > logs/build.log 2>&1
  rm -f data/derived/seq_*.npz
  ./run_all.sh
fi

echo "== checks"
uv run python src/checks.py
echo "== charts and site"
uv run python src/charts.py
NO_MKDOCS_2_WARNING=1 uv run mkdocs build --strict --quiet
if grep -rq '{{' site --include='*.html'; then echo "unrendered template text in the built site"; exit 1; fi

if [ "$PUBLISH" = 1 ]; then
  echo "== publish"
  NO_MKDOCS_2_WARNING=1 uv run mkdocs gh-deploy --strict --quiet --message "Site update"
  uv run python src/checks.py --snapshot
  echo "published. Commit results/ and docs/assets/charts/ to keep the repository in step."
else
  echo "built into site/ (not published)"
fi
