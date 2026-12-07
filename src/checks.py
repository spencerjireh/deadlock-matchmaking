"""Safety checks that gate publishing. Exit code 0 means the site may be deployed.

  python src/checks.py             run all checks
  python src/checks.py --snapshot  after a successful deploy: record the published results

Checks:
  1. every analysis wrote its results (both time windows) and no log has a traceback
  2. every named fact can be computed and is a finite number
  3. the data set did not shrink compared with the last published snapshot
  4. no headline number moved more than MAX_MOVE points since the last published snapshot
  5. every claim in claims.yml still holds (the wording still matches the data)
"""
from __future__ import annotations

import math
import shutil
import sys

import yaml

from facts import ANALYSES, RECENT, ROOT, facts, load, load_recent

MAX_MOVE = 2.0  # percentage points
RES, PUB, LOGS = ROOT / "results", ROOT / "results" / "published", ROOT / "logs"


def snapshot() -> None:
    PUB.mkdir(parents=True, exist_ok=True)
    for n in ANALYSES:
        shutil.copy(RES / f"{n}.json", PUB / f"{n}.json")
    print(f"snapshot of {len(ANALYSES)} results files written to {PUB.relative_to(ROOT)}/")


def main() -> int:
    problems: list[str] = []

    # 1
    for n in ANALYSES:
        if not (RES / f"{n}.json").exists():
            problems.append(f"missing results/{n}.json")
    for n in RECENT:
        if not (RES / "recent" / f"{n}.json").exists():
            problems.append(f"missing results/recent/{n}.json")
    for log in sorted(LOGS.glob("a0*.log")) if LOGS.exists() else []:
        if "Traceback (most recent call last)" in log.read_text(errors="replace"):
            problems.append(f"{log.name} contains a traceback")
    if problems:
        return report(problems)

    # 2
    try:
        now = facts(load())
        load_recent()
    except (KeyError, IndexError, ZeroDivisionError, TypeError) as e:
        return report([f"could not compute facts from results: {type(e).__name__}: {e}"])
    for k, (v, kind) in now.items():
        if kind != "text" and (v is None or not math.isfinite(v)):
            problems.append(f"fact {k} is not a finite number: {v}")
    newest = {n: (RES / f"{n}.json").stat().st_mtime for n in ANALYSES}
    if max(newest.values()) - min(newest.values()) > 24 * 3600:
        problems.append("results files were written more than a day apart: rerun ./run_all.sh so they describe the same data")

    # 3 and 4
    if all((PUB / f"{n}.json").exists() for n in ANALYSES):
        try:
            old = facts(load(PUB))
        except (KeyError, IndexError, TypeError):
            old = {}
            print("note: published snapshot has an older layout; skipping the comparison with it")
        for k in ("matches", "players", "player_games"):
            if k in old and now[k][0] < old[k][0]:
                problems.append(f"{k} shrank: {old[k][0]:,} -> {now[k][0]:,}")
        for k, (v, kind) in now.items():
            if k not in old or kind not in ("share", "pts"):
                continue
            move = (v - old[k][0]) * (100 if kind == "share" else 1)
            if abs(move) > MAX_MOVE:
                problems.append(f"{k} moved {move:+.1f} points since the last publish ({old[k][0]:.4g} -> {v:.4g})")
    else:
        print("note: no published snapshot yet; skipping the comparison with the last publish")

    # 5
    vals = {k: v for k, (v, _) in now.items()}
    claims = yaml.safe_load((ROOT / "claims.yml").read_text())
    for c in claims:
        try:
            ok = bool(eval(c["check"], {"__builtins__": {}, "abs": abs, "min": min, "max": max}, vals))  # noqa: S307
        except Exception as e:  # noqa: BLE001
            problems.append(f"{c['chapter']}: could not evaluate '{c['check']}': {e}")
            continue
        if not ok:
            problems.append(f"{c['chapter']}: no longer true: {c['claim']}  [{c['check']}]")
    print(f"{len(now)} facts, {len(claims)} claims checked")
    return report(problems)


def report(problems: list[str]) -> int:
    if not problems:
        print("checks passed")
        return 0
    print(f"{len(problems)} problem(s); do not publish:")
    for p in problems:
        print("  -", p)
    return 1


if __name__ == "__main__":
    if "--snapshot" in sys.argv:
        snapshot()
    else:
        sys.exit(main())
