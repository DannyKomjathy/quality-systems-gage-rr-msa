"""
Gage R&R / MSA study — Option 1
Characteristic: bore diameter, nominal 50.000 mm, spec 49.950-50.050 mm
Design: 10 parts x 3 operators x 3 trials = 90 measurements, crossed, balanced.
Data are SIMULATED for a portfolio study — labelled as such everywhere.
No Tesla, supplier, or customer data are used.
Method: AIAG MSA-4 crossed Gage R&R, ANOVA variance components.
"""
import numpy as np, pandas as pd, json, pathlib
rng = np.random.default_rng(42)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, VIS = ROOT/"data", ROOT/"outputs", ROOT/"visuals"
for d in (DATA, OUT, VIS): d.mkdir(parents=True, exist_ok=True)

NOMINAL, LSL, USL = 50.000, 49.950, 50.050
PART_SD, REPEAT_SD = 0.018, 0.005
OPERATORS = ["A", "B", "C"]
OP_BIAS = {"A": 0.002, "B": -0.003, "C": 0.001}
# small part x operator interaction, SD 0.0015 mm
rows = []
part_true = {p: rng.normal(NOMINAL, PART_SD) for p in range(1, 11)}
for p in range(1, 11):
    for op in OPERATORS:
        inter = rng.normal(0, 0.0015)
        for t in (1, 2, 3):
            y = part_true[p] + OP_BIAS[op] + inter + rng.normal(0, REPEAT_SD)
            rows.append(dict(part_id=p, operator=op, trial=t,
                             measurement_mm=round(float(y), 4),
                             true_part_mm=round(float(part_true[p]), 4)))
df = pd.DataFrame(rows).sample(frac=1, random_state=7).reset_index(drop=True)
df["measurement_order"] = range(1, len(df)+1)
df = df[["measurement_order","part_id","operator","trial","measurement_mm","true_part_mm"]]
df.to_csv(DATA/"gage_rr_measurements.csv", index=False)

# --- Crossed ANOVA (balanced) ---
a, b, n = 10, 3, 3
y = df["measurement_mm"].values
grand = y.mean()
# cell means, part means, operator means
cell = df.groupby(["part_id","operator"])["measurement_mm"].mean().unstack()
part_m = df.groupby("part_id")["measurement_mm"].mean()
op_m = df.groupby("operator")["measurement_mm"].mean()
ss_total = ((y-grand)**2).sum()
ss_part = b*n*((part_m-grand)**2).sum()
ss_op = a*n*((op_m-grand)**2).sum()
ss_pxop = n*((cell - part_m.values[:,None] - op_m.values[None,:] + grand)**2).sum().sum()
ss_error = ss_total - ss_part - ss_op - ss_pxop
df_part, df_op, df_pxop, df_err = a-1, b-1, (a-1)*(b-1), a*b*(n-1)
ms_part, ms_op, ms_pxop, ms_err = ss_part/df_part, ss_op/df_op, ss_pxop/df_pxop, ss_error/df_err
var_repeat = ms_err
var_op = max(0.0, (ms_op-ms_pxop)/(a*n))
var_pxop = max(0.0, (ms_pxop-ms_err)/n)
var_repro = var_op + var_pxop
var_part = max(0.0, (ms_part-ms_pxop)/(b*n))
var_gage = var_repeat + var_repro
var_total = var_gage + var_part
sd = {k: float(np.sqrt(v)) for k, v in
      dict(repeatability=var_repeat, reproducibility=var_repro,
           operator=var_op, part_x_operator=var_pxop,
           gage=var_gage, part_to_part=var_part, total=var_total).items()}
