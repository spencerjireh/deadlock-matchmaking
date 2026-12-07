"""Turn results/*.json into Vega-Lite specs for the site (docs/assets/charts/*.json).

Each spec carries its own small table of aggregates; nothing here touches match data.
Neutral colours (text, grid, rules) come from the theme applied in docs/assets/js/charts.js
so the same spec works in light and dark mode.
"""
from __future__ import annotations

import json
import math

from facts import ROOT, load, load_recent, values

OUT = ROOT / "docs" / "assets" / "charts"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, VIOLET, RED, GREY = (
    "#4f9be8", "#f2a53a", "#4fcf9f", "#dda326", "#ee4f57", "#b47feb", "#e5564f", "#8c8474")
# Ranked = sapphire, Standard = amber (the game's two team colours); AQUA is the soul green
MODES = {"Ranked": "Ranked", "Unranked": "Standard"}
MODE_SCALE = {"domain": ["Ranked", "Standard"], "range": [BLUE, ORANGE]}
ALL, LAST = "All since July 30", "Last 30 days"

R = load()
try:
    RR = load_recent()
except FileNotFoundError:
    RR = None
SPECS: dict[str, dict] = {}
F = values(R)


def slug(name):
    return "".join(ch for ch in name.lower().replace(" ", "-") if ch.isalnum() or ch == "-")


def fetch_icons():
    """Hero portraits and rank badges from the Deadlock API asset service; only missing files are downloaded."""
    import urllib.request
    img = ROOT / "docs" / "assets" / "img"

    def get(url):
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=60).read()

    want = {img / "heroes" / f"{slug(r['hero'])}.webp": r["hero"] for r in R["a06_matchmaker_quality"]["stomped_heroes"]}
    want |= {img / "ranks" / f"{t}.webp": t for t in range(1, 12)}
    if all(p.exists() for p in want):
        return
    heroes = {h["name"]: h["images"].get("icon_image_small_webp") for h in json.loads(get("https://api.deadlock-api.com/v1/assets/heroes"))}
    ranks = {r["tier"]: r["images"]["large_webp"] for r in json.loads(get("https://api.deadlock-api.com/v1/assets/ranks"))}
    for path, key in want.items():
        url = heroes.get(key) if isinstance(key, str) else ranks.get(key)
        if path.exists() or not url:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(get(url))


def chart(name):
    def deco(fn):
        SPECS[name] = fn
        return fn
    return deco


def spec(rows, height=300, **body):
    # reference lines must share the main layer's explicit y range, or Vega-Lite falls back to zero
    scales = [l["encoding"]["y"]["scale"] for l in body.get("layer", [])
              if "field" in l.get("encoding", {}).get("y", {}) and "domain" in l["encoding"]["y"].get("scale", {})]
    for l in body.get("layer", []):
        y = l.get("encoding", {}).get("y", {})
        if "datum" in y and scales:
            y.update(type="quantitative", scale=scales[0])
    return {"$schema": "https://vega.github.io/schema/vega-lite/v6.json", "width": "container", "height": height,
            "autosize": {"type": "fit-x", "contains": "padding"}, "data": {"values": rows}, **body}


def radio(name, options, label):
    return {"name": name, "value": options[0], "bind": {"input": "radio", "options": options, "name": label}}


def pick(name):
    return {"filter": f"datum.{name} == {name}"}


def windows(fn):
    """Rows for both time windows, tagged with a `window` field."""
    rows = [{**r, "window": ALL} for r in fn(R)]
    if RR is not None:
        rows += [{**r, "window": LAST} for r in fn(RR)]
    return rows


def window_param():
    return [radio("window", [ALL, LAST], "Period ")] if RR is not None else []


def window_filter():
    return [pick("window")] if RR is not None else []


def q(field, title=None, **kw):
    return {"field": field, "type": "quantitative", "title": title, **kw}


def o(field, title=None, **kw):
    return {"field": field, "type": "ordinal", "title": title, **kw}


def mode_color(legend=True):
    return {"field": "mode", "type": "nominal", "scale": MODE_SCALE, "title": None,
            "legend": {"orient": "top", "direction": "horizontal"} if legend else None}


def tip(*pairs):
    out = []
    for f, t, fmt in pairs:
        kind = "nominal" if fmt is None else "temporal" if fmt.startswith("%") else "quantitative"
        out.append({"field": f, "title": t, "type": kind, **({"format": fmt} if fmt else {})})
    return out


