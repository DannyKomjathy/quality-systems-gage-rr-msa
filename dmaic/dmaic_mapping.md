# DMAIC Mapping — Projects 1–6

**All numbers are reused from the source project's own output. Nothing new was computed for this mapping. SIMULATED.**

## Define — Project 1 (question) + this charter
- Question: can we trust the bore-diameter measurements before we blame the process?
- Charter: `dmaic_charter.md`. Scope is inspection only; machining, suppliers, GD&T, APQP/PPAP and ISO 9001 certification are out of scope.
- Customer / downstream effect (from PFMEA F12, S10): a bad part accepted escapes to the next operation.

## Measure — Project 1, Gage R&R / MSA
- 10 parts × 3 operators × 3 trials = 90 measurements, seed 42.
- Gage R&R **23.83% of study variation, 24.91% of tolerance — Marginal**, ndc = 5.
- Repeatability **19.81%** > reproducibility 13.24%. Operator means differ by only ~0.003 mm.
- Verdict carried forward: fix gauge/fixturing first, not operator training.

## Analyze — Project 2 (SPC), Project 3 (PFMEA), Project 5 (hypothesis tests)
- SPC: Cp 1.70, Cpk 1.63, Pp 1.53, Ppk 1.46 — capable on the numbers **but not stable**: subgroup 19 breaks Nelson Rule 1, subgroups 18–20 shift +0.012 mm. Stable-only Cpk 1.52.
- Hypothesis tests: operators do not differ (ANOVA F = 0.256, p = 0.775); the shift is real (Welch t, p = 0.00009, Cohen's d = 1.09); it is a step, not a trend (regression vs time R² = 0.005, p = 0.429); the gauge tracks real part size (slope 1.008, R² = 0.941).
- PFMEA (14 rows): top risks are poor repeatability (RPN 270, F09), SPC signal ignored (RPN 216, F14), part not seated (RPN 192, F03). The PFMEA is where Analyze turns into "what do we fix first".

## Improve — Project 5 (DOE) + Project 4 (8D)
- Simulated 2³ DOE, seed 77, 24 runs. All three factors help: fresh/calibrated gauge −0.00478 mm, locating fixture −0.00428 mm, standardised probe path −0.00295 mm. Best setting (+, +, +): mean absolute error 0.001 mm vs worst (−, −, −) 0.0132 mm.
- The A×C interaction was assumed but **not detected** (p = 0.121) — a power limit at n = 24, not "no interaction".
- 8D (Project 4) is the Improve discipline for the SPC shift: subgroup 19 mean 50.0131 mm, above UCL 50.0108, observed shift +0.0109 mm. Labelled a walkthrough throughout — the cause was known by construction.
- **What Improve does NOT claim:** the DOE effects were assumed inputs in the simulation; a real run must confirm them. No re-run Gage R&R under the improved setting exists yet.

## Control — Project 3 (Control Plan) + Project 6 (CAPA)
- Control Plan (6 rows, from the PFMEA): X-bar/R chart with Nelson Rule 1 reaction plan, seating check every part, master-part check every shift, borderline-part rule, fixture inspection.
- CAPA system (Project 6): 90 simulated NCRs, seed 202 — 46 closed (51.1%), 44 open, 21 open-and-overdue (47.7% of open), 21 linked to an 8D, median time to close 14 days. Top defects F14 (16), F03 (15), F09 (12) match the PFMEA top three.
- **Control gap, stated plainly:** the 14-day due date equals the median close time, so ~1/3 of closures are late. Control is designed here, not demonstrated — verification is the plan in Projects 4 and 6 (25 fresh subgroups; NCR recurrence watch), not a completed result.

## What is still missing after DMAIC
- A re-run Gage R&R at the (+, +, +) setting showing Gage R&R <10%.
- A stable SPC run with the reaction plan actually followed.
- GD&T / drawing reading, APQP/PPAP, and a real audit — none of Projects 1–6 claim these. Project 8 (audit tracker) models the audit system; it is not a real audit.
