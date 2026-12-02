# Quality Systems Engineering — Project 1: Gage R&R / Measurement System Analysis

**Status: published 2026-12-02 — https://github.com/DannyKomjathy/quality-systems-gage-rr-msa (public).**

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