def hline(value, label=None):
    layers = [{"data": {"values": [{"v": value}]}, "mark": {"type": "rule", "strokeDash": [4, 3]}, "encoding": {"y": {"datum": value}}}]
    if label:
        layers.append({"data": {"values": [{"v": value}]},
                       "mark": {"type": "text", "align": "right", "baseline": "bottom", "dy": -3, "x": "width", "fontSize": 11},
                       "encoding": {"y": {"datum": value}, "text": {"value": label}}})
    return layers


def bar_text(y, fmt, x_extra=None, dy=-5):
    return {"mark": {"type": "text", "dy": dy, "fontSize": 11}, "encoding": {**(x_extra or {}), "y": y, "text": {**y, "format": fmt}}}


# --- landing -----------------------------------------------------------------------
@chart("daily_volume")
def daily_volume():
    rows = [{"day": r["day"], "mode": MODES[r["match_mode"]], "n": r["n"]} for r in R["a01_overview"]["daily"]]
    rows = [r for r in rows if r["day"] < R["a01_overview"]["last_match"][:10]]  # drop the partial last day
    return spec(rows, 260, mark={"type": "line", "strokeWidth": 2}, encoding={
        "x": {"field": "day", "type": "temporal", "title": None},
        "y": q("n", None, axis={"format": "~s"}),
        "color": mode_color(),
        "tooltip": tip(("day", "Day", "%b %d"), ("mode", "Mode", None), ("n", "Matches", ","))})


@chart("streak10")
def streak10():
    a, b = "What happened", "Pure luck"
    rows = [{"mode": m, "who": w, "n": round(F[f"{k}_ge10_{t}"])} for m, k in (("Ranked", "r"), ("Standard", "s")) for w, t in ((a, "real"), (b, "coin"))]
    y = q("n", "players", axis={"format": "~s"})
    x = {"x": o("mode", sort=None), "xOffset": {"field": "who", "sort": [a, b]}}
    return spec(rows, 280, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y,
         "color": {"field": "who", "type": "nominal", "title": None, "scale": {"domain": [a, b], "range": [AQUA, GREY]}, "legend": {"orient": "top"}},
         "tooltip": tip(("mode", "Mode", None), ("who", "Series", None), ("n", "Players", ","))}},
        bar_text(y, ",", x)])


@chart("after5")
def after5():
    rows = [{"mode": m, "after": lab, "pts": F[f"{k}_after5{t}"]} for m, k in (("Ranked", "r"), ("Standard", "s"))
            for lab, t in (("After 5+ losses in a row", "l"), ("After 5+ wins in a row", "w"))]
    y = q("pts", "change in win chance, % points", scale={"domain": [-6, 6]})
    x = {"x": o("after", sort=None), "xOffset": {"field": "mode", "sort": ["Ranked", "Standard"]}}
    return spec(rows, 300, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y, "color": mode_color(),
         "tooltip": tip(("mode", "Mode", None), ("after", "When", None), ("pts", "Change, points", "+.1f"))}},
        *hline(0)])


# --- streaks -----------------------------------------------------------------------
@chart("streaks_vs_luck")
def streaks_vs_luck():
    rows = []
    for mode, lab in MODES.items():
        for k in (5, 7, 10, 15):
            m = R["a02_streaks"][mode]["max_loss_streak"][f"ge{k}"]
            rows.append({"mode": lab, "streak": f"{k}+ losses in a row", "pct": m["ratio"] * 100, "real": m["real"], "coin": round(m["coin"])})
    y = q("pct", "% of luck")
    x = {"x": o("streak", sort=None), "xOffset": {"field": "mode", "sort": ["Ranked", "Standard"]}}
    return spec(rows, 320, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y, "color": mode_color(),
         "tooltip": tip(("mode", "Mode", None), ("streak", "Longest streak", None), ("real", "Real players", ","),
                        ("coin", "Expected from luck", ","), ("pct", "Real as % of luck", ".0f"))}},
        bar_text(y, ".0f", x), *hline(100, "what pure luck would give")])


