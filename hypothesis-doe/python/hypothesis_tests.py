"""
Hypothesis tests + regression — Project 5, part 1.
Uses ONLY the existing simulated data from Projects 1-2.
No new data are simulated here. No Tesla / supplier / customer data.

Tests (all two-sided unless stated, alpha = 0.05):
  H1  One-way ANOVA: do operator means differ? (Gage R&R data, 30 per operator)
      Expectation from Project 1: no large effect — operator means
      A 49.9947, B 49.9920, C 49.9946 mm differ by ~0.003 mm.
  H2  Welch two-sample t-test: subgroups 18-20 (n=15) vs the rest (n=110)
      in the SPC data. Expectation: a real difference — the shift was
      INSERTED (+0.012 mm), so a small p-value here confirms the test
      can see a shift of that size; it does NOT discover a cause.
  H3  Regression: SPC measurement vs subgroup (time), all 125 points.
      Expectation: a positive slope, driven by the shift, not by a
      gradual trend — checked by re-running on subgroups 1-17 only.
  H4  Regression: Gage R&R measurement vs true part size.
      Expectation: slope ~1, high R^2 — the gauge tracks real part
      differences even though it is noisy (ndc 5).

Assumptions are CHECKED, not assumed: Shapiro-Wilk normality and
Levene equal-variance, reported alongside each test. scipy only
(statsmodels is not installed in this environment).
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROJ = ROOT.parent
OUT, VIS = ROOT / "outputs", ROOT / "visuals"
for d in (OUT, VIS):
    d.mkdir(parents=True, exist_ok=True)

gage = pd.read_csv(PROJ / "data" / "gage_rr_measurements.csv")
spc = pd.read_csv(PROJ / "spc-capability" / "data" / "spc_measurements.csv")
res = {"note": "SIMULATED data from Projects 1-2 only. Alpha 0.05, two-sided unless stated."}

# --- H1: operator ANOVA ---
groups = [gage[gage["operator"] == o]["measurement_mm"].values for o in "ABC"]
f, p_anova = stats.f_oneway(*groups)
# eta-squared
grand = gage["measurement_mm"].mean()
ss_between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
ss_total = ((gage["measurement_mm"] - grand) ** 2).sum()
lev = stats.levene(*groups)
shap = [stats.shapiro(g) for g in groups]
res["H1_operator_anova"] = {
    "operator_means_mm": {o: round(float(g.mean()), 4) for o, g in zip("ABC", groups)},
    "max_mean_difference_mm": round(float(max(g.mean() for g in groups) - min(g.mean() for g in groups)), 4),
    "F": round(float(f), 3), "p_value": round(float(p_anova), 4),
    "eta_squared": round(float(ss_between / ss_total), 4),
    "levene_p": round(float(lev.pvalue), 4),
    "shapiro_p_by_operator": {o: round(float(s.pvalue), 4) for o, s in zip("ABC", shap)},
    "conclusion": "No statistically significant operator mean difference at alpha 0.05"
                 if p_anova > 0.05 else "Operator means differ significantly",
}
print("H1 ANOVA F=%.3f p=%.4f eta2=%.4f  means=%s" % (f, p_anova, ss_between / ss_total,
      {o: round(float(g.mean()), 4) for o, g in zip("ABC", groups)}))

# --- H2: shift vs rest, Welch t-test ---
shift = spc[spc["subgroup"].between(18, 20)]["measurement_mm"]
rest = spc[~spc["subgroup"].between(18, 20)]["measurement_mm"]
t, p_t = stats.ttest_ind(shift, rest, equal_var=False)
pooled_sd = np.sqrt(((len(shift) - 1) * shift.var(ddof=1) + (len(rest) - 1) * rest.var(ddof=1))
                    / (len(shift) + len(rest) - 2))
cohen_d = (shift.mean() - rest.mean()) / pooled_sd
# also the pre-registered baseline comparison (1-17) for cleanliness
base = spc[spc["subgroup"] < 18]["measurement_mm"]
t2, p_t2 = stats.ttest_ind(shift, base, equal_var=False)
res["H2_shift_ttest"] = {
    "shift_n": int(len(shift)), "rest_n": int(len(rest)),
    "shift_mean_mm": round(float(shift.mean()), 4),
    "rest_mean_mm": round(float(rest.mean()), 4),
    "difference_mm": round(float(shift.mean() - rest.mean()), 4),
    "welch_t": round(float(t), 3), "p_value": float(p_t),
    "cohens_d": round(float(cohen_d), 3),
    "vs_baseline_1_17": {"difference_mm": round(float(shift.mean() - base.mean()), 4),
                         "welch_t": round(float(t2), 3), "p_value": float(p_t2)},
    "levene_p": round(float(stats.levene(shift, rest).pvalue), 4),
    "shapiro_p_shift": round(float(stats.shapiro(shift).pvalue), 4),
    "shapiro_p_rest": round(float(stats.shapiro(rest).pvalue), 4),
    "caveat": "The shift was INSERTED in the Project 2 simulation (+0.012 mm). "
              "A small p-value confirms the test can detect a shift of this size; it does not discover a cause.",
}
print("H2 Welch t=%.3f p=%.3g d=%.3f  diff=%.4f mm" % (t, p_t, cohen_d, shift.mean() - rest.mean()))

# --- H3: regression vs time (subgroup) ---
for label, sub in [("all_125", spc), ("baseline_1_17_only", spc[spc["subgroup"] < 18])]:
    r = stats.linregress(sub["subgroup"], sub["measurement_mm"])
    res[f"H3_regression_vs_time_{label}"] = {
        "n": int(len(sub)), "slope_mm_per_subgroup": round(float(r.slope), 5),
        "intercept_mm": round(float(r.intercept), 4),
        "r_value": round(float(r.rvalue), 3), "r_squared": round(float(r.rvalue ** 2), 3),
        "p_value": float(r.pvalue), "std_err": round(float(r.stderr), 5),
    }
    print(f"H3 {label}: slope={r.slope:.5f} mm/subgroup, R2={r.rvalue**2:.3f}, p={r.pvalue:.3g}")

# --- H4: regression measurement vs true part size ---
r4 = stats.linregress(gage["true_part_mm"], gage["measurement_mm"])
res["H4_regression_vs_true_part"] = {
    "n": int(len(gage)), "slope": round(float(r4.slope), 3),
    "intercept_mm": round(float(r4.intercept), 3),
    "r_value": round(float(r4.rvalue), 3), "r_squared": round(float(r4.rvalue ** 2), 3),
    "p_value": float(r4.pvalue),
    "interpretation": "Slope near 1 and high R^2: the gauge tracks real part differences; the noise is in the scatter, not in a systematic distortion.",
}
print("H4 slope=%.3f R2=%.3f p=%.3g" % (r4.slope, r4.rvalue ** 2, r4.pvalue))

with open(OUT / "hypothesis_summary.json", "w") as f:
    json.dump(res, f, indent=2)

# Charts
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].boxplot(groups, labels=list("ABC"))
ax[0].set_title("H1: measurement by operator (Project 1)")
ax[0].set_ylabel("Bore diameter (mm)")
ax[1].boxplot([rest, shift], labels=["Rest\n(n=110)", "Shift 18-20\n(n=15)"])
ax[1].set_title("H2: SPC shift vs rest (Project 2)")
ax[1].set_ylabel("Bore diameter (mm)")
plt.tight_layout(); plt.savefig(VIS / "hypothesis_boxplots.png", dpi=150); plt.close()

plt.figure(figsize=(8, 4))
plt.scatter(gage["true_part_mm"], gage["measurement_mm"], s=12, alpha=0.6)
xs = np.linspace(gage["true_part_mm"].min(), gage["true_part_mm"].max(), 10)
plt.plot(xs, r4.intercept + r4.slope * xs, color="red",
         label=f"y = {r4.slope:.3f}x + {r4.intercept:.3f}, R² = {r4.rvalue**2:.3f}")
plt.plot(xs, xs, color="grey", linestyle="--", label="Perfect gauge (y = x)")
plt.xlabel("True part size (mm, simulation ground truth)")
plt.ylabel("Measured bore diameter (mm)")
plt.title("H4: measured vs true part size (Project 1)")
plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(VIS / "regression_true_part.png", dpi=150); plt.close()
print("Wrote", OUT / "hypothesis_summary.json")
