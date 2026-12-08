# Quality Systems Engineering — Project 1: Gage R&R / Measurement System Analysis

**Status: Projects 1–2 published 2026-12-02 — https://github.com/DannyKomjathy/quality-systems-gage-rr-msa (public). Projects 3–5: built locally, not yet published to GitHub.**

## The question
Can we trust the bore-diameter measurements before we blame the process?

## Answer in one line
**Marginal — Gage R&R is 23.83% of study variation and 24.91% of tolerance, ndc = 5.**
Do not use this system for accept/reject yet; fix repeatability (gauge/fixturing) first,
not operator training — operator means differ by only ~0.003 mm.

## Stack — the Tesla Quality Systems stack, verified from Tesla postings
- **MySQL 8.0** — the MES-like source of truth (`sql/01_schema_mysql.sql`,
  `sql/02_analysis_queries_mysql.sql`). Tesla postings name MySQL + MES explicitly.
- **Python** — simulation (seed 42) + crossed-ANOVA variance components
  (`python/generate_and_analyze.py`, reproducible).
- **Minitab or JMP** — the statistics, step-by-step in
  `minitab-jmp/gage_rr_walkthrough.md`. Both have 30-day trials.
  Tesla postings list “Minitab, JMP or other statistical software” as preferred.
- **Methods:** AIAG MSA-4 crossed Gage R&R, %Study Variation, %Tolerance,
  number of distinct categories, repeatability vs reproducibility.

## Data — simulated, labelled everywhere
- Characteristic: bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm.
- Design: 10 parts × 3 operators × 3 trials = 90 measurements.
- File: `data/gage_rr_measurements.csv`. `true_part_mm` is simulation ground
  truth only — never imported into Minitab/JMP.
- **No Tesla, supplier, or customer data are used.**

## Results
See `memo/one-page-memo.md` and `data/gage_rr_summary.json`.
Visuals in `visuals/`: components of variation, operator means, part means.

## How to reproduce
```bash
python3 python/generate_and_analyze.py
# then follow minitab-jmp/gage_rr_walkthrough.md with the CSV
# expected: Gage R&R 23.83% study / 24.91% tolerance, ndc 5
```

## Project 2 — SPC + Process Capability (in `spc-capability/`)
Capable on the numbers (Cp 1.70, Cpk 1.63, Ppk 1.46) BUT NOT STABLE —
subgroup 19 breaks Nelson Rule 1, subgroups 18–20 shift +0.012 mm.
Stable-only Cpk is 1.52. See `spc-capability/memo/one-page-memo.md`.

## Project 3 — PFMEA for Bore-Diameter Inspection (in `pfmea/`)
**Built locally, not yet published.** What can go wrong measuring a bore, and what do we fix first?
Top risk is poor repeatability (RPN 270, S9 O6 D5), then an ignored SPC signal (RPN 216), then a part not seated in the fixture (RPN 192) — 14 rows, all with written S/O/D rationale grounded in Projects 1–2 where stated. Includes a 6-row Control Plan derived from the PFMEA. Closes the FMEA gap for Quality Technician. See `pfmea/memo/one-page-memo.md`.

## Project 4 — 8D on the SPC Shift, Subgroups 18–20 (in `eight-d/`)
**Built locally, not yet published.** Contain first, then find the cause: subgroup 19 mean 50.0131 mm broke Nelson Rule 1; subgroups 18–20 shifted +0.012 mm (inserted in the simulation; observed +0.0109 mm). This is a structured 8D **walkthrough**, not a real investigation — the cause was known by construction, and D6 verification is a plan for 25 fresh subgroups, not a completed re-run. It shows when 8D is and is not necessary. See `eight-d/memo/one-page-memo.md`.

## Project 5 — Hypothesis Tests, Regression, then DOE (in `hypothesis-doe/`)
**Built locally, not yet published.** Operators do not differ (ANOVA F = 0.256, p = 0.775, η² = 0.006); the SPC shift is real (Welch t, p = 0.00009, Cohen's d = 1.09); a trend line misses a step shift (regression vs time p = 0.429); the gauge tracks real part size (slope 1.008, R² = 0.941). Simulated 2³ DOE (seed 77, 24 runs): all three fixes help — fresh/calibrated gauge −0.0048 mm, locating fixture −0.0043 mm, standardised probe path −0.0030 mm; run at (+, +, +). The A×C interaction was assumed but **not detected** (p = 0.121) — stated as a power limit, not as "no interaction". See `hypothesis-doe/memo/one-page-memo.md`.
