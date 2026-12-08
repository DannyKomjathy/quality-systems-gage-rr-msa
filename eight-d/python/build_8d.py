"""
8D — Project 4: the SPC shift in subgroups 18-20.
SIMULATED portfolio study. No Tesla / supplier / customer data.

IMPORTANT — read before quoting this 8D:
  The shift was INSERTED in the Project 2 simulation (+0.012 mm on
  subgroups 18-20). This 8D is therefore a structured WALKTHROUGH /
  template demonstration of the 8D method, not a real defect
  investigation in which the cause was unknown. D4 below is honest
  about that: the 5 Whys / Ishikawa show how the cause WOULD be
  traced, and the simulated cause is named as the inserted one.
  D6 verification is a PLAN for a re-run, not a completed re-run —
  no fresh subgroups were collected for this project.

This script recomputes the subgroup means from the Project 2 data
(spc-capability/data/spc_measurements.csv) and verifies the numbers
quoted in the 8D memo, so the memo does not rely on memory.
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROJ = ROOT.parent
SPC = PROJ / "spc-capability" / "data" / "spc_measurements.csv"
OUT, VIS = ROOT / "outputs", ROOT / "visuals"
for d in (OUT, VIS):
    d.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(SPC)
g = df.groupby("subgroup")["measurement_mm"]
means = g.mean()
rbar = g.apply(lambda s: s.max() - s.min()).mean()

UCL, LCL = 50.0108, 49.9846
baseline = df[df["subgroup"] < 18]["measurement_mm"]
shift = df[df["subgroup"].between(18, 20)]["measurement_mm"]
stable = df[~df["subgroup"].between(18, 20)]["measurement_mm"]

ver = {
    "note": "SIMULATED. Shift was inserted in Project 2 (+0.012 mm, subgroups 18-20). This 8D is a walkthrough, not a real investigation.",
    "n_measurements": int(len(df)),
    "subgroup_19_mean_mm": round(float(means[19]), 4),
    "subgroup_19_beyond_ucl": bool(means[19] > UCL),
    "xbar_ucl_mm": UCL, "xbar_lcl_mm": LCL,
    "subgroup_means_18_20_mm": {str(k): round(float(v), 4) for k, v in means.loc[18:20].items()},
    "mean_baseline_subgroups_1_17_mm": round(float(baseline.mean()), 4),
    "mean_shift_subgroups_18_20_mm": round(float(shift.mean()), 4),
    "shift_mm": round(float(shift.mean() - baseline.mean()), 4),
    "mean_stable_excl_18_20_mm": round(float(stable.mean()), 4),
    "rbar_mm": round(float(rbar), 4),
    "nelson_rule1_subgroups": [int(s) for s in means[means > UCL].index],
    "capability_quoted": {"Cp": 1.70, "Cpk": 1.63, "Pp": 1.53, "Ppk": 1.46,
                          "stable_only_Cp": 1.64, "stable_only_Cpk": 1.52},
}
with open(OUT / "8d_verification.json", "w") as f:
    json.dump(ver, f, indent=2)

# Chart: subgroup means, control limits, shift highlighted
plt.figure(figsize=(11, 5))
plt.plot(means.index, means.values, marker="o", linewidth=1.5)
plt.axhline(UCL, color="red", linestyle="--", label="UCL 50.0108")
plt.axhline(LCL, color="red", linestyle="--", label="LCL 49.9846")
plt.axhline(49.9977, color="grey", linestyle=":", label="Centre 49.9977")
plt.axvspan(17.5, 20.5, color="orange", alpha=0.2, label="Shift subgroups 18-20")
plt.annotate("Subgroup 19\nNelson Rule 1", xy=(19, means[19]),
             xytext=(21, 50.016), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
plt.xlabel("Subgroup"); plt.ylabel("Subgroup mean (mm)")
plt.title("8D — SPC shift, subgroups 18-20 (simulated, Project 2 data)")
plt.legend(fontsize=8, loc="lower left"); plt.tight_layout()
plt.savefig(VIS / "subgroup_means_8d.png", dpi=150)
plt.close()

print(json.dumps(ver, indent=2))
