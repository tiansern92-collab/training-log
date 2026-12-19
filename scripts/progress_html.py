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


def gym_rows():
    hist = defaultdict(list)
    for r in p.read("lifts.csv"):
        if r["sets"] in ("0", "") or not r["load"] or r["load"] == "not recorded":
            continue
        hist[r["exercise"]].append(r)
    last_any = max(r["date"] for h in hist.values() for r in h)
    cutoff = (dt.date.fromisoformat(last_any) - dt.timedelta(days=21)).isoformat()
    out = []
    for ex, h in sorted(hist.items()):
        if h[-1]["date"] < cutoff or "Circuit" in ex:
            continue  # not done in the last 3 weeks of logs
        start = max((i for i, r in enumerate(h) if re.search(r"baseline|not comparable", r["notes"], re.I)),
                    default=0)
        f, l = h[start], h[-1]
        a, b = p.load_kg(f["load"]), p.load_kg(l["load"])
        unit = "kg"
        if a is None or b is None or ("bodyweight" in f["load"] and b is not None):
            if "bodyweight" in f["load"] and b is not None:
                a = 0.0
            else:
                m = lambda r: re.match(r"\d+", r["reps"] or "")
                a = float(m(f).group()) if m(f) else None
                b = float(m(l).group()) if m(l) else None
                unit = "reps/set"
        out.append({"ex": ex, "first": f"{f['load']}", "latest": l["load"], "fd": f["date"], "ld": l["date"],
                    "a": a, "b": b, "unit": unit, "score": l["score"] or "?", "n": len(h) - start})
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
    data = {"weeks": week_data, "gym": gym_rows(), "flags": fl, "shoe": round(shoe, 1),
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