@chart("near_50")
def near_50():
    rows = []
    for mode, key, lab in (("Ranked", "season1_min50", "Ranked (Season 1)"), ("Unranked", "season0_min50", "Standard")):
        n = R["a02_streaks"][mode]["near_50"][key]
        rows += [{"group": lab, "who": "Real players", "pct": n["real"] * 100}, {"group": lab, "who": "Coin flips", "pct": n["coin"] * 100}]
    y = q("pct", "% of players", scale={"domain": [0, 100]})
    x = {"x": o("group", sort=None), "xOffset": {"field": "who", "sort": ["Real players", "Coin flips"]}}
    return spec(rows, 280, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y,
         "color": {"field": "who", "type": "nominal", "title": None, "scale": {"domain": ["Real players", "Coin flips"], "range": [AQUA, GREY]},
                   "legend": {"orient": "top"}},
         "tooltip": tip(("group", "Mode", None), ("who", "Series", None), ("pct", "Share, %", ".1f"))}},
        bar_text(y, ".0f", x)])


@chart("after_streak")
def after_streak():
    def rows(res):
        out = []
        for mode, lab in MODES.items():
            for k, v in res["a02_streaks"][mode]["after_streak_curve"].items():
                if int(k) != 0 and v is not None and not (isinstance(v, float) and math.isnan(v)):
                    k = int(k)
                    out.append({"mode": lab, "streak": k, "pts": v,
                                "label": f"{abs(k)} {'win' if k > 0 else 'loss'}{'' if abs(k) == 1 else ('s' if k > 0 else 'es')} in a row"})
        return out
    return spec(windows(rows), 320, params=window_param(), transform=window_filter(), layer=[
        *hline(0),
        {"mark": {"type": "line", "point": {"size": 50, "filled": True}, "strokeWidth": 2}, "encoding": {
            "x": q("streak", "streak (losses left, wins right)", axis={"tickMinStep": 1, "grid": False}),
            "y": q("pts", "points"), "color": mode_color(),
            "tooltip": tip(("mode", "Mode", None), ("label", "Coming off", None), ("pts", "Points vs own record", "+.2f"))}}])


@chart("next_lobby")
def next_lobby():
    rows = []
    order = ["5+ losses", "3 losses", "1 loss", "1 win", "3 wins", "5+ wins"]
    for mode, lab in MODES.items():
        for b in order:
            v = R["a02_streaks"][mode]["next_lobby"][b]
            rows += [{"mode": lab, "streak": b, "who": "Your five teammates", "wr": v["teammates"] * 100},
                     {"mode": lab, "streak": b, "who": "The six opponents", "wr": v["enemies"] * 100}]
    return spec(rows, 300, params=[radio("mode", ["Standard", "Ranked"], "Mode ")], transform=[pick("mode")],
                mark={"type": "line", "point": {"size": 50, "filled": True}, "strokeWidth": 2}, encoding={
        "x": o("streak", "streak", sort=order),
        "y": q("wr", "win rate, %", scale={"zero": False, "domain": [49, 51.5]}),
        "color": {"field": "who", "type": "nominal", "title": None, "legend": {"orient": "top"},
                  "scale": {"domain": ["Your five teammates", "The six opponents"], "range": [AQUA, VIOLET]}},
        "tooltip": tip(("streak", "Coming off", None), ("who", "Group", None), ("wr", "Long-run win rate, %", ".2f"))})


# --- Standard's correction ---------------------------------------------------------
@chart("last5_order")
def last5_order():
    rows = []
    order = ["WWLLL", "WWWLL", "LWLWL", "WLWLW", "LLLWW", "LLWWW"]
    for mode, lab in MODES.items():
        for k, v in R["a08_experiments"][mode]["last5_order"].items():
            rows.append({"mode": lab, "pattern": k.split(" ")[0], "pts": v["excess_pts"], "n": v["n"]})
    y = q("pts", "points")
    x = {"x": o("pattern", "last five results", sort=order), "xOffset": {"field": "mode", "sort": ["Ranked", "Standard"]}}
    return spec(rows, 320, layer=[*hline(0),
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y, "color": mode_color(),
         "tooltip": tip(("mode", "Mode", None), ("pattern", "Last five", None), ("pts", "Points vs own record", "+.2f"), ("n", "Games", ","))}}])


