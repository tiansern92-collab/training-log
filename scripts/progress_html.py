#!/usr/bin/env python3
"""Build reports/progress.html: a one-page visual of the progress report.

Uses the same data and rules as scripts/progress.py. Called by summary.py;
run alone with: python3 scripts/progress_html.py
"""
import datetime as dt
import html
import json
import re
from collections import defaultdict
from pathlib import Path

import progress as p

ROOT = Path(__file__).resolve().parent.parent
SHOE_START, SHOE_LIFE = dt.date(2026, 9, 14), 800


GROUP = {"gym_lower": "Legs", "gym_strength": "Legs", "gym_power": "Legs", "gym_upper": "Upper",
         "pullups": "Pull-ups and core"}


def measure(r):
    """(value, unit) for one lift row: heaviest kg, else reps per set, else seconds."""
    kg = p.load_kg(r["load"])
    if kg is not None:
        return kg, "kg"
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*(s\b)?", r["reps"] or "")
    if m:
        return float(m.group(1)), ("s" if m.group(2) else "reps")
    return None, ""


def verdict(scores):
    """Next step from CLAUDE.md load rules, on the last two scores."""
    sc = [num for num in (p.num(x) for x in scores[-2:])]
    last = sc[-1] if sc else None
    if last is None:
        return "No score", "miss"
    if last >= 8:
        return "Down 1 step", "down"
    if last <= 2:
        return "Up 2 steps", "up"
    if len(sc) == 2 and sc[0] is not None and sc[0] <= 5 and last <= 5:
        return "Up 1 step", "up"
    if last <= 5:
        return "Can try +1", "up"
    return "Hold", "hold"


def gym_rows():
    hist = defaultdict(list)
    for r in p.read("lifts.csv"):
        if r["session"] not in GROUP or r["sets"] in ("0", "") or "not recorded" in r["load"]:
            continue
        v, unit = measure(r)
        if v is None:
            continue
        hist[r["exercise"]].append({"d": r["date"], "v": v, "unit": unit, "load": r["load"], "sets": r["sets"],
                                    "reps": r["reps"], "score": r["score"], "grp": GROUP[r["session"]],
                                    "nc": bool(re.search(r"not comparable|baseline", r["notes"], re.I))})
    last_any = max(x["d"] for h in hist.values() for x in h)
    cutoff = (dt.date.fromisoformat(last_any) - dt.timedelta(days=14)).isoformat()
    plan = (ROOT / "plan" / "current.md").read_text(encoding="utf-8").lower()
    lifts = []
    for ex, h in hist.items():
        in_plan = ex.split(" (")[0].lower() in plan
        if "Wall-drive" in ex or (h[-1]["d"] < cutoff and not in_plan):
            continue  # dropped from the plan
        for i in range(1, len(h)):
            if h[i]["unit"] != h[i - 1]["unit"]:
                h[i]["nc"] = True
        v, cls = verdict([x["score"] for x in h])
        same = [x for x in h if x["unit"] == h[-1]["unit"]]
        d = same[-1]["v"] - same[0]["v"]
        u = {"kg": " kg", "s": " s"}.get(h[-1]["unit"], " reps")
        since = dt.date.fromisoformat(same[0]["d"])
        change = ("first session" if len(h) == 1 else
                  f"{d:+g}{u} since {since.day} {since:%b}" if d else f"held since {since.day} {since:%b}")
        lifts.append({"ex": ex, "grp": h[-1]["grp"], "pts": h, "verdict": v, "vc": cls, "change": change})
    order = {"Legs": 0, "Upper": 1, "Pull-ups and core": 2}
    lifts.sort(key=lambda x: (order[x["grp"]], x["ex"]))
    # session report cards: each gym date, every lift against its previous session
    cards = defaultdict(list)
    for ex, h in hist.items():
        for i, x in enumerate(h):
            prev = h[i - 1] if i else None
            ch = None if not prev or prev["unit"] != x["unit"] else x["v"] - prev["v"]
            cards[(x["d"], x["grp"])].append({"ex": ex, "load": x["load"], "sets": x["sets"], "reps": x["reps"],
                                              "score": x["score"], "ch": ch, "unit": x["unit"], "first": not prev})
    sessions = [{"d": d, "grp": g, "rows": rows} for (d, g), rows in sorted(cards.items(), reverse=True)][:8]
    return lifts, sessions


def benchmarks():
    """research/elite-benchmarks.csv rows (written by the benchmark thread), or [] if missing."""
    f = ROOT / "research" / "elite-benchmarks.csv"
    if not f.exists():
        return []
    import csv
    out = []
    with open(f, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            m, rec, el = p.num(r.get("matt_value")), p.num(r.get("recreational_value")), p.num(r.get("elite_value"))
            if el is None:
                continue
            lower = (r.get("better") or "").strip().lower() == "lower"
            pos = None
            if m is not None:
                if rec is not None and rec != el:
                    pos = (m - rec) / (el - rec)
                else:
                    pos = (el / m) if lower else (m / el)
                pos = max(0.0, min(1.0, pos))
            out.append({"metric": r.get("metric", ""), "unit": r.get("unit", ""), "matt": m, "rec": rec, "elite": el,
                        "lower": lower, "pos": pos, "date": r.get("matt_date", ""),
                        "src": r.get("elite_source", ""), "notes": r.get("notes", ""),
                        "has_rec": rec is not None})
    return out


def games():
    out = []
    for r in p.read("games.csv")[-12:]:
        out.append({"d": r["date"], "min": p.num(r["minutes_played"]), "pos": r["positions"],
                    "cc": p.num(r.get("chances_created")), "tc": p.num(r.get("team_chances")),
                    "rpe": r["rpe"]})
    return out


def build():
    today = dt.datetime.now(p.SGT).date()
    runs = p.runs()
    weeks = p.weekly_km(runs)
    targets = {dt.date.fromisoformat(r["week_start"]): float(r["target_km"]) for r in p.read("targets.csv")}
    fl = p.flags(today, runs, weeks, {k: {"target_km": v} for k, v in targets.items()})
    wk_list = list(weeks)[-12:]
    week_data = []
    for wk in wk_list:
        wr = [r for r in runs if p.monday(r["d"]) == wk]
        week_data.append({"wk": f"{wk:%d %b}", "km": round(weeks[wk], 1), "target": targets.get(wk),
                          "longest": max((r["min"] or 0 for r in wr), default=None) or None,
                          "now": wk == p.monday(today)})
    shoe = sum(k for w, k in weeks.items() if w >= SHOE_START)
    this = weeks.get(p.monday(today), 0.0)
    lifts, sessions = gym_rows()
    long, quality = p.hr_sessions()
    data = {"weeks": week_data, "bench": benchmarks(), "games": games(), "long": long, "quality": quality, "lifts": lifts, "sessions": sessions, "flags": fl, "shoe": round(shoe, 1),
            "this": round(this, 1), "target": targets.get(p.monday(today)),
            "generated": f"{dt.datetime.now(p.SGT):%a %d %b %Y, %H:%M} SGT"}
    tpl = (ROOT / "scripts" / "progress_template.html").read_text(encoding="utf-8")
    js = json.dumps(data).replace("</", "<\\/")
    return tpl.replace("/*DATA*/null", js)


def main():
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "progress.html").write_text(build(), encoding="utf-8")
    print("wrote reports/progress.html")


if __name__ == "__main__":
    main()
