# PFMEA — Bore-Diameter Inspection — one-page memo

**Question:** What can go wrong when we measure a bore diameter, and which failure do we fix first?
**Characteristic:** Bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm (tolerance 0.100 mm)
**Process steps:** Receive/clean → seat/clamp → measure → record → accept/reject
**Data: SIMULATED for a portfolio study.** No Tesla, supplier, or customer data are used.
Ratings are assessed judgement, each with a written rationale in `data/pfmea.csv`.

## Verdict — fix repeatability first, then the reaction plan

| Rank | Failure mode | RPN |
|---|---|---|
| 1 | F09 Poor repeatability — same operator, same part, different reading | **270** (S9 O6 D5) |
| 2 | F14 SPC signal ignored — shift continues (subgroups 18–20) | **216** (S9 O4 D6) |
| 3 | F03 Part not fully seated / cocked in the fixture | **192** (S8 O6 D4) |
| 4 | F08 Part not temperature-soaked | **168** (S7 O4 D6) |
| 5 | F07 Probe path differs between operators | **160** (S8 O5 D4) |

Also act on severity, not RPN alone: F12 bad part accepted (S10, RPN 150) and F06 gauge probe worn / calibration drift (S9, RPN 81).

## What this means, in plain English

1. **The gauge, not the operator, is the top risk.** F09 and F03 are the same story as Project 1: repeatability 19.81% is the biggest gage component, and seating is the main driver. Retraining operators does not fix a part that will not seat repeatably.
2. **A chart nobody acts on is not a control.** F14 happened in the simulated data — subgroup 19 broke Nelson Rule 1 and the shift ran for three subgroups. The fix is a written reaction plan, not a better chart.
3. **A bad part escaping (F12, S10) is the worst effect, even though its RPN is only 150.** Its Occurrence is kept at 3 because the simulated parts sat mid-tolerance (49.965–50.0175 mm, none near both limits) — in a real run with parts near the limits, that Occurrence would be higher, and this row would move up. That is stated in the PFMEA, not hidden.

## What to change, in order

1. **Gauge / fixturing (F09, F03):** seating stop + seating check, standardised probe path, temperature soak, cleaning in the work instruction. Re-run Gage R&R, target <10%.
2. **Reaction plan (F14):** stop / hold / notify on any Rule 1 break, check tool offset first. Review the X-bar chart every subgroup.
3. **Borderline parts (F12, F13):** no accept/reject on a single reading within the gauge-uncertainty band of a limit; re-measure, hold for review.
4. **Calibration (F06):** master-part check at every shift start; stop and recalibrate on a failed check.

## Control Plan — derived from the PFMEA (`data/control_plan.csv`, 6 rows)
Bore diameter (X-bar/R, 5 per subgroup, Rule 1 reaction plan) · seating check every part · master-part check every shift · cleaning every part · borderline-part rule · fixture inspection on schedule. Each row names its reaction plan — a Control Plan without a reaction plan is just a list.

## What this does not claim
- This is not an APQP/PPAP submission, and it does not claim GD&T or ISO 9001 coverage.
- Ratings are judgement for a simulated study. In a real PFMEA the Occurrence ratings would come from scrap / escape / calibration history, and the team would be the people who actually run the step — here the "team" is a one-person portfolio study, and the memo says so.

## Files
- `data/pfmea.csv` — 14 rows, full S/O/D rationale, RPN, recommended actions
- `data/control_plan.csv` — 6 rows, derived from the PFMEA
- `outputs/pfmea_summary.json` — top RPNs, severity-9/10 rows
- `python/build_pfmea.py` — builds both CSVs, the summary and the Pareto chart
- `sql/01_schema_mysql.sql` — MySQL 8.0 PFMEA + Control Plan tables
- `visuals/pfmea_rpn_pareto.png` — top 8 RPNs
