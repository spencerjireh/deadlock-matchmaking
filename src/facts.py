"""Named headline numbers, derived from results/*.json.

One place that both the site text (via site_macros.py) and the publishing checks
(checks.py, claims.yml) read from. Each fact has a kind, which decides how far it
may move between two refreshes before the checks complain:

  share  a 0..1 proportion       pts    percentage points
  count  a growing tally         raw    anything else (sub-ranks, rank points, minutes)
  text   names and dates
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANALYSES = ["a01_overview", "a02_streaks", "a03_teams", "a04_stomps", "a05_smurfs_leavers",
            "a06_matchmaker_quality", "a07_climb", "a08_experiments", "a09_memory_kernel"]
RECENT = ["a02_streaks", "a03_teams", "a04_stomps", "a05_smurfs_leavers", "a06_matchmaker_quality"]


def load(results_dir: Path | None = None) -> dict:
    d = results_dir or ROOT / "results"
    return {n: json.loads((d / f"{n}.json").read_text()) for n in ANALYSES}


def load_recent(results_dir: Path | None = None) -> dict:
    d = (results_dir or ROOT / "results") / "recent"
    return {n: json.loads((d / f"{n}.json").read_text()) for n in RECENT}


def by(rows: list[dict], key: str, value, **more) -> dict:
    for r in rows:
        if r[key] == value and all(r[k] == v for k, v in more.items()):
            return r
    raise KeyError(f"no row with {key}={value!r} {more}")


def facts(R: dict) -> dict[str, tuple]:
    f: dict[str, tuple] = {}

    def put(kind, **kw):
        for k, v in kw.items():
            f[k] = (v, kind)

    a1, a2, a3, a4, a5, a6, a7, a8, a9 = (R[n] for n in ANALYSES)
    rk, st = a2["Ranked"], a2["Unranked"]

    # --- the data set
    put("count", matches=a1["matches"], players=a1["players"],
        ranked_matches=a1["by_mode"]["Ranked"]["matches"], standard_matches=a1["by_mode"]["Unranked"]["matches"],
        ranked_players=a1["players_by_mode"]["Ranked"], player_games=rk["player_games"] + st["player_games"])
    put("share", ranked_share=a1["ranked_share"])
    put("raw", median_minutes=a1["by_mode"]["Unranked"]["median_min"])
    put("text", first_day=a1["first_match"][:10], last_day=a1["last_match"][:10])

    # --- streaks against luck
    put("share", coin_ge5=a2["coin_100_games"]["ge5"], coin_ge7=a2["coin_100_games"]["ge7"],
        coin_ge10=a2["coin_100_games"]["ge10"])
    for tag, m in (("r", rk), ("s", st)):
        ms = m["max_loss_streak"]
        put("count", **{f"{tag}_ge10_real": ms["ge10"]["real"], f"{tag}_ge10_coin": round(ms["ge10"]["coin"])})
        put("raw", **{f"{tag}_ge10_ratio": ms["ge10"]["ratio"], f"{tag}_ge5_ratio": ms["ge5"]["ratio"],
                      f"{tag}_ge15_ratio": ms["ge15"]["ratio"],
                      f"{tag}_longest_real": m["longest"]["real"], f"{tag}_longest_coin": m["longest"]["coin"]})
        aw = m["after_win_streak"]["loss>=3_after_win>=3"]
        put("share", **{f"{tag}_after_win_real": aw["real"], f"{tag}_after_win_luck": aw["shuffled"]})
        a = m["after_streak"]
        put("pts", **{f"{tag}_after5l": a["5+ losses"]["excess_pts"], f"{tag}_after5w": a["5+ wins"]["excess_pts"],
                      f"{tag}_after3l": a["3 losses"]["excess_pts"], f"{tag}_after3w": a["3 wins"]["excess_pts"],
                      f"{tag}_after1l": a["1 loss"]["excess_pts"], f"{tag}_after1w": a["1 win"]["excess_pts"]})
        nl = m["next_lobby"]
        put("share", **{f"{tag}_lobby_5l": nl["5+ losses"]["others"], f"{tag}_lobby_5w": nl["5+ wins"]["others"],
                        f"{tag}_mates_5w": nl["5+ wins"]["teammates"], f"{tag}_enemies_5w": nl["5+ wins"]["enemies"],
                        f"{tag}_mates_5l": nl["5+ losses"]["teammates"], f"{tag}_enemies_5l": nl["5+ losses"]["enemies"]})
    put("share", r_near50_real=rk["near_50"]["season1_min50"]["real"], r_near50_coin=rk["near_50"]["season1_min50"]["coin"],
        s_near50_real=st["near_50"]["season0_min50"]["real"], s_near50_coin=st["near_50"]["season0_min50"]["coin"])

    # --- Standard's correction: order of recent results, memory
    for tag, mode in (("r", "Ranked"), ("s", "Unranked")):
        l5 = {k.split(" ")[0]: v["excess_pts"] for k, v in a8[mode]["last5_order"].items()}
        put("pts", **{f"{tag}_wwwll": l5["WWWLL"], f"{tag}_llwww": l5["LLWWW"], f"{tag}_wwlll": l5["WWLLL"],
                      f"{tag}_lllww": l5["LLLWW"], f"{tag}_wlwlw": l5["WLWLW"], f"{tag}_lwlwl": l5["LWLWL"]})
        k = a9[mode]
        lag = [a - b for a, b in zip(k["lag_coef_pts"], k["null_lag_coef_pts"])]
        put("pts", **{f"{tag}_lag{i + 1}": lag[i] for i in range(6)})
        put("pts", **{f"{tag}_lag_far": sum(lag[6:]) / len(lag[6:]),
                      f"{tag}_pair": k["streak2_coef_pts"] - k["null_streak2_coef_pts"]})
        t = a8[mode]["tilt"]
        put("pts", **{f"{tag}_tilt_fast": t["< 50 min (back to back)"]["after_loss"],
                      f"{tag}_tilt_break": t["1.5-6 h"]["after_loss"]})
        p = a8[mode]["predictability"]
        put("share", **{f"{tag}_predict": p["accuracy_pick_higher_wr_team"], f"{tag}_predict_top10": p["favourite_wr_top10pct_gap"],
                        f"{tag}_predict_top01": p["favourite_wr_top0.1pct_gap"]})
        put("raw", **{f"{tag}_auc": p["auc"]})
        put("count", **{f"{tag}_predict_matches": p["matches"]})

    # --- teammates and new players
    pos = {r["pos"]: r["team_weaker"] for r in a3["team_weaker_by_rank_order"]}
    put("share", top_team_weaker=pos[1], sixth_team_weaker=pos[6], seventh_team_weaker=pos[7], bottom_team_weaker=pos[12],
        worst_on_best=a3["worst_player_on_best_players_team"], within_one=a3["ranked_team_gap"]["within_one"],
        better_wr=a3["ranked_team_gap"]["better_wr"],
        better_wr_close=by(a3["better_team_wr_by_gap"], "gap", "under 0.5")["better_wr"],
        better_wr_far=by(a3["better_team_wr_by_gap"], "gap", "2 to 3")["better_wr"],
        any_new=a3["lobby_mix"]["any_new"], new_vs_200=a3["lobby_mix"]["new_vs_200"],
        **{f"new{k}": by(a3["new_player_team_wr"], "diff", k)["wr"] for k in (1, 2, 3, 4)})
    put("raw", mean_gap=a3["ranked_team_gap"]["mean_gap"],
        lq_5w=a3["losers_queue"]["5+ wins"]["mates_minus_enemies"], lq_5l=a3["losers_queue"]["5+ losses"]["mates_minus_enemies"])
    put("count", rank_lobbies=a3["ranked_team_gap"]["n"])

    # --- stomps and comebacks
    put("share", one_sided=a4["All"]["one_sided"], r_one_sided=a4["Ranked"]["one_sided"], s_one_sided=a4["Unranked"]["one_sided"],
        stomp_lt25=a4["All"]["stomp_lt25"], winner_behind=a4["All"]["winner_was_behind"], winner_down10k=a4["All"]["winner_down_10k"],
        lead_small=by(a4["ahead_wr_by_lead20"], "bin", "0-5%")["ahead_wr"],
        lead_mid=by(a4["ahead_wr_by_lead20"], "bin", "10-15%")["ahead_wr"],
        lead_big=by(a4["ahead_wr_by_lead20"], "bin", "20-30%")["ahead_wr"],
        lead_huge=by(a4["ahead_wr_by_lead20"], "bin", "30%+")["ahead_wr"])
    top = a4["biggest_comebacks"][0]
    put("raw", comeback_deficit=top["deficit"], comeback_minute=top["at_minute"], comeback_length=top["minutes"])
    put("text", comeback_day=top["start_time"][:10], comeback_mode="Standard" if top["match_mode"] == "Unranked" else "Ranked")
    wk = [w for w in a4["weekly"] if w["match_mode"] == "Ranked"]
    early = [w["one_sided"] for w in wk if w["week"] < "2026-09-14"]
    late = [w["one_sided"] for w in wk if w["week"] >= "2026-11-09"]
    put("share", r_os_early=sum(early) / len(early), r_os_peak=max(w["one_sided"] for w in wk), r_os_late=sum(late) / len(late))

    # --- smurfs and leavers
    s = a5["smurfs"]
    put("count", smurf_pool=s["low_start"], smurf_found=s["low_start_14_of_20"], smurf_luck=round(s["luck_expected_low_start"]),
        smurf_excess=round(s["excess"]))
    put("share", smurf_excess_share=s["excess"] / s["low_start"], hot_next10=a5["next10_wr_after_7plus_of_10"],
        r_leaver=by(a5["leaver_rate"], "match_mode", "Ranked")["any_leaver"],
        s_leaver=by(a5["leaver_rate"], "match_mode", "Unranked")["any_leaver"],
        r_short_wr=a5["short_team_wr"]["Ranked"], s_short_wr=a5["short_team_wr"]["Unranked"],
        r_short_early=by(a5["short_team_wr_by_leave_minute"], "match_mode", "Ranked", minute="0-10")["short_team_wr"],
        r_short_late=by(a5["short_team_wr_by_leave_minute"], "match_mode", "Ranked", minute="30+")["short_team_wr"],
        r_leave_at_end=by(a5["leave_timing"], "match_mode", "Ranked")["within_2min_of_end"])
    put("raw", r_leave_median=by(a5["leave_timing"], "match_mode", "Ranked")["median_min_before_end"])

    # --- patches, regions, time of day
    reg = {r["reg"]: r["gap"] for r in a6["region_gap"]}
    put("raw", gap_na=reg["North America"], gap_eu=reg["Europe"], gap_asia=reg["Asia"], gap_sa=reg["South America"],
        gap_oce=reg["Oceania"])
    na = {r["h"]: r["gap"] for r in a6["hour_gap"]["North America"]}
    put("raw", na_gap_evening=na[18], na_gap_night=na[5])
    sp = a6["weekly_lobby_spread"]
    put("raw", spread_start=sp[1]["spread"], spread_peak=max(w["spread"] for w in sp), spread_now=sp[-1]["spread"])
    put("text", stomped_heroes=", ".join(h["hero"] for h in a6["stomped_heroes"][:5]),
        most_stomped_hero=a6["stomped_heroes"][0]["hero"])
    put("share", most_stomped_rate=a6["stomped_heroes"][0]["stomped_rate"])

    # --- climbing
    win = {r["streak"]: r["typical"] for r in a7["win_points_by_streak"]}
    lp = a7["loss_points"]
    be = a7["break_even_wr"]
    put("raw", win_base=win[0], win_s2=win[2], win_s3=win[3], win_s4=win[4], win_s5=win[5],
        loss_plain=lp["without_shields"], loss_actual=lp["actual"], avg_win=-lp["actual"] * (1 - be) / be,
        stretch_gain=a7["first_48_at_60pct"]["mean_gain"])
    rec = {r["record"]: r for r in a7["ranked_up_by_record"]}
    put("share", shield_share=lp["shield_used_share"], break_even=be,
        up_u45=rec["under 45%"]["ranked_up"], up_45_48=rec["45 to 48%"]["ranked_up"], up_48_50=rec["48 to 50%"]["ranked_up"],
        up_50_52=rec["50 to 52%"]["ranked_up"], losing_up=a7["losing_record"]["ranked_up"],
        losing_gained=a7["losing_record"]["gained_points"], stretch_up=a7["first_48_at_60pct"]["ranked_up"])
    put("count", stretches=a7["first_48_at_60pct"]["stretches"], losing_players=a7["losing_record"]["players"])
    return f


def values(R: dict) -> dict:
    return {k: v for k, (v, _) in facts(R).items()}


if __name__ == "__main__":
    for k, (v, kind) in facts(load()).items():
        print(f"{k:24s} {kind:6s} {v}")