@chart("memory")
def memory():
    rows = []
    for mode, lab in MODES.items():
        k = R["a09_memory_kernel"][mode]
        for i, (a, b) in enumerate(zip(k["lag_coef_pts"], k["null_lag_coef_pts"])):
            rows.append({"mode": lab, "lag": i + 1, "pts": a - b})
    return spec(rows, 300, layer=[*hline(0),
        {"mark": {"type": "line", "point": {"size": 50, "filled": True}, "strokeWidth": 2}, "encoding": {
            "x": q("lag", "games ago", axis={"tickMinStep": 1, "grid": False}),
            "y": q("pts", "points"), "color": mode_color(),
            "tooltip": tip(("mode", "Mode", None), ("lag", "Games ago", None), ("pts", "Points per past win", "+.2f"))}}])


@chart("tilt")
def tilt():
    rows = []
    order = ["under 50 min", "50-90 min", "1.5-6 h", "6-24 h", "1 day+"]
    for mode, lab in MODES.items():
        for (k, v), name in zip(R["a08_experiments"][mode]["tilt"].items(), order):
            rows += [{"mode": lab, "gap": name, "after": "After a loss", "pts": v["after_loss"]},
                     {"mode": lab, "gap": name, "after": "After a win", "pts": v["after_win"]}]
    return spec(rows, 300, params=[radio("mode", ["Ranked", "Standard"], "Mode ")], transform=[pick("mode")], layer=[*hline(0),
        {"mark": {"type": "line", "point": {"size": 50, "filled": True}, "strokeWidth": 2}, "encoding": {
            "x": o("gap", "time since last game", sort=order),
            "y": q("pts", "points"),
            "color": {"field": "after", "type": "nominal", "title": None, "legend": {"orient": "top"},
                      "scale": {"domain": ["After a loss", "After a win"], "range": [RED, AQUA]}},
            "tooltip": tip(("gap", "Gap", None), ("after", "Previous game", None), ("pts", "Points vs own record", "+.2f"))}}])


# --- teammates ---------------------------------------------------------------------
@chart("team_weaker")
def team_weaker():
    rows = [{"pos": r["pos"], "pct": r["team_weaker"] * 100, "side": "Teammates usually weaker" if r["team_weaker"] > 0.5 else "Teammates usually stronger"}
            for r in R["a03_teams"]["team_weaker_by_rank_order"]]
    y = q("pct", "% of games", scale={"domain": [0, 100]})
    x = {"x": o("pos", "your rank in the game (1 = best of 12)")}
    return spec(rows, 320, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y,
         "color": {"field": "side", "type": "nominal", "title": None, "legend": {"orient": "top"},
                   "scale": {"domain": ["Teammates usually weaker", "Teammates usually stronger"], "range": [RED, AQUA]}},
         "tooltip": tip(("pos", "Rank order", None), ("pct", "Teammates lower-rated, % of games", ".1f"))}},
        bar_text(y, ".0f", x), *hline(50)])


@chart("better_team")
def better_team():
    order = ["under 0.5", "0.5 to 1", "1 to 2", "2 to 3", "3 to 5", "5+"]
    rows = windows(lambda res: [{"gap": r["gap"], "wr": r["better_wr"] * 100, "n": r["n"]}
                                for r in res["a03_teams"]["better_team_wr_by_gap"] if r["n"] >= 200])
    y = q("wr", "win rate, %", scale={"domain": [45, 70]})
    x = {"x": o("gap", "team rank gap, sub-ranks", sort=order)}
    return spec(rows, 300, params=window_param(), transform=window_filter(), layer=[*hline(50, "coin flip"),
        {"mark": {"type": "line", "point": {"size": 60, "filled": True}, "strokeWidth": 2, "color": BLUE}, "encoding": {**x, "y": y,
         "tooltip": tip(("gap", "Rank gap", None), ("wr", "Higher-rated team wins, %", ".1f"), ("n", "Matches", ","))}},
        bar_text(y, ".1f", x, dy=-12)])


@chart("new_players")
def new_players():
    rows = [{"diff": f"{r['diff']} more", "wr": r["wr"] * 100, "n": r["n"]} for r in R["a03_teams"]["new_player_team_wr"] if r["diff"] <= 5]
    y = q("wr", "win rate, %", scale={"domain": [0, 60]})
    x = {"x": o("diff", "new players compared with the other team", sort=None)}
    return spec(rows, 300, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": ORANGE}, "encoding": {**x, "y": y,
         "tooltip": tip(("diff", "Extra new players", None), ("wr", "Win rate, %", ".1f"), ("n", "Matches", ","))}},
        bar_text(y, ".1f", x), *hline(50, "even game")])


