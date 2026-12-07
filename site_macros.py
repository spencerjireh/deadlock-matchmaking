"""mkdocs-macros module: every number in the site text comes from results/ via src/facts.py."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from facts import load, values  # noqa: E402


def define_env(env):
    f = values(load())
    env.variables["f"] = f
    day = dt.date.fromisoformat(f["last_day"])
    env.conf["copyright"] = (f"Data through {day:%B} {day.day}, {day.year}. Built from the public Deadlock API data lake. "
                             "Not affiliated with Valve.")

    @env.filter
    def pct(x, d=1):
        return f"{x * 100:.{d}f}%"

    @env.filter
    def pct0(x):
        return f"{x * 100:.0f}%"

    @env.filter
    def pts(x, d=1):
        return f"{x:+.{d}f}".replace("-", "−")

    @env.filter
    def mag(x, d=1):
        return f"{abs(x):.{d}f}"

    @env.filter
    def num(x):
        return f"{round(x):,}"

    @env.filter
    def big(x):
        return f"{x / 1e6:.1f} million" if x >= 1e6 else f"{round(x, -3):,.0f}"

    @env.filter
    def one_in(x):
        return f"1 in {round(1 / x)}"

    @env.filter
    def day_long(s):
        d = dt.date.fromisoformat(s)
        return f"{d:%B} {d.day}, {d.year}"

    @env.filter
    def day_short(s):
        d = dt.date.fromisoformat(s)
        return f"{d:%B} {d.day}"

    @env.macro
    def chart(name, title, sub=""):
        if not (Path(env.conf["docs_dir"]) / "assets" / "charts" / f"{name}.json").exists():
            raise FileNotFoundError(f"chart spec {name}.json missing: run src/charts.py")
        cap = f"<figcaption><strong>{title}</strong>" + (f"<span>{sub}</span>" if sub else "") + "</figcaption>"
        return f'<figure class="chart">{cap}<div class="vl-chart" data-chart="{name}"></div></figure>'

    @env.macro
    def tiles(*items):
        cells = "".join(f'<div class="tile"><div class="tile-n">{n}</div><div class="tile-l">{label}</div></div>' for n, label in items)
        return f'<div class="tiles">{cells}</div>'
