# Gage R&R / Measurement System Analysis — one-page memo

**Question:** Can we trust the bore-diameter measurements before we blame the process?
**Characteristic:** Bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm (tolerance 0.100 mm)
**Design:** 10 parts × 3 operators × 3 trials = 90 measurements, crossed, balanced.
**Data: SIMULATED for a portfolio study.** No Tesla, supplier, or customer data are used.
Ground truth is kept in a separate column and never fed to Minitab/JMP.

## Verdict — MARGINAL, not acceptable

| Metric | Result | AIAG bar |
|---|---|---|
| Gage R&R, % Study Variation | **23.83%** | <10% acceptable, 10–30% marginal, >30% unacceptable |
| Gage R&R, % Tolerance | **24.91%** | same |
| Number of distinct categories (ndc) | **5** | ≥5 acceptable — just at the threshold |
| Repeatability | 19.81% of study variation | — |
| Reproducibility | 13.24% of study variation | — |
| Part-to-part | 97.12% of study variation | should dominate — it does |

## What this means

1. **Do not use this measurement system to accept/reject parts yet.** At ~24% of tolerance, gage noise eats a quarter of the spec window. A part near a limit could pass or fail on measurement error alone.
2. **Repeatability is the bigger problem, not operator bias.** Repeatability (19.81%) beats reproducibility (13.24%). Operator means are almost identical — A 49.9947, B 49.9920, C 49.9946 mm — so retraining operators alone will not fix it.
3. **The system can still *see* parts.** ndc = 5 means it can just distinguish five categories of parts, and part-to-part variation dominates. It is useful for process monitoring / SPC, not for final acceptance.

## What to change, in order

1. **Gauge / fixturing first:** check CMM probe, fixturing repeatability, temperature soak, and cleaning — the within-cell variation is the driver.
2. **Standardise the measurement routine:** same clamping, same probe path, same number of points per bore, in the written work instruction.
3. **Re-run the study** after the fix, same 10×3×3 design. Target: Gage R&R <10% of study variation and <10% of tolerance, ndc ≥ 5 with margin.
4. **Only then** use the system for capability (Cp/Cpk) decisions — a capability number from an untrusted gauge is not a capability number.

## Files

- `data/gage_rr_measurements.csv` — 90 measurements
- `data/gage_rr_summary.json` — full ANOVA variance components
- `sql/01_schema_mysql.sql`, `sql/02_analysis_queries_mysql.sql` — MySQL 8.0 schema + checks
- `python/generate_and_analyze.py` — simulation (seed 42) + ANOVA, reproducible
- `minitab-jmp/gage_rr_walkthrough.md` — exact Minitab and JMP clicks
- `visuals/` — components of variation, operator means, part means