# --- stomps ------------------------------------------------------------------------
@chart("lead20")
def lead20():
    order = ["0-5%", "5-10%", "10-15%", "15-20%", "20-30%", "30%+"]
    rows = windows(lambda res: [{"bin": r["bin"], "wr": r["ahead_wr"] * 100, "n": r["n"]} for r in res["a04_stomps"]["ahead_wr_by_lead20"]])
    y = q("wr", "win rate, %", scale={"domain": [0, 100]})
    x = {"x": o("bin", "how far ahead on souls at minute 20", sort=order)}
    return spec(rows, 300, params=window_param(), transform=window_filter(), layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": AQUA}, "encoding": {**x, "y": y,
         "tooltip": tip(("bin", "Lead at minute 20", None), ("wr", "Leading team wins, %", ".1f"), ("n", "Matches", ","))}},
        bar_text(y, ".0f", x), *hline(50)])


@chart("snowball")
def snowball():
    rows = [{"minute": f"minute {int(r['minute'])}", "m": int(r["minute"]), "lead": r["lead"] * 100, "wr": r["wr"] * 100}
            for r in R["a04_stomps"]["snowball_curves"] if r["lead"] <= 0.5]
    order = [f"minute {m}" for m in sorted({r["m"] for r in rows})]
    return spec(rows, 320, mark={"type": "line", "strokeWidth": 2}, encoding={
        "x": q("lead", "soul lead, %"), "y": q("wr", "win rate, %", scale={"domain": [50, 100]}),
        "color": {"field": "minute", "type": "ordinal", "sort": order, "title": "Lead measured at",
                  "scale": {"range": ["#3b6fb6", "#3f8fc0", "#45aeb5", "#5fc79a", "#9bd27a", "#d6c95a", "#f2a53a"]}},
        "tooltip": tip(("minute", "Measured at", None), ("lead", "Soul lead, %", ".0f"), ("wr", "Leading team wins, %", ".1f"))})


@chart("comeback_deficit")
def comeback_deficit():
    rows = [{"deficit": r["deficit"] / 1000, "end": r["deficit"] / 1000 + 2.5, "pct": r["share"] * 100,
             "label": f"{r['deficit'] / 1000:.1f}k to {r['deficit'] / 1000 + 2.5:.1f}k" if r["deficit"] < 60000 else "60k or more"}
            for r in R["a04_stomps"]["comeback_deficit"]]
    return spec(rows, 280, mark={"type": "bar", "color": AQUA}, encoding={
        "x": q("deficit", "souls behind, thousands", bin={"binned": True}, axis={"grid": False}),
        "x2": {"field": "end"}, "y": q("pct", "% of games"),
        "tooltip": tip(("label", "Deficit", None), ("pct", "% of games", ".1f"))})


@chart("one_sided_weekly")
def one_sided_weekly():
    rows = [{"week": r["week"][:10], "mode": MODES[r["match_mode"]], "pct": r["one_sided"] * 100, "n": r["n"]} for r in R["a04_stomps"]["weekly"]]
    last = max(r["week"] for r in rows)
    rows = [r for r in rows if r["week"] < last]  # the last week is partial
    marks = [{"day": "2026-09-16", "label": "Sep 16: comeback souls cut"}, {"day": "2026-10-30", "label": "Oct 30: comeback bonus raised"}]
    return spec(rows, 320, layer=[
        {"data": {"values": marks}, "mark": {"type": "rule", "strokeDash": [4, 3]}, "encoding": {"x": {"field": "day", "type": "temporal"}}},
        {"data": {"values": marks}, "mark": {"type": "text", "align": "right", "baseline": "top", "dx": -4, "y": 0, "fontSize": 11},
         "encoding": {"x": {"field": "day", "type": "temporal"}, "text": {"field": "label"}}},
        {"mark": {"type": "line", "point": {"size": 40, "filled": True}, "strokeWidth": 2}, "encoding": {
            "x": {"field": "week", "type": "temporal", "title": None},
            "y": q("pct", "% of games", scale={"domain": [0, 18]}), "color": mode_color(),
            "tooltip": tip(("week", "Week of", "%b %d"), ("mode", "Mode", None), ("pct", "One-sided, %", ".1f"), ("n", "Matches", ","))}}])


