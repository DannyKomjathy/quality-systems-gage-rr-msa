# Hypothesis Tests, Regression, then DOE — one-page memo

**Question:** Do the differences in Projects 1–2 hold up statistically, and which fix reduces measurement error most?
**Data: SIMULATED.** Part 1 uses only the Project 1–2 data. Part 2 simulates a new DOE (seed 77) with assumed effect sizes, stated in the README. No Tesla, supplier, or customer data are used.

## Verdict — in plain English

1. **Operators are not the problem.** ANOVA: F = 0.256, p = 0.775, η² = 0.006. Operator means differ by at most 0.0027 mm. Retraining operators would not move the result — Project 1 said the same thing, and the test confirms it.
2. **The SPC shift is real, and large.** Subgroups 18–20 average +0.0112 mm above the rest, t = 4.84, p = 0.00009, Cohen's d = 1.09 (a large effect). Remember the caveat: the shift was inserted in the simulation, so this says "a test this size can see a +0.012 mm shift" — it does not find a cause.
3. **A trend line would have missed the shift.** Regression of measurement on subgroup (time): slope +0.00011 mm/subgroup, p = 0.429, R² = 0.005. A step shift is not a trend — that is exactly why you use a control chart, not a trend line, to catch it.
4. **The gauge does track real parts.** Measured vs true part size: slope 1.008, R² = 0.941. The gauge is noisy, not systematically wrong — which is why ndc = 5 (it can see parts) while Gage R&R is still marginal (the noise eats the tolerance).
5. **In the simulated DOE, all three fixes help, and the gauge helps most.** Effects on absolute measurement error: fresh/calibrated gauge −0.0048 mm (p = 0.00002), locating fixture −0.0043 mm (p = 0.00007), standardised probe path −0.0030 mm (p = 0.0021). Best setting (+, +, +): mean error 0.001 mm; worst (−, −, −): 0.0132 mm.

## The honest limits — do not skip these
- **The DOE effects were assumed, then recovered.** The simulation put in A −0.0020, B −0.0015, C −0.0025 mm per coded unit and the analysis recovered −0.0021, −0.0015, −0.0024 mm per unit (effects are twice the coefficients). That shows the method works, not that a real fixture or a real fresh probe will give exactly those numbers.
- **The A×C interaction was assumed (−0.0010 mm) but NOT detected** (p = 0.121 at n=24). With 24 runs you cannot reliably see an interaction that small — it would need more replicates. Do not claim "no interaction" from this DOE; claim "not detected at this size".
- **The best-setting mean (0.001 mm) sits on the simulation's floor** (errors were truncated at ≥0.001 mm). Read it as "very small in the simulation", not as a real-world promise.
- **One assumption check failed and is reported, not hidden:** Shapiro-Wilk p = 0.001 for the "rest" group in H2 — that group mixes baseline, post-shift and the subgroup-12 outlier, so it is not normal. The Welch t-test is robust to that, Levene p = 0.41 (equal variance holds), and the cleaner baseline-only comparison (p = 0.00012) gives the same answer.

## What to do next, in a real run
1. Fix the gauge and fixturing at the (+, +, +) setting from the DOE.
2. Repeat the 8-run DOE design on real parts to confirm the effects and their sizes.
3. Re-run the Gage R&R (same 10×3×3 design) and target <10% of study and tolerance.
4. Only then re-run SPC and quote Cpk from a stable process.

## Files
- `python/hypothesis_tests.py` — H1–H4 on Projects 1–2 data
- `python/doe.py` — 2³ DOE, seed 77, 24 runs
- `data/doe_runs.csv` — the 24 simulated DOE runs
- `outputs/hypothesis_summary.json`, `outputs/doe_summary.json` — full numbers
- `visuals/` — operator/shift boxplots, measured-vs-true regression, DOE main effects and interactions
- `minitab-jmp/doe_walkthrough.md` — Minitab / JMP clicks for the same DOE
