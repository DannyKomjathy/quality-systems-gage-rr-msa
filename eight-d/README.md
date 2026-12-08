# Quality Systems Engineering — Project 4: 8D on the SPC Shift (Subgroups 18–20)

**Status: built locally in `eight-d/`, not yet published to GitHub.**

## The question
A control chart broke — subgroup 19 went beyond 3 sigma. What do you do, in order?

## Answer in one line
**Contain first, then find the cause: the shift was a +0.012 mm mean shift (inserted in the simulation) in subgroups 18–20, subgroup 19 at 50.0131 mm broke Nelson Rule 1, and the fix is to remove the shift cause, hold the affected parts, and prove stability on 25 fresh subgroups before quoting Cpk again.**

## Why this 8D is included — and its limit
Read this before quoting it. The shift was **inserted** in the Project 2 simulation, so this is a structured 8D **walkthrough / template demonstration**, not a real defect investigation in which the cause was unknown. The memo (D4) says that plainly, and D6 verification is a plan for a re-run, not a completed re-run — no fresh subgroups were collected here.

It is included because it demonstrates the CAPA / 8D competency Tesla lists, it reuses the SPC data instead of inventing a new problem, and it shows the difference between containment (stop the bad parts going out) and fixing the gauge (Project 1) or the process (the shift cause). 8D is **not** needed for every SPC signal — the memo explains when it is and is not necessary.

## Verified numbers (recomputed from Project 2 data by `python/build_8d.py`)
- Subgroup 19 mean **50.0131 mm**, above UCL 50.0108 — Nelson Rule 1, the only Rule 1 break.
- Subgroup means 18 / 19 / 20: **50.0046 / 50.0131 / 50.0050 mm**.
- Mean of subgroups 18–20: **50.0075 mm** vs baseline (subgroups 1–17) **49.9966 mm** — an observed difference of **+0.0109 mm**. The shift inserted in the simulation design was +0.012 mm; the observed +0.0109 mm is the same shift seen through sampling noise (n=15 in the shift, SD ~0.010 mm).
- R-bar 0.0227 mm — within-subgroup variation did **not** increase, so this is a mean shift, not increased spread.
- Capability quoted from Project 2: Cp 1.70, Cpk 1.63, Pp 1.53, Ppk 1.46 — capable on the numbers, NOT stable. Stable-only (excluding 18–20): Cp 1.64, Cpk 1.52.

## Stack
- **Python** — recomputes the subgroup means from the Project 2 CSV and draws the chart (`python/build_8d.py`).
- **Methods:** 8D (D0–D8), 5 Whys, Ishikawa (fishbone), containment vs corrective vs preventive action, CAPA.

## Data — simulated, labelled everywhere
- Same characteristic as Projects 1–2: bore diameter, 50.000 mm, spec 49.950–50.050 mm.
- Source data: `../spc-capability/data/spc_measurements.csv` (125 measurements, seed 123). No new data were simulated for this project.
- **No Tesla, supplier, or customer data are used.**

## How to reproduce
```bash
python3 python/build_8d.py
# expected: subgroup 19 mean 50.0131 mm, beyond UCL; shift +0.0109 mm observed
# (inserted shift in the design was +0.012 mm)
```