tol = USL-LSL
pct_study = {k: 100*v/sd["total"] for k, v in sd.items()}
pct_tol = {k: 100*6*v/tol for k, v in sd.items() if k in ("gage","repeatability","reproducibility","part_to_part")}
ndc = int(1.41*sd["part_to_part"]/sd["gage"]) if sd["gage"] else 0
# AIAG verdicts: <10% acceptable, 10-30% marginal, >30% unacceptable
def verdict(p): return "Acceptable" if p < 10 else ("Marginal" if p <= 30 else "Unacceptable")
summary = dict(
  characteristic="Bore diameter (mm)", nominal=NOMINAL, lsl=LSL, usl=USL, tolerance_mm=tol,
  design="10 parts x 3 operators x 3 trials = 90 measurements, crossed, balanced, simulated",
  grand_mean_mm=round(float(grand),4),
  variance_components={k: round(float(v),6) for k,v in dict(repeatability=var_repeat,reproducibility=var_repro,operator=var_op,part_x_operator=var_pxop,gage=var_gage,part_to_part=var_part,total=var_total).items()},
  sd_mm={k: round(v,5) for k,v in sd.items()},
  pct_study_variation={k: round(v,2) for k,v in pct_study.items()},
  pct_tolerance={k: round(v,2) for k,v in pct_tol.items()},
  number_of_distinct_categories=ndc,
  verdict_pct_study=verdict(pct_study["gage"]),
  verdict_pct_tolerance=verdict(pct_tol["gage"]),
  verdict_ndc="Acceptable (>=5)" if ndc>=5 else "Not acceptable (<5)",
  anova=dict(ms_part=round(float(ms_part),6), ms_operator=round(float(ms_op),6),
             ms_part_x_operator=round(float(ms_pxop),6), ms_repeatability=round(float(ms_err),6)),
  operator_means_mm={k: round(float(v),4) for k,v in op_m.items()},
  part_means_mm={int(k): round(float(v),4) for k,v in part_m.items()},
)
(DATA/"gage_rr_summary.json").write_text(json.dumps(summary, indent=2))
pd.DataFrame([summary["sd_mm"]]).to_csv(OUT/"variance_components.csv", index=False)
print(json.dumps(summary, indent=2))

# --- Visuals ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10})
# 1. Components of variation
labels = ["Gage R&R", "Repeatability", "Reproducibility", "Part-to-Part"]
vals = [pct_study["gage"], pct_study["repeatability"], pct_study["reproducibility"], pct_study["part_to_part"]]
fig, ax = plt.subplots(figsize=(8,4.5))
ax.barh(labels, vals, color=["#c0392b","#e67e22","#f1c40f","#2e7d32"])
ax.axvline(10, color="green", ls="--", label="10% acceptable"); ax.axvline(30, color="red", ls="--", label="30% unacceptable")
for i,v in enumerate(vals): ax.text(v+1, i, f"{v:.1f}%", va="center")
ax.set_xlim(0,105); ax.set_xlabel("% Study Variation"); ax.set_title("Gage R&R — Components of Variation (simulated)")
ax.legend(); fig.tight_layout(); fig.savefig(VIS/"components_of_variation.png", dpi=200); plt.close(fig)
# 2. By-operator means vs spec
fig, ax = plt.subplots(figsize=(8,4.5))
ax.bar(op_m.index, op_m.values, color="#34495e")
ax.axhline(LSL, color="red", ls="--", label="LSL 49.950"); ax.axhline(USL, color="red", ls="--", label="USL 50.050")
ax.axhline(NOMINAL, color="green", ls=":", label="Nominal 50.000")
ax.set_ylim(49.97, 50.03); ax.set_ylabel("Mean bore diameter (mm)"); ax.set_title("Operator means — small bias, not the main driver")
ax.legend(); fig.tight_layout(); fig.savefig(VIS/"operator_means.png", dpi=200); plt.close(fig)
# 3. Part means (part-to-part variation dominates)
fig, ax = plt.subplots(figsize=(8,4.5))
ax.plot(part_m.index, part_m.values, marker="o", color="#2e7d32")
ax.axhline(LSL, color="red", ls="--"); ax.axhline(USL, color="red", ls="--"); ax.axhline(NOMINAL, color="green", ls=":")
ax.set_xlabel("Part ID"); ax.set_ylabel("Mean bore diameter (mm)"); ax.set_title("Part means — part-to-part variation is the largest component")
ax.set_ylim(49.94, 50.06); fig.tight_layout(); fig.savefig(VIS/"part_means.png", dpi=200); plt.close(fig)
print("Wrote", DATA/"gage_rr_measurements.csv", "and visuals in", VIS)
