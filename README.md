# Training record: Matt Oon

The permanent record of training from 24 Nov 2026 onward, plus weekly running history from Aug 2026. Claude Code reads `CLAUDE.md` at the start of every session, so no handover prompts are needed.

## What's here

| Path | What it holds |
|---|---|
| `CLAUDE.md` | Advisor rules, profile, physiology, training rules, failure modes, logging workflow |
| `data/sessions.csv` | One row per session (runs, gym, pull-ups, games) |
| `data/lifts.csv` | One row per exercise per session: sets, reps, load, score |
| `data/games.csv` | Minutes, positions, RPE, HR, fade point |
| `data/weekly_km_history.csv` | Weekly running km, Aug–Nov 2026 |
| `data/targets.csv` | Weekly km targets |
| `plan/current.md` | Next sessions with kg, decisions logged as yours, open items |
| `research/evidence.md` | The research behind each exercise |
| `scripts/summary.py` | Weekly km, shoe km, load history. Writes `reports/summary.md` and, via `scripts/progress.py`, `reports/progress.md` (limit flags, running and gym progress) |
| `scripts/progress_html.py` | Builds `reports/progress.html` (charts of the progress report), run by `summary.py` |
| `logs/` | Weekly HTML pages, built by Claude from the data |

## Set up (about 15 minutes)

1. **Create a private repository** on GitHub, e.g. `training-log`, under your account (tiansern92-collab).
2. **Upload the files:** in the new repo, click *Add file → Upload files*, then drag in everything from this folder (keep the folder structure). Commit.
3. **Open Claude Code:** go to claude.ai/code in a browser, or the **Code** tab in the Claude app. If asked, connect GitHub and allow the Claude GitHub App to access `training-log`.
4. **Start a session on `training-log`** and send:
   > Read CLAUDE.md and plan/current.md, run scripts/summary.py, then ask what I've done since Thu 10 Dec.

## Each time you train

Send your report (scores, screenshots) in a session on this repo. Claude adds the rows, runs the summary, updates the plan and the weekly page, and commits. Your progression is then in `data/` and in the git history.
