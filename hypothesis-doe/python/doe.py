"""
DOE — Project 5, part 2: simulated 2^3 full factorial.
SIMULATED portfolio study. No Tesla / supplier / customer data.

Factors (chosen from the PFMEA / 8D — the three biggest levers in
Projects 1-4, each with a plausible two levels):
  A Fixturing / seating:  -1 manual seating, +1 locating fixture with seating stop
  B Operator technique:   -1 ad-hoc probe path, +1 standardised probe path (work instruction)
  C Gauge state:          -1 probe worn / calibration due, +1 fresh probe, just calibrated
Response: absolute measurement error |measured - true part size| (mm).
  Lower is better. This is the quantity the Gage R&R says is too big
  (repeatability 19.81%, Gage R&R 24.91% of tolerance).

SIMULATED effect sizes (ASSUMED, stated here — they are the input to
the simulation, not measured from a real process):
  base error 0.0070 mm; A -0.0020, B -0.0015, C -0.0025 per coded unit;
  A x C interaction -0.0010 (a good fixture helps more when the gauge
  is good); all other interactions 0; noise SD 0.0015 mm, seed 77.
  The DOE therefore tests whether the analysis recovers the effects
  that were put in — it does not prove those effects exist in a real
  process. A real run would need the same design on real parts.

Design: 2^3 = 8 runs, 3 replicates each = 24 runs, run order randomised
(seed 77). Analysis: coded-variable regression (OLS, numpy lstsq),
main effects = mean(+1) - mean(-1), t-tests from the regression.
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT, VIS, DATA = ROOT / "outputs", ROOT / "visuals", ROOT / "data"
for d in (OUT, VIS, DATA):
    d.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(77)
FACTORS = {"A_fixturing": "manual seating (-1) vs locating fixture + seating stop (+1)",
           "B_probe_path": "ad-hoc probe path (-1) vs standardised probe path (+1)",
           "C_gauge_state": "worn probe / calibration due (-1) vs fresh probe, just calibrated (+1)"}
# assumed effects (see docstring)
BETA = {"intercept": 0.0070, "A": -0.0020, "B": -0.0015, "C": -0.0025,
        "AB": 0.0, "AC": -0.0010, "BC": 0.0, "ABC": 0.0}
NOISE_SD = 0.0015

runs = []
run_no = 0
for A in (-1, 1):
    for B in (-1, 1):
        for C in (-1, 1):
            for rep in (1, 2, 3):
                run_no += 1
                mu = (BETA["intercept"] + BETA["A"] * A + BETA["B"] * B + BETA["C"] * C
                      + BETA["AB"] * A * B + BETA["AC"] * A * C + BETA["BC"] * B * C
                      + BETA["ABC"] * A * B * C)
                y = max(0.001, float(rng.normal(mu, NOISE_SD)))
                runs.append(dict(run=run_no, A=A, B=B, C=C, replicate=rep,
                                 abs_error_mm=round(y, 4)))
df = pd.DataFrame(runs)
# randomise run order for the record (the design itself is balanced)
df = df.sample(frac=1, random_state=77).reset_index(drop=True)
df["run_order"] = np.arange(1, len(df) + 1)
df = df.sort_values("run_order")
df.to_csv(DATA / "doe_runs.csv", index=False)

# Coded regression: y ~ 1 + A + B + C + AB + AC + BC + ABC
X = np.column_stack([np.ones(len(df)), df["A"], df["B"], df["C"],
                     df["A"] * df["B"], df["A"] * df["C"], df["B"] * df["C"],
                     df["A"] * df["B"] * df["C"]])
names = ["intercept", "A", "B", "C", "AB", "AC", "BC", "ABC"]
y = df["abs_error_mm"].values
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
yhat = X @ coef
resid = y - yhat
n, p = len(y), len(coef)
s2 = (resid ** 2).sum() / (n - p)
cov = s2 * np.linalg.inv(X.T @ X)
se = np.sqrt(np.diag(cov))
tvals = coef / se
pvals = 2 * (1 - stats.t.cdf(np.abs(tvals), df=n - p))

effects = {}
for i, nm in enumerate(names):
    # main/interaction effect = 2 x regression coefficient for coded +-1 factors
    effects[nm] = {"coefficient_mm": round(float(coef[i]), 5),
                   "effect_mm": round(float(2 * coef[i]), 5) if nm != "intercept" else None,
                   "se_mm": round(float(se[i]), 5),
                   "t": round(float(tvals[i]), 2),
                   "p_value": float(pvals[i]),
                   "significant_at_0.05": bool(pvals[i] < 0.05)}

# Cell means: best / worst settings
cell = df.groupby(["A", "B", "C"])["abs_error_mm"].mean()
best = cell.idxmin(); worst = cell.idxmax()
summary = {
    "note": "SIMULATED DOE. Effect sizes in the docstring are ASSUMED inputs, not measured from a real process. The analysis recovers the effects put in; a real run must confirm them.",
    "design": "2^3 full factorial, 3 replicates, 24 runs, seed 77, run order randomised",
    "factors": FACTORS,
    "assumed_effects_mm": BETA, "noise_sd_mm": NOISE_SD,
    "response": "absolute measurement error |measured - true| (mm), lower is better",
    "grand_mean_abs_error_mm": round(float(y.mean()), 4),
    "effects": effects,
    "residual_sd_mm": round(float(np.sqrt(s2)), 4),
    "r_squared": round(float(1 - (resid ** 2).sum() / ((y - y.mean()) ** 2).sum()), 3),
    "best_setting": {"A": int(best[0]), "B": int(best[1]), "C": int(best[2]),
                     "mean_abs_error_mm": round(float(cell.min()), 4)},
    "worst_setting": {"A": int(worst[0]), "B": int(worst[1]), "C": int(worst[2]),
                      "mean_abs_error_mm": round(float(cell.max()), 4)},
    "recommendation": "Run at A=+1 (locating fixture + seating stop), B=+1 (standardised probe path), C=+1 (fresh probe, just calibrated). "
                      "Verify in a real run: repeat the 8-run design on real parts, re-run the Gage R&R, and check the top PFMEA actions (F09, F03) actually move.",
}
with open(OUT / "doe_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

for nm in names:
    e = effects[nm]
    print(f"{nm:9s} coef={e['coefficient_mm']:+.5f}  effect={e['effect_mm']}  t={e['t']:+.2f}  p={e['p_value']:.4g}  sig={e['significant_at_0.05']}")
print("Best:", summary["best_setting"], " Worst:", summary["worst_setting"])
print("R2:", summary["r_squared"], " residual SD:", summary["residual_sd_mm"])

# Charts
main = {k: effects[k]["effect_mm"] for k in ("A", "B", "C")}
plt.figure(figsize=(8, 4))
plt.bar(list(main.keys()), list(main.values()))
plt.axhline(0, color="black", linewidth=0.8)
plt.ylabel("Main effect on absolute error (mm)\n(negative = less error = better)")
plt.title("DOE — main effects (simulated, seed 77)")
for i, v in enumerate(main.values()):
    plt.text(i, v + (0.0002 if v < 0 else -0.0004), f"{v:+.4f}", ha="center", fontsize=9)
plt.tight_layout(); plt.savefig(VIS / "doe_main_effects.png", dpi=150); plt.close()

# Interaction A x C (the one assumed non-zero) vs A x B (assumed zero)
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for j, (f1, f2, title) in enumerate([("A", "C", "A x C (assumed -0.0010)"),
                                     ("A", "B", "A x B (assumed 0)")]):
    for v in (-1, 1):
        sub = df[df[f2] == v].groupby(f1)["abs_error_mm"].mean()
        ax[j].plot([-1, 1], [sub[-1], sub[1]], marker="o", label=f"{f2}={v:+d}")
    ax[j].set_title(title); ax[j].set_xlabel(f"{f1} (-1 / +1)"); ax[j].legend(fontsize=8)
ax[0].set_ylabel("Mean absolute error (mm)")
plt.tight_layout(); plt.savefig(VIS / "doe_interactions.png", dpi=150); plt.close()
print("Wrote", OUT / "doe_summary.json", "and", DATA / "doe_runs.csv")
