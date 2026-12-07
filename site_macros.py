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
    env.conf["copyright"] = (f"Data through {day:%B} {day.day}, {day.year}, from the Deadlock API. "
                             "Not affiliated with Valve. Deadlock and its artwork belong to Valve.")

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
    def chart(name, title):
        if not (Path(env.conf["docs_dir"]) / "assets" / "charts" / f"{name}.json").exists():
            raise FileNotFoundError(f"chart spec {name}.json missing: run src/charts.py")
        return (f'<figure class="chart"><figcaption>{title}</figcaption>'
                f'<div class="vl-chart" data-chart="{name}"></div></figure>')

    @env.macro
    def heroes(n=14):
        from charts import slug
        top = sorted(load()["a06_matchmaker_quality"]["stomped_heroes"], key=lambda h: -h["picks"])[:n]
        imgs = " ".join(f'![{h["hero"]}](assets/img/heroes/{slug(h["hero"])}.webp){{ title="{h["hero"]}" }}' for h in top)
        return f'<div class="heroes" markdown>\n{imgs}\n</div>'

    @env.macro
    def ranks():
        names = ["Initiate", "Seeker", "Acolyte", "Sentinel", "Mystic", "Ritualist", "Emissary", "Oracle", "Phantom", "Ascendant", "Eternus"]
        imgs = " ".join(f'![{n}](assets/img/ranks/{i}.webp){{ title="{n}" }}' for i, n in enumerate(names, 1))
        return f'<div class="ranks" markdown>\n{imgs}\n</div>'

    @env.macro
    def table(name):
        """The numbers behind a chart, as a table (columns come from the chart's tooltip)."""
        import charts
        spec = charts.SPECS[name]()
        tips = next(l["encoding"]["tooltip"] for l in spec.get("layer", [spec]) if "tooltip" in l.get("encoding", {}))
        rows = [r for r in spec["data"]["values"] if r.get("window", charts.ALL) == charts.ALL]

        def cell(v, fmt):
            if fmt and fmt.startswith("%"):
                d = dt.date.fromisoformat(str(v)[:10])
                return f"{d:%b} {d.day}"
            if fmt and isinstance(v, (int, float)):
                return format(v, fmt).replace("-", "−")
            return str(v)

        head = "".join(f"<th>{t['title']}</th>" for t in tips)
        body = "".join("<tr>" + "".join(f"<td>{cell(r.get(t['field'], ''), t.get('format'))}</td>" for t in tips) + "</tr>" for r in rows)
        return f'<div class="raw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    @env.macro
    def source(*names):
        repo = env.conf["repo_url"] + "/blob/main"
        links = " · ".join(f'<a href="{repo}/src/{n}.py">{n}.py</a> · <a href="{repo}/results/{n}.json">{n}.json</a>' for n in names)
        return f'<p class="src">Check it yourself: {links}</p>'

    @env.macro
    def tiles(*items):
        cells = "".join(f'<div class="tile"><div class="tile-n">{n}</div><div class="tile-l">{label}</div></div>' for n, label in items)
        return f'<div class="tiles">{cells}</div>'
