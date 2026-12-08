# Quality Systems Engineering — Project 3: PFMEA for Bore-Diameter Inspection

**Status: built locally in `pfmea/`, not yet published to GitHub.**

## The question
What can go wrong when we measure a bore diameter — and which failure should we fix first?

## Answer in one line
**Poor repeatability is the top risk (RPN 270), followed by an ignored SPC signal (RPN 216) and a part not seated in the fixture (RPN 192). Fix the gauge/fixturing first, write a reaction plan, and hold borderline parts — do not rely on operator retraining alone.**

## Stack
- **MySQL 8.0** — PFMEA and Control Plan tables (`sql/01_schema_mysql.sql`).
- **Python** — ratings, RPNs and the Pareto chart, reproducible (`python/build_pfmea.py`).
- **Methods:** AIAG PFMEA, Severity / Occurrence / Detection 1–10, RPN = S × O × D, Control Plan derived from the PFMEA.

## Data — simulated, labelled everywhere
- Same characteristic as Projects 1–2: bore diameter, 50.000 mm, spec 49.950–50.050 mm.
- Process steps: 1. Receive / clean part, 2. Seat / clamp in fixture, 3. Measure bore diameter, 4. Record result, 5. Accept / reject decision.
- Files: `data/pfmea.csv` (14 rows), `data/control_plan.csv` (6 rows).
- **No Tesla, supplier, or customer data are used.** Ratings are assessed judgement for a simulated study — each rating carries a written rationale, and Occurrence is tied to Projects 1–2 evidence where the row says "GROUNDED".

## Results — top 5 RPNs (verified by `python/build_pfmea.py`)

| ID | Failure mode | S | O | D | RPN |
|---|---|---|---|---|---|
| F09 | Poor repeatability — same operator, same part, different reading | 9 | 6 | 5 | **270** |
| F14 | SPC out-of-control signal ignored — shift continues (subgroups 18–20) | 9 | 4 | 6 | **216** |
| F03 | Part not fully seated / cocked in the fixture | 8 | 6 | 4 | **192** |
| F08 | Part not temperature-soaked — thermal expansion | 7 | 4 | 6 | **168** |
| F07 | Probe path / points differ between operators | 8 | 5 | 4 | **160** |

RPN is a ranking aid only. Severity 9–10 rows need action even at a moderate RPN: F12 bad part accepted (S10, RPN 150), F06 gauge probe worn / calibration drift (S9, RPN 81).

Grounding in Projects 1–2: F09's Occurrence 6 rests on repeatability 19.81% of study variation, the largest gage component; F03's Occurrence 6 rests on the same finding, seating being the main repeatability driver; F07's Occurrence 5 rests on part × operator 11.02%; F14's Occurrence 4 rests on the fact the shift actually happened in the simulated SPC data (subgroup 19 Nelson Rule 1, subgroups 18–20 +0.012 mm); F12/F13 rest on Gage R&R 24.91% of tolerance. Part means in Project 1 were 49.965–50.0175 mm — simulated draws around nominal, NOT near both spec limits — so the escape Occurrence is kept at 3, not inflated.

## What this closes
FMEA was the biggest named gap for Quality Technician (Tesla Career Paths: FMEA, SPC, MSA, APQP, PPAP). This project, with the Control Plan, gives SPC + MSA + FMEA + Control Plan — four of the five AIAG Core Tools — in one repo. It does **not** claim APQP/PPAP submission, GD&T, or ISO 9001 — those are still open, and are named as such in the memo.

## How to reproduce
```bash
python3 python/build_pfmea.py
# expected: 14 rows, top RPN 270 (F09), then 216 (F14), 192 (F03)
```