# --- smurfs and leavers ------------------------------------------------------------
@chart("hot_start")
def hot_start():
    rows = [{"w": int(r["w10"]), "wr": r["next10_wr"] * 100, "n": r["accounts"]} for r in R["a05_smurfs_leavers"]["next10_by_first10"]]
    return spec(rows, 300, layer=[*hline(50),
        {"mark": {"type": "line", "point": {"size": 60, "filled": True}, "strokeWidth": 2, "color": BLUE}, "encoding": {
            "x": q("w", "wins in first 10", axis={"tickMinStep": 1, "grid": False}),
            "y": q("wr", "next 10 win rate, %", scale={"domain": [40, 70]}),
            "tooltip": tip(("w", "Wins in first 10", None), ("wr", "Win rate in next 10, %", ".1f"), ("n", "Accounts", ","))}}])


@chart("leavers")
def leavers():
    order = ["0-10", "10-15", "15-20", "20-30", "30+"]
    rows = windows(lambda res: [{"mode": MODES[r["match_mode"]], "minute": r["minute"], "wr": r["short_team_wr"] * 100, "n": r["n"]}
                                for r in res["a05_smurfs_leavers"]["short_team_wr_by_leave_minute"]])
    y = q("wr", "win rate, %", scale={"domain": [0, 50]})
    x = {"x": o("minute", "minute the player left", sort=order), "xOffset": {"field": "mode", "sort": ["Ranked", "Standard"]}}
    return spec(rows, 300, params=window_param(), transform=window_filter(), layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2}, "encoding": {**x, "y": y, "color": mode_color(),
         "tooltip": tip(("mode", "Mode", None), ("minute", "First leaver at minute", None), ("wr", "Short team wins, %", ".1f"), ("n", "Matches", ","))}},
        bar_text(y, ".0f", x), *hline(50, "even game")])


# --- patches, regions, hours -------------------------------------------------------
@chart("lobby_spread")
def lobby_spread():
    rows = [{"week": r["week"][:10], "spread": r["spread"]} for r in R["a06_matchmaker_quality"]["weekly_lobby_spread"]]
    return spec(rows[:-1], 280, mark={"type": "line", "point": {"size": 40, "filled": True}, "strokeWidth": 2, "color": BLUE}, encoding={
        "x": {"field": "week", "type": "temporal", "title": None},
        "y": q("spread", "sub-ranks", scale={"domain": [0, 7]}),
        "tooltip": tip(("week", "Week of", "%b %d"), ("spread", "Spread, sub-ranks", ".2f"))})


@chart("gap_weekly")
def gap_weekly():
    rows = [{"week": r["week"][:10], "gap": r["gap"], "n": r["n"]} for r in R["a06_matchmaker_quality"]["weekly_gap"]]
    return spec(rows[:-1], 260, mark={"type": "line", "point": {"size": 40, "filled": True}, "strokeWidth": 2, "color": BLUE}, encoding={
        "x": {"field": "week", "type": "temporal", "title": None},
        "y": q("gap", "sub-ranks", scale={"domain": [0, 0.5]}),
        "tooltip": tip(("week", "Week of", "%b %d"), ("gap", "Gap, sub-ranks", ".2f"), ("n", "Matches", ","))})


@chart("gap_region")
def gap_region():
    rows = windows(lambda res: [{"region": r["reg"], "gap": r["gap"], "n": r["ranked"]}
                                for r in res["a06_matchmaker_quality"]["region_gap"] if r["gap"] is not None and r["ranked"] >= 1000])
    order = [r["region"] for r in rows if r["window"] == ALL]
    y = q("gap", "sub-ranks")
    x = {"x": o("region", sort=order)}
    return spec(rows, 300, params=window_param(), transform=window_filter(), layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": BLUE}, "encoding": {**x, "y": y,
         "tooltip": tip(("region", "Region", None), ("gap", "Gap, sub-ranks", ".2f"), ("n", "Ranked matches", ","))}},
        bar_text(y, ".2f", x)])


@chart("gap_hour")
def gap_hour():
    regions = ["North America", "Europe", "Asia", "South America", "Oceania"]
    rows = windows(lambda res: [{"region": reg, "h": r["h"], "gap": r["gap"], "n": r["n"]}
                                for reg in regions for r in res["a06_matchmaker_quality"]["hour_gap"].get(reg, []) if r["n"] >= 300])
    return spec(rows, 320, params=window_param(), transform=window_filter(), mark={"type": "line", "strokeWidth": 2}, encoding={
        "x": q("h", "local hour", axis={"tickMinStep": 3, "values": list(range(0, 24, 3))}),
        "y": q("gap", "sub-ranks"),
        "color": {"field": "region", "type": "nominal", "title": None, "legend": {"orient": "top", "columns": 3},
                  "scale": {"domain": regions, "range": [BLUE, ORANGE, AQUA, YELLOW, MAGENTA]}},
        "tooltip": tip(("region", "Region", None), ("h", "Local hour", None), ("gap", "Gap, sub-ranks", ".2f"), ("n", "Matches", ","))})


