# Gage R&R in Minitab and JMP — step-by-step

Data file: `data/gage_rr_measurements.csv` (90 rows).
Columns to use in the software: `part_id`, `operator`, `trial`, `measurement_mm`.
Do NOT import `true_part_mm` — that is simulation ground truth, not a measurement.

Spec: LSL 49.950 mm, USL 50.050 mm, tolerance 0.100 mm.
AIAG MSA-4 verdicts: %Study Variation and %Tolerance
<10% acceptable, 10–30% marginal, >30% unacceptable. ndc ≥ 5 acceptable.

## Minitab (30-day trial available at minitab.com)
1. File > Open Worksheet > `gage_rr_measurements.csv`
2. Stat > Quality Tools > Gage Study > Gage R&R Study (Crossed)
3. Part numbers: `part_id` | Operators: `operator` | Measurement data: `measurement_mm`
4. Options: Study variation = 6 (default). Check "Process tolerance" and enter
   Upper spec 50.050, Lower spec 49.950.
5. Graphs: check Components of Variation, R Chart by Operator, Xbar Chart by Operator,
   Measurement by Part, Measurement by Operator, Part x Operator interaction.
6. OK. Read, in order:
   - **Gage R&R %Study Var and %Tolerance** — the verdict
   - **%Contribution** — repeatability vs reproducibility vs part-to-part
   - **Number of Distinct Categories (ndc)**
   - **R chart by Operator** — out-of-control points = inconsistent technique
   - **Xbar chart by Operator** — most points out of control is GOOD here:
     it means part-to-part variation is visible above gage noise
   - **Part x Operator interaction** — non-parallel lines = an operator
     measures some parts differently

## JMP (30-day trial available at jmp.com)
1. File > Open > `gage_rr_measurements.csv`
2. Analyze > Quality and Process > Measurement Systems Analysis
3. Y, Response: `measurement_mm` | Part, Grouping: `part_id` | Operator: `operator`
4. Model Type: Crossed. Check "Use Tolerance" and enter LSL 49.950 / USL 50.050.
5. Run. Read the same three numbers: %Study / %Tolerance, variance
   components (repeatability vs reproducibility), and ndc — under
   "Measurement Systems Analysis" / "EMP" output.
6. Check the Gauge R&R plots: Bias / Repeatability, Operator, and
   Part x Operator interaction plots.

## Expected result (from `python/generate_and_analyze.py`, seed 42)
- Gage R&R: **23.83% of study variation, 24.91% of tolerance — Marginal**
- Repeatability 19.81% / Reproducibility 13.24% — repeatability is the bigger half
- Part-to-part 97.12% of study variation (components overlap in %Study terms;
  see variance components in `data/gage_rr_summary.json`)
- Number of distinct categories: **5** — just at the acceptable threshold
- Operator means: A 49.9947, B 49.9920, C 49.9946 mm — bias is small

Your Minitab/JMP numbers should match these within rounding if you use the
same CSV. If they don't, check first that the spec limits and the crossed
(not nested) model were used — that is the usual mistake.
