# SPC + Process Capability — one-page memo

**Question:** Is the bore-diameter process stable, and is it capable?
**Characteristic:** Bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm.
**Design:** 25 subgroups × 5 = 125 measurements, in time order.
**Data: SIMULATED for a portfolio study.** No Tesla, supplier, or customer data are used.
This follows the Gage R&R study — but note the MSA verdict was *marginal*,
so these capability numbers inherit that measurement uncertainty. Fix the gauge
first in real life; here the SPC story is shown on its own terms.

## Verdict — capable on the numbers, NOT stable. Do not quote Cpk as final.

| Metric | Result | Bar |
|---|---|---|
| Cp (within) | **1.70** | ≥1.33 capable |
| Cpk (within) | **1.63** | ≥1.33 capable |
| Pp (overall) | 1.53 | ≥1.33 |
| Ppk (overall) | 1.46 | ≥1.33 |
| X-bar centre / limits | 49.9977 mm, UCL 50.0108, LCL 49.9846 | — |
| R-bar / UCL | 0.0227 mm / 0.0481 mm | — |
| Nelson Rule 1 | **Subgroup 19 beyond 3 sigma** | any Rule 1 break = not stable |

## What happened

Subgroups 18–20 show a **+0.012 mm mean shift** (tool wear / offset drift in
the simulation), and subgroup 19 breaks the upper control limit. Subgroup 12
has a single high outlier (50.042 mm) but its subgroup mean stays in control —
that is a measurement / part event, not a process shift.

Excluding the shift (subgroups 18–20), the stable process is Cp 1.64, Cpk 1.52 —
still capable, and that is the honest target to quote after the fix.

## What to change, in order

1. **Find and remove the shift cause** (subgroups 18–20): check tool offset /
   wear, fixturing, and temperature at that time. Do not widen the spec.
2. **Re-establish control:** collect 25 fresh subgroups after the fix, confirm
   no Nelson Rule 1–4 breaks, then recalculate control limits.
3. **Only then quote Cpk** from the stable run — and re-run the Gage R&R first,
   since a marginal gauge inflates the apparent process variation.
4. **Hold the R chart:** within-subgroup variation is stable here (no R-chart
   breaks), so the problem is a mean shift, not increased spread.

## Files

- `data/spc_measurements.csv` — 125 measurements, `data/spc_summary.json`
- `sql/01_schema_mysql.sql`, `sql/02_analysis_queries_mysql.sql` — MySQL 8.0
- `python/generate_and_analyze.py` — simulation (seed 123) + X-bar/R + Cp/Cpk/Pp/Ppk
- `visuals/` — X-bar chart, R chart, capability histogram