@chart("stomped_heroes")
def stomped_heroes():
    rows = [{"hero": r["hero"], "pct": r["stomped_rate"] * 100, "wr": r["wr"] * 100, "picks": r["picks"],
             "icon": f"img/heroes/{slug(r['hero'])}.webp"}
            for r in R["a06_matchmaker_quality"]["stomped_heroes"][:15]]
    y = {"field": "hero", "type": "nominal", "sort": None, "title": None}
    x = q("pct", "% of ranked games")
    return spec(rows, {"step": 30}, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": BLUE, "height": 14}, "encoding": {"y": y, "x": x,
         "tooltip": tip(("hero", "Hero", None), ("pct", "Lost one-sidedly, %", ".1f"),
                        ("wr", "Win rate, %", ".1f"), ("picks", "Ranked games", ","))}},
        {"mark": {"type": "image", "width": 26, "height": 26, "xOffset": 18}, "encoding": {"y": y, "x": x, "url": {"field": "icon"}}}])


# --- climbing ----------------------------------------------------------------------
@chart("win_points")
def win_points():
    labels = ["0", "1", "2", "3", "4", "5", "6+"]
    rows = [{"streak": labels[int(r["streak"])], "pts": r["typical"], "n": r["n"]} for r in R["a07_climb"]["win_points_by_streak"]]
    y = q("pts", "points")
    x = {"x": o("streak", "win streak", sort=None)}
    return spec(rows, 280, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": AQUA}, "encoding": {**x, "y": y,
         "tooltip": tip(("streak", "Wins in a row going in", None), ("pts", "Points for the win", ","), ("n", "Wins counted", ","))}},
        bar_text(y, "+,", x)])


@chart("ranked_up")
def ranked_up():
    rows = [{"record": r["record"], "pct": r["ranked_up"] * 100, "n": r["players"]} for r in R["a07_climb"]["ranked_up_by_record"]]
    y = q("pct", "% who ranked up", scale={"domain": [0, 100]})
    x = {"x": o("record", "win rate this season", sort=None)}
    return spec(rows, 300, layer=[
        {"mark": {"type": "bar", "cornerRadiusEnd": 2, "color": BLUE}, "encoding": {**x, "y": y,
         "tooltip": tip(("record", "Win rate", None), ("pct", "Ranked up, %", ".0f"), ("n", "Players", ","))}},
        bar_text(y, ".0f", x)])


# --- predictability ----------------------------------------------------------------
@chart("calibration")
def calibration():
    rows = []
    for mode, lab in MODES.items():
        c = R["a08_experiments"][mode]["calibration"]
        rows += [{"mode": lab, "diff": d * 100, "wr": w * 100} for d, w in zip(c["diff"], c["team1_wr"])]
    return spec(rows, 320, layer=[*hline(50),
        {"mark": {"type": "line", "point": {"size": 25, "filled": True}, "strokeWidth": 2}, "encoding": {
            "x": q("diff", "edge on paper, points"),
            "y": q("wr", "win rate, %", scale={"domain": [25, 75]}), "color": mode_color(),
            "tooltip": tip(("mode", "Mode", None), ("diff", "Edge on paper, points", "+.1f"), ("wr", "Team wins, %", ".1f"))}}])


def main() -> None:
    fetch_icons()
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    import re
    used = set(re.findall(r'chart\("(\w+)"', "".join(p.read_text() for p in (ROOT / "docs").glob("*.md"))))
    for name in sorted(used):
        (OUT / f"{name}.json").write_text(json.dumps(SPECS[name](), separators=(",", ":"), allow_nan=False))
    size = sum(p.stat().st_size for p in OUT.glob("*.json"))
    print(f"wrote {len(used)} chart specs, {size / 1024:.0f} KB" + ("" if RR is not None else "  (no recent-window results yet)"))


if __name__ == "__main__":
    main()
