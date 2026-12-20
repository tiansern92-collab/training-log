#!/usr/bin/env python3
"""Summarise Matt's training record.

Weekly running km (history file before 30 Nov 2026, sessions.csv after),
shoe mileage, this week vs target, and load history per exercise.
Writes reports/summary.md and prints the same text.

Also writes reports/progress.md (flags against limits, running and gym
progress) via scripts/progress.py.

Usage: python3 scripts/summary.py
"""
import csv
import datetime as dt
from collections import defaultdict, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SESSIONS_FROM = dt.date(2026, 11, 30)   # weeks from here are computed from sessions.csv
SHOE_START = dt.date(2026, 9, 14)       # NB 565v7 first used w/c 14 Sep 2026
SHOE_LIFE_KM = 800
SGT = dt.timezone(dt.timedelta(hours=8))


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def to_date(s):
    return dt.date.fromisoformat(s.strip())


def to_float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def weekly_km():
    weeks = OrderedDict()
    for r in read("weekly_km_history.csv"):
        weeks[to_date(r["week_start"])] = {
            "km": float(r["km"]), "estimate": r["estimate"].strip() == "yes", "source": "history"}
    run_weeks = defaultdict(lambda: {"km": 0.0, "estimate": False, "source": "sessions"})
    for r in read("sessions.csv"):
        if not r["type"].startswith("run_"):
            continue
        km = to_float(r["distance_km"])
        if km is None:
            continue
        wk = monday(to_date(r["date"]))
        if wk < SESSIONS_FROM:
            continue
        run_weeks[wk]["km"] += km
        if r["distance_estimate"].strip() == "yes":
            run_weeks[wk]["estimate"] = True
    for wk in sorted(run_weeks):
        weeks[wk] = run_weeks[wk]
    return OrderedDict(sorted(weeks.items()))


def main():
    today = dt.datetime.now(SGT).date()
    this_week = monday(today)
    weeks = weekly_km()
    targets = {to_date(r["week_start"]): r for r in read("targets.csv")}

    out = [f"# Training summary", f"Generated {dt.datetime.now(SGT):%a %d %b %Y, %H:%M} SGT", ""]

    out += ["## Weekly running km", "", "| Week of | km | Target | Note |", "|---|---:|---:|---|"]
    for wk, w in weeks.items():
        t = targets.get(wk)
        tgt = t["target_km"] if t else ""
        note = []
        if w["estimate"]:
            note.append("includes estimates")
        if t and t["notes"]:
            note.append(t["notes"])
        if wk == this_week:
            note.append("this week, in progress")
        out.append(f"| {wk:%d %b %Y} | {w['km']:.2f} | {tgt} | {'; '.join(note)} |")
    out.append("")

    shoe = sum(w["km"] for wk, w in weeks.items() if wk >= SHOE_START)
    out += ["## Shoe", "", f"NB 565v7: **{shoe:.1f} km** of an assumed {SHOE_LIFE_KM} km "
            f"({shoe / SHOE_LIFE_KM:.0%}). Sum of weekly totals from {SHOE_START:%d %b %Y}.", ""]

    if this_week in targets:
        done = weeks.get(this_week, {"km": 0.0})["km"]
        tgt = float(targets[this_week]["target_km"])
        out += ["## This week", "", f"{done:.1f} of {tgt:g} km ({done / tgt:.0%}).", ""]

    history = defaultdict(list)
    for r in read("lifts.csv"):
        history[r["exercise"]].append(r)
    out += ["## Load history by exercise", ""]
    for ex in sorted(history):
        out.append(f"**{ex}**")
        for r in history[ex]:
            reps = f"{r['sets']} × {r['reps']}" if r["reps"] else f"{r['sets']} sets"
            score = r["score"] or "no score"
            note = f" — {r['notes']}" if r["notes"] else ""
            out.append(f"- {r['date']}: {reps} at {r['load'] or 'n/a'}, score {score}{note}")
        out.append("")

    games = read("games.csv")
    over = [g for g in games if to_float(g["minutes_played"]) and float(g["minutes_played"]) > 60]
    out += ["## Games", "", f"{len(games)} logged; {len(over)} over the 60-min plan.", ""]

    text = "\n".join(out)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "summary.md").write_text(text, encoding="utf-8")
    print(text)

    import progress  # same folder
    prog = progress.build()
    (ROOT / "reports" / "progress.md").write_text(prog, encoding="utf-8")
    print("\n" + prog)
    import hashlib
    h = hashlib.sha256()
    for f in sorted(DATA.glob("*.csv")) + [ROOT / "research" / "elite-benchmarks.csv"]:
        if f.exists():
            h.update(f.read_bytes())
    (ROOT / "reports" / "data-hash.txt").write_text(h.hexdigest() + "\n", encoding="utf-8")
    import progress_html
    (ROOT / "reports" / "progress.html").write_text(progress_html.build(), encoding="utf-8")
    focus = progress_html.focus_lines()
    extra = "\n## Focus groups for next week's plan\n\n" + ("\n".join(f"- {x}" for x in focus) or "- None.") + "\n"
    with open(ROOT / "reports" / "progress.md", "a", encoding="utf-8") as fh:
        fh.write(extra)
    print(extra)


if __name__ == "__main__":
    main()
