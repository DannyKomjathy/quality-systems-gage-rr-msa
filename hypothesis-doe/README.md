# Quality Systems Engineering — Project 5: Hypothesis Tests, Regression, then DOE

**Status: built locally in `hypothesis-doe/`, not yet published to GitHub.**

## The question
Do the differences we saw in Projects 1–2 actually hold up statistically — and which fix, tested properly, reduces measurement error most?

## Answer in one line
**Operators do not differ (ANOVA p = 0.775); the SPC shift is real (t-test p = 0.00009, Cohen's d = 1.09); the gauge tracks real part size (slope 1.008, R² = 0.941); and in the simulated DOE all three fixes help — fresh/calibrated gauge first (effect −0.0048 mm), then the locating fixture (−0.0043 mm), then the standardised probe path (−0.0030 mm). Run at all three (+, +, +).**

## Part 1 — Hypothesis tests / regression on the EXISTING data (no new data)
All tests use only the Project 1–2 simulated data, scipy only (statsmodels is not installed in this environment; ANOVA / regression are implemented with scipy + numpy). Alpha 0.05, two-sided.

| Test | Result | What it means |
|---|---|---|
| H1 One-way ANOVA, operator means (n=30 each) | F = 0.256, **p = 0.7749**, η² = 0.006; means A 49.9947, B 49.9920, C 49.9946 mm (max diff 0.0027 mm) | No operator mean difference. Confirms Project 1: do not fix this with operator retraining. Levene p = 0.51, Shapiro p ≈ 0.30–0.33 per operator — assumptions hold. |
| H2 Welch t-test, subgroups 18–20 (n=15) vs rest (n=110) | diff **+0.0112 mm**, t = 4.84, **p = 0.00009**, Cohen's d = **1.09**; vs baseline 1–17 only: diff +0.0109 mm, p = 0.00012 | The shift is real and large. Caveat: the shift was INSERTED (+0.012 mm) — the test confirms it can detect a shift this size, it does not discover a cause. Assumption note: Shapiro p = 0.001 for the "rest" group (it mixes baseline, post-shift and the subgroup-12 outlier) — the Welch test is robust to this, and the baseline-only comparison gives the same answer. |
| H3 Regression, measurement vs subgroup (time) | All 125: slope +0.00011 mm/subgroup, R² = 0.005, **p = 0.429**; baseline 1–17 only: slope +0.00001, p = 0.951 | A step shift is **not** a trend. Regression vs time misses it — that is why a control chart, not a trend line, is the right tool for a shift. |
| H4 Regression, measured vs true part size | slope **1.008**, R² = **0.941**, p ≈ 6×10⁻⁵⁶ | The gauge tracks real part differences; the problem is scatter (noise), not a systematic distortion. |

## Part 2 — Simulated DOE (2³ full factorial, seed 77)
Factors, from the PFMEA / 8D (Project 3 F03/F07/F09, Project 4): A fixturing/seating (−1 manual, +1 locating fixture + seating stop), B probe path (−1 ad-hoc, +1 standardised), C gauge state (−1 worn / calibration due, +1 fresh probe, just calibrated). Response: absolute measurement error |measured − true| (mm), lower is better. 8 runs × 3 replicates = 24 runs, run order randomised.

**Assumed effect sizes (stated as inputs, not measured):** base error 0.0070 mm; A −0.0020, B −0.0015, C −0.0025 per coded unit; A×C −0.0010; all other interactions 0; noise SD 0.0015 mm. The DOE tests whether the analysis recovers the effects put in — it does not prove those effects exist in a real process.

| Effect | Effect on error (mm) | p-value | Significant? |
|---|---|---|---|
| C Gauge state | **−0.00478** | 0.00002 | Yes |
| A Fixturing / seating | **−0.00428** | 0.00007 | Yes |
| B Probe path | **−0.00295** | 0.0021 | Yes |
| A×C interaction | −0.00132 | 0.121 | No — not detected at n=24 (assumed −0.0010; would need more replicates) |
| A×B, B×C, A×B×C | +0.0005 to +0.0011 | 0.20–0.79 | No (assumed 0) |

Model R² = 0.837, residual SD 0.002 mm. Best setting (+, +, +): mean absolute error **0.001 mm** (at the simulation's 0.001 mm floor — read as "very small", not as an exact claim). Worst setting (−, −, −): **0.0132 mm**. **Recommended setting: A=+1, B=+1, C=+1.** Verify in a real run: repeat the 8-run design on real parts, re-run the Gage R&R, and check the PFMEA actions actually move.

## What this closes — and its limits
Closes the hypothesis-testing / DOE competency (Tesla postings: hypothesis testing, DoE, capability). It does **not** prove the DOE effects in a real process, it does not claim GD&T, and it does not replace a real Gage R&R re-run after the fixes.

## How to reproduce
```bash
python3 python/hypothesis_tests.py   # H1-H4, writes outputs/hypothesis_summary.json
python3 python/doe.py                # 2^3 DOE, writes data/doe_runs.csv + outputs/doe_summary.json
# expected: H1 p=0.7749; H2 p=0.00009, d=1.09; H4 slope 1.008, R2=0.941
# DOE main effects C -0.00478, A -0.00428, B -0.00295 mm, all p<0.01
```
