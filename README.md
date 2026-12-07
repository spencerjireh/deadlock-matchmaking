# Is Deadlock matchmaking rigged?

A data analysis of every Ranked and Standard Deadlock match played since the July 30 matchmaking update,
published as a small website:

**https://spencerjireh.github.io/deadlock-matchmaking/**

The site tests the common complaints (forced 50%, loser's queue, bad teammates, stomps, smurfs, leavers) against
match data, with interactive charts and plain-language explanations. Data comes from the public
[Deadlock API](https://deadlock-api.com/) archive. This project is not affiliated with Valve.

## How it fits together

```
data lake ──> src/extract*.py ──> data/raw, data/derived   (local only, about 20 GB, not in git)
                                        │
                              src/a01..a09_*.py             analyses
                                        │
                              results/*.json                small aggregate tables (in git)
                                        │
            src/facts.py ───────────────┼──────────── src/charts.py
            named headline numbers      │             Vega-Lite specs -> docs/assets/charts/
                    │                   │
        claims.yml + src/checks.py      │
        (block publishing if a          │
         finding stops being true)      │
                    └────────── docs/*.md + mkdocs.yml ──> the site
```

- `docs/index.md` is the whole site: one page. Numbers in the text are not typed by hand: they are filled in from
  `results/` when the site is built (`{{ f.some_fact | pct }}`), through `site_macros.py`.
- `results/recent/` holds the same analyses restricted to the last 30 days, for the period switch on some charts.
- `results/published/` is a copy of the results behind the currently published site. The checks compare against it.
- `figures/` holds static PNG versions of the charts from the exploratory phase.

## Working on the site

```bash
uv sync
```

```bash
uv run python src/charts.py && uv run mkdocs serve
```

Editing text only needs `mkdocs serve`. If a sentence states a finding, add a matching entry to `claims.yml` so a
future data refresh cannot silently contradict it.

## Refreshing the data

```bash
./refresh.sh
```

This fetches the current file list from the data lake, downloads only files it does not already have, rebuilds the
local tables, reruns every analysis for both time windows, runs the checks, rebuilds the site, and publishes it to
GitHub Pages. If any check fails nothing is published and the reason is printed. Expect roughly an hour and about
25 GB of disk for a first run.

```bash
./refresh.sh --no-publish
```

```bash
./refresh.sh --site-only
```

`--no-publish` does everything except the deploy. `--site-only` skips the data work and rebuilds the site from the
results already in `results/`.

What the checks look for (`src/checks.py`):

1. every analysis produced results and no log contains an error
2. every headline number can be computed
3. the number of matches and players did not go down
4. no headline number moved more than 2 points since the last publish
5. every finding listed in `claims.yml` is still true

A failure of 4 or 5 usually means the game changed, not that something broke. Read the chapter named in the
message, rewrite it to match the data, update `claims.yml`, and run `./refresh.sh --site-only`.

## Layout

```
src/extract.py          column-subset download from the data lake (resumable)
src/extract_prior.py    per-account game counts from before July 30
src/extract_regions.py  server region for each match
src/build.py            raw files -> data/derived/{players,matches}
src/common.py           loaders, streak helpers, time-window switch
src/a01..a09_*.py       analyses; each writes results/<name>.json
src/facts.py            named headline numbers
src/charts.py           chart specs for the site
src/checks.py           publishing checks
claims.yml              findings the text relies on
site_macros.py          fills numbers and charts into the pages
run_all.sh              runs every analysis, both time windows
refresh.sh              the whole pipeline, end to end
```
