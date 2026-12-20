#!/usr/bin/env python3
"""Progress report and limit checks for Matt's training.

Reads data/*.csv and writes reports/progress.md (also printed):
  1. Flags: this week's running against the target and the fixed limits
  2. Running progress: last 8 weeks of km, runs, longest run, easy pace and HR
  3. Gym progress: first vs latest load and score per exercise
Called by scripts/summary.py, or run on its own: python3 scripts/progress.py
"""
import csv
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SGT = dt.timezone(dt.timedelta(hours=8))
RUN_CAP, LONG_CAP, EASY_HR_CAP = 40, 55, 138
WEEKS_SHOWN = 8


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def pace(mins, km):
    if not mins or not km:
        return ""
    p = mins / km
    return f"{int(p)}:{round((p % 1) * 60):02d}/km"


def load_kg(text):
    """Heaviest kg figure in a free-text load ('2 x 35 kg', 'bar + 25 kg per side')."""
    vals = [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*kg", text or "")]
    return max(vals) if vals else None


def runs():
    out = []
    for r in read("sessions.csv"):
        if r["type"].startswith("run_") and r["status"] in ("done", "partial", "unplanned"):
            r["d"] = dt.date.fromisoformat(r["date"])
            r["min"], r["km"], r["hr"] = num(r["duration_min"]), num(r["distance_km"]), num(r["avg_hr"])
            r["maxhr"] = num(r["max_hr"])
            out.append(r)
    return out


def weekly_km(all_runs):
    """Weekly km: history file before 30 Nov 2026, sessions.csv after (same split as summary.py)."""
    weeks = {dt.date.fromisoformat(r["week_start"]): float(r["km"]) for r in read("weekly_km_history.csv")}
    for r in all_runs:
        wk = monday(r["d"])
        if wk >= dt.date(2026, 11, 30) and r["km"]:
            weeks[wk] = weeks.get(wk, 0.0) + r["km"]
    return dict(sorted(weeks.items()))


def flags(today, all_runs, weeks, targets):
    wk = monday(today)
    out = []
    km = weeks.get(wk, 0.0)
    if wk in targets:
        tgt = float(targets[wk]["target_km"])
        if km > tgt:
            out.append(f"Week of {wk:%d %b}: {km:.1f} km against a {tgt:g} km target ({km / tgt:.0%}).")
    prev = [k for w, k in weeks.items() if w < wk]
    if prev and prev[-1] and km > prev[-1] * 1.10:
        out.append(f"{km:.1f} km is {km / prev[-1] - 1:+.0%} on last week's {prev[-1]:.1f} km (rule: ≤ +10%).")
    this = [r for r in all_runs if monday(r["d"]) == wk]
    for r in this:
        cap = LONG_CAP if r["type"] == "run_long" else RUN_CAP
        if r["min"] and r["min"] > cap:
            out.append(f"{r['d']:%a %d %b}: {r['min']:g} min run, cap {cap}.")
        if r["type"] in ("run_easy", "run_long") and r["hr"] and r["hr"] > EASY_HR_CAP:
            out.append(f"{r['d']:%a %d %b}: easy run averaged {r['hr']:g} bpm, cap {EASY_HR_CAP}.")
    no_hr = defaultdict(int)
    for r in this:
        if not r["hr"] and not r["maxhr"]:
            no_hr[r["d"]] += 1
    for d, n in sorted(no_hr.items()):
        out.append(f"{d:%a %d %b}: {n} run{'s' if n > 1 else ''} with no HR figure logged (strap rule).")
    if this and not any(r["type"] == "run_long" and (r["min"] or 0) >= 45 for r in this):
        out.append(f"No long run of 45 min or more yet in the week of {wk:%d %b}.")
    return out


def running_table(all_runs, weeks):
    rows = ["| Week of | km | Runs | Longest | Easy pace | Easy avg HR |", "|---|---:|---:|---:|---|---:|"]
    for wk in list(weeks)[-WEEKS_SHOWN:]:
        wr = [r for r in all_runs if monday(r["d"]) == wk]
        longest = max((r["min"] or 0 for r in wr), default=0)
        easy = [r for r in wr if r["type"] in ("run_easy", "run_long") and r["min"] and r["km"]
                and r["distance_estimate"] != "yes"]
        e_min, e_km = sum(r["min"] for r in easy), sum(r["km"] for r in easy)
        hrs = [r["hr"] for r in easy if r["hr"]]
        rows.append(f"| {wk:%d %b} | {weeks[wk]:.1f} | {len(wr) or '–'} | "
                    f"{f'{longest:g} min' if longest else '–'} | {pace(e_min, e_km) or '–'} | "
                    f"{round(sum(hrs) / len(hrs)) if hrs else '–'} |")
    return rows


def gym_table():
    hist = defaultdict(list)
    for r in read("lifts.csv"):
        if r["sets"] in ("0", "") or not r["load"] or r["load"] == "not recorded":
            continue
        hist[r["exercise"]].append(r)
    rows = ["| Exercise | First | Latest | Change | Sessions |", "|---|---|---|---|---:|"]
    for ex in sorted(hist):
        h = hist[ex]
        # restart from the last row marked as a new baseline or not comparable
        start = max((i for i, r in enumerate(h) if re.search(r"baseline|not comparable", r["notes"], re.I)),
                    default=0)
        f, l = h[start], h[-1]
        a, b = load_kg(f["load"]), load_kg(l["load"])
        if "bodyweight" in f["load"] and b is not None:
            a = 0.0
        if a is not None and b is not None:
            change = f"{b - a:+g} kg" if b != a else "held"
        else:
            reps = lambda r: num(re.match(r"\d+", r["reps"]).group()) if re.match(r"\d+", r["reps"] or "") else None
            ra, rb = reps(f), reps(l)
            change = f"{rb - ra:+g} reps/set" if ra is not None and rb is not None and rb != ra else "held"
        cell = lambda r: f"{r['date'][5:]} {r['sets']}×{r['reps']} {r['load']} (s{r['score'] or '?'})"
        name = ex if len(ex) <= 40 else ex.split(" (")[0]
        rows.append(f"| {name} | {cell(f)} | {cell(l) if l is not f else '–'} | "
                    f"{change if l is not f else 'one session'} | {len(h) - start} |")
    return rows


def hr_sessions():
    """Long runs and quality runs (intervals, hills, sprints) with HR, pace and reps."""
    long, quality = [], []
    for r in read("sessions.csv"):
        t = r["type"]
        if t not in ("run_long", "run_intervals", "run_hills", "run_sprints") or r["status"] == "skipped":
            continue
        mins, km = num(r["duration_min"]), num(r["distance_km"])
        row = {"d": r["date"], "type": t.replace("run_", ""), "min": mins, "km": km,
               "pace": pace(mins, km) if r["distance_estimate"] != "yes" else "",
               "avg": num(r["avg_hr"]), "max": num(r["max_hr"]), "notes": r["notes"]}
        if t == "run_long":
            long.append(row)
        else:
            reps = lambda s: int(m.group(1)) if (m := re.match(r"\s*(\d+)\s*x", s or "")) else None
            row["reps"], row["plan"] = reps(r["done"]), reps(r["planned"])
            z = re.search(r"time 174\+ (\d+:\d+)", r["notes"])
            row["zone"] = z.group(1) if z else ""
            quality.append(row)
    return long, quality


def hr_tables():
    long, quality = hr_sessions()
    hr = lambda v: f"{v:g}" if v else "no HR"
    out = ["| Date | Time | Pace | Avg HR | Max HR |", "|---|---:|---|---:|---:|"]
    out += [f"| {r['d'][5:]} | {r['min']:g} min | {r['pace'] or '–'} | {hr(r['avg'])} | {hr(r['max'])} |" for r in long]
    out += ["", "| Date | Session | Reps done / plan | Max HR | Time at 174+ |", "|---|---|---:|---:|---:|"]
    out += [f"| {r['d'][5:]} | {r['type']} | {r['reps'] or '?'} / {r['plan'] or '?'} | {hr(r['max'])} | "
            f"{r['zone'] or '–'} |" for r in quality]
    return out


def build(today=None):
    today = today or dt.datetime.now(SGT).date()
    all_runs = runs()
    weeks = weekly_km(all_runs)
    targets = {dt.date.fromisoformat(r["week_start"]): r for r in read("targets.csv")}
    fl = flags(today, all_runs, weeks, targets)
    out = ["# Progress report", f"Generated {dt.datetime.now(SGT):%a %d %b %Y, %H:%M} SGT", "",
           "## Flags this week", ""]
    out += [f"- {x}" for x in fl] or ["- None."]
    out += ["", "## Running, last 8 weeks", "",
            "Easy pace and HR use measured easy and long runs only (no estimates).", ""]
    out += running_table(all_runs, weeks)
    out += ["", "## Long runs and quality runs: HR", "",
            "Long-run cap: avg under 138. Interval target: 174–183. Progress = same HR at a faster pace, "
            "more time at 174+.", ""]
    out += hr_tables()
    out += ["", "## Gym: first vs latest load", "",
            "Counted from the last row marked 'new baseline' or 'not comparable'. s = score.", ""]
    out += gym_table()
    return "\n".join(out) + "\n"


def main():
    text = build()
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "progress.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
