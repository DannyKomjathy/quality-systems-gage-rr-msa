# Minitab / JMP walkthrough — Project 5 DOE (and the hypothesis tests)

Data: SIMULATED. Part 1 uses `../../data/gage_rr_measurements.csv` and
`../../spc-capability/data/spc_measurements.csv`. Part 2 uses
`../data/doe_runs.csv` (24 runs, seed 77). No Tesla / supplier / customer data.

## Hypothesis tests

### H1 — Operator ANOVA (Minitab)
Stat > ANOVA > One-Way. Response: `measurement_mm`. Factor: `operator`.
Expected: F = 0.26, p = 0.775 — no operator difference.
Check: Stat > ANOVA > Test for Equal Variances (Levene p = 0.51).

### H1 — Operator ANOVA (JMP)
Analyze > Fit Y by X. Y: `measurement_mm`, X: `operator`. Click the red
triangle > Means/Anova. Same expected result.

### H2 — Shift t-test (Minitab)
Create a column `period` = "shift" for subgroups 18–20, "rest" otherwise.
Stat > Basic Statistics > 2-Sample t. Uncheck "Assume equal variances"
(Welch). Expected: difference +0.0112 mm, p = 0.00009.

### H2 — Shift t-test (JMP)
Analyze > Fit Y by X. Y: `measurement_mm`, X: `period`.
Red triangle > t Test (check "Unequal variances").

### H3 / H4 — Regression (both)
Minitab: Stat > Regression > Regression > Fit Regression Model.
  H3: Response `measurement_mm`, predictor `subgroup`.
  H4: Response `measurement_mm`, predictor `true_part_mm`.
JMP: Analyze > Fit Y by X, then red triangle > Fit Line.
Expected: H3 slope +0.00011, p = 0.429 (not significant — a step shift
is not a trend). H4 slope 1.008, R² = 0.941.

## DOE — 2³ full factorial (Minitab)
1. Stat > DOE > Factorial > Create Factorial Design. 2-level factorial,
   3 factors, 3 replicates, 8 base runs, 24 total runs.
   Factors: A Fixturing, B Probe path, C Gauge state (see README for levels).
2. Enter the response from `data/doe_runs.csv` (absolute error, mm).
3. Stat > DOE > Factorial > Analyze Factorial Design. Response: `abs_error_mm`.
   Expected: main effects A, B, C all significant (p < 0.01); no interaction
   significant at n = 24 — including A×C (p = 0.121 in the Python analysis).
4. Stat > DOE > Factorial > Factorial Plots > Main Effects Plot, Interaction Plot.
   Compare with `visuals/doe_main_effects.png` and `visuals/doe_interactions.png`.

## DOE — 2³ full factorial (JMP)
1. DOE > Custom Design (or DOE > Screening Design). 3 factors, 2 levels,
   8 runs, 3 replicates.
2. Enter the response from `data/doe_runs.csv`.
3. Analyze > Fit Model. Add A, B, C and all two-way interactions.
   Expected: same pattern — A, B, C significant; interactions not significant.
4. Graph > Profiler to see the recommended setting (+, +, +).

## What to check before believing the DOE
- The effect sizes were ASSUMED in the simulation (README). A real DOE
  on real parts is the verification step — do not quote the simulated
  effects as measured process knowledge.
- The A×C interaction was assumed −0.0010 mm but not detected (p = 0.121).
  In Minitab/JMP that shows up as a non-significant interaction term —
  that is a finding about power at n = 24, not proof of no interaction.
