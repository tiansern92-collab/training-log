# Matt vs professional footballers: benchmarks

Written 20 Dec 2026 (SGT). Data for the dashboard: `research/elite-benchmarks.csv` (one row per metric; logging threads update `matt_value` and `matt_date` after each test).

## Tracked list (cut to 8 on 20 Dec, Matt's request)

`research/elite-benchmarks.csv` now holds only these. Dropped from tracking: VO2max (duplicates 2.4 km), countermovement jump, half squat, Nordic force (no device). The tables below stay as reference.

| Group | Marker | Pro / target | Source type |
|---|---|---|---|
| Anaerobic | Repeat sprint 6 × 20 m total | 17.8–19.3 s | Published pro data |
| Anaerobic | 20 m sprint (best rep of that set) | 2.75 s | Published pro data |
| Running | 2.4 km | ~8:46 (converted) | Published pro data, converted |
| Running | Yo-Yo IR1 | 2,245 m | Published pro data |
| Strength | Pull-ups | 3 × 10 | Matt's target; no pro norm |
| Strength | Bench press | 100 kg × 5–10 | Matt's target; elite-league mean 1RM is 79.9 kg (Wisløff 1998) |
| Strength | Push-ups | 6 × 25 | Matt's target; no pro norm |
| Strength | Trap bar deadlift 1RM ÷ body weight | 2.24 (half squat proxy) | Advisor pick, Matt agreed 20 Dec (4th strength marker) |

`[Certain]` His three strength markers are all upper body, and none has a published football norm. 100 kg × 5 (≈113 kg 1RM by Epley) is about 40% above the Norwegian elite-league mean bench 1RM ([Wisløff 1998](https://pubmed.ncbi.nlm.nih.gov/9526895/)). The trap bar row is the only leg marker.

## The answer first (original 8-measure review)

- **Only one of eight benchmarks has a number for Matt.** We cannot say how close he is to professional standard on sprint, repeat sprint, jump, strength or hamstring force, because none has been tested. The gap is in measurement, not only fitness.
- **Aerobic: about 1.5 minutes behind the pro median on 2.4 km.** `[Likely Inference]` His 10:21 (11 Apr 2026) converts to an estimated VO2max of ~50 ml/kg/min. The median senior professional measures 58.3, which converts to ~8:46. His IPPT target of 9:30 (~54) closes about half that gap.
- **Age is not the main excuse.** `[Likely Inference]` VO2max falls slowly (roughly 1% a year after 30 in untrained people, less in trained ones), so at 34 most of the gap is training, not age. `[Guessing]` on the exact rate for him.

## Why 2.4 km needs converting

`[Certain]` Professional clubs test Yo-Yo IR1, lab VO2max and repeat-sprint protocols, not 2.4 km (Asimakidis et al. 2025, review of test protocols in elite male soccer: [PDF](https://repository.mdx.ac.uk/download/14f70054f188c01a2524838165bd8af4796eec6cda896040b9f3ad6ea4a30b93/1377479/s40279-025-02188-4.pdf)).

Conversion used, so you can check it:
1. Cooper 1.5-mile equation: VO2max = 3.5 + 483 ÷ time in minutes ([LibreTexts](https://med.libretexts.org/Courses/Irvine_Valley_College/Physiology_Labs_at_Home/08%3A_Circulatory/8.02%3A_Part_B-_Aerobic_Capacity_Estimation/8.2.03%3A_1.5_mile_Run_Test)). 1.5 miles = 2.414 km, so 2.4 km times are scaled up by 0.6% first.
2. Matt: 621 s → 624.6 s → 10.41 min → 483 ÷ 10.41 + 3.5 = **49.9**.
3. Reverse for pros: 58.3 → **8:46**; Norwegian internationals at 65.7 (Wisløff 2004) → **7:43**.

Weak points: field equations carry an error of several ml/kg/min; pacing and heat (Singapore) move a 2.4 km time; the pro figure is a lab test. Treat the gap as roughly 1–2 minutes, not exactly 95 s.

## Benchmark table

| Metric | Matt | Amateur / lower level | Pro | Confidence |
|---|---|---|---|---|
| 2.4 km | 10:21 (Apr 2026) | ~9:59 | ~8:46 (median) · 7:43 (top internationals) | `[Likely Inference]`, converted |
| VO2max | ~50 (estimate) | ~52 | 58.3 median (range 51.5–65.5) | `[Certain]` for pro range; his is an estimate |
| Yo-Yo IR1 | not tested | 1,810 m (moderately trained) | 2,245 m median; 2,420 m top class | `[Certain]` |
| Repeat sprint 6 × 20 m, total | not timed | none found | 17.8–19.3 s (25 s active recovery) | `[Certain]` |
| 20 m sprint | not tested | 2.86 s (Norway div 3–5) | 2.75 s (Norway national team) | `[Certain]` |
| Countermovement jump | not tested | 36.7 cm | 39.4 cm | `[Certain]` |
| Half squat 1RM | not tested | none found | 2.24 × body weight (171.7 kg at 76.5 kg) | `[Certain]` |
| Nordic hamstring force | no device | none | 337 N = injury-risk floor | `[Certain]` |

Sources: Asimakidis 2025 (above); Bangsbo, Iaia & Krustrup 2008, Sports Med 38:37–51, via [Topend Sports](https://www.topendsports.com/testing/results/yo-yo-intermittent.htm); Haugen, Tønnessen & Seiler 2013, IJSPP ([repository](https://uia.brage.unit.no/uia-xmlui/handle/11250/139059)); Wisløff et al. 2004, BJSM 38:285 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/15155427/)); Timmins et al. 2016, BJSM 50:1524 ([BJSM](https://bjsm.bmj.com/content/50/24/1524.short)).

## Limits of the comparison

- **Interval HR is not a benchmark.** Pros train 4 × 4 min at 90–95% max HR, the same as his Thursday session (Helgerud 2001, in `evidence.md`). Hitting 174–183 bpm shows effort, not fitness. Fitness shows as more distance per rep at the same HR, or faster HR recovery. Pace per rep is the number to track.
- **Strength has no data.** His trap bar sets are 5 reps scored 3 out of 10, far from a max, and the trap bar is a different lift from the half squat. Body weight 70 kg (24 Dec): floor estimate 1.25 × body weight vs 2.24 proxy; see research/elite-review-2026-12-24.md.
- **Timing method matters.** Phone or hand timing reads faster than timing gates by roughly 0.1–0.2 s on short sprints `[Likely Inference]`. Compare his own numbers over time, not to the pro row to the hundredth.

## What it takes to fill the gaps (cheapest first)

1. **Body weight**: one number, any scale. Unlocks relative strength.
2. **Repeat-sprint total**: time set 1 of the next repeat-sprint Tuesday (6 × 20 m) on phone video. Closest match to a pro test he already does.
3. **2.4 km**: IPPT on Tue 29 Dec updates rows 1–2 automatically once logged.
4. **Trap bar 3-rep max** (not half squat: no rack issue, same gym): from w/c 4 Jan, in place of the Leg A working sets. Estimate 1RM, divide by body weight. Not a like-for-like with the half squat; note it as a proxy. `[Guessing]` on timing: needs a non-game week.
5. **20 m sprint and jump**: phone slow-motion video (frame count). Optional; trend only.
6. **Yo-Yo IR1 and Nordic force**: need a 20 m lane with audio and a NordBord. Low priority.
