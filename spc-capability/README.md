# Quality Systems Engineering — Project 2: SPC + Process Capability

**Status: built locally in `spc-capability/`, not yet published to GitHub.**

## The question
Is the bore-diameter process stable, and is it capable?

## Answer in one line
**Capable on the numbers (Cp 1.70, Cpk 1.63, Ppk 1.46) BUT NOT STABLE — subgroup 19 breaks Nelson Rule 1, subgroups 18–20 shift +0.012 mm. Do not quote Cpk as final until the shift is fixed; stable-only Cpk is 1.52.**

## Stack
- **MySQL 8.0** — time-ordered subgroup tables + X-bar/R queries (`sql/`).
- **Python** — simulation (seed 123) + X-bar/R + Cp/Cpk/Pp/Ppk (`python/`).
- **Minitab or JMP** — Stat > Quality Tools > Capability Analysis, and
  Control Charts > Xbar-R. Both have 30-day trials.
- **Methods:** X-bar/R (n=5, A2=0.577, D4=2.114), Nelson Rule 1,
  Cp/Cpk (within, R-bar/d2) vs Pp/Ppk (overall).

## Data — simulated, labelled everywhere
- Same characteristic as Project 1: bore diameter, 50.000 mm, spec 49.950–50.050 mm.
- Design: 25 subgroups × 5 = 125 measurements, time order.
- File: `data/spc_measurements.csv`. No Tesla/supplier/customer data are used.
- Note: Project 1 found the measurement system *marginal*, so these capability
  numbers inherit that gauge uncertainty — stated in the memo, not hidden.

## Results
See `memo/one-page-memo.md` and `data/spc_summary.json`. Visuals in `visuals/`.
