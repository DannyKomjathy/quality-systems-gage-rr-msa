"""
SPC + Process Capability — Option 2
Follows the Gage R&R study: same bore diameter, 50.000 mm, spec 49.950-50.050.
Design: 25 subgroups x 5 parts = 125 measurements, in time order.
Process (simulated, seed 123): baseline mean 49.995, within-subgroup SD 0.010.
Special causes deliberately included and labelled:
 - subgroups 18-20: mean shift +0.012 mm (tool wear / offset drift)
 - subgroup 12, part 3: single high outlier 50.042 mm
Data are SIMULATED for a portfolio study. No Tesla/supplier/customer data.
Methods: X-bar/R chart (A2=0.577, D3=0, D4=2.114 for n=5), Cp/Cpk (within),
Pp/Ppk (overall), Nelson Rule 1 (point beyond 3 sigma).
"""
import numpy as np, pandas as pd, json, pathlib
rng = np.random.default_rng(123)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, VIS = ROOT/"data", ROOT/"outputs", ROOT/"visuals"
for d in (DATA, OUT, VIS): d.mkdir(parents=True, exist_ok=True)
LSL, USL, NOM = 49.950, 50.050, 50.000
rows=[]
for sg in range(1,26):
    mean = 49.995 + (0.012 if 18 <= sg <= 20 else 0.0)
    for i in range(1,6):
        y = rng.normal(mean, 0.010)
        if sg==12 and i==3: y = 50.042
        rows.append(dict(subgroup=sg, sample=i, measurement_mm=round(float(y),4),
                         shift_flag="shift_18-20" if 18<=sg<=20 else ("outlier_sg12" if sg==12 and i==3 else "baseline")))
df=pd.DataFrame(rows)
df.to_csv(DATA/"spc_measurements.csv", index=False)
# X-bar / R
g=df.groupby("subgroup")["measurement_mm"]
xbar=g.mean(); r=g.max()-g.min()
xbarbar, rbar = xbar.mean(), r.mean()
A2, D3, D4 = 0.577, 0.0, 2.114
ucl_x, lcl_x = xbarbar + A2*rbar, xbarbar - A2*rbar
ucl_r, lcl_r = D4*rbar, D3*rbar
rule1 = [int(s) for s in xbar.index if xbar[s] > ucl_x or xbar[s] < lcl_x]
# Capability: within sigma = Rbar/d2, d2=2.326 for n=5; overall sigma = sample SD
sigma_within = rbar/2.326
sigma_overall = df["measurement_mm"].std(ddof=1)
mean = df["measurement_mm"].mean()
def cap(sd):
    cp=(USL-LSL)/(6*sd); cpu=(USL-mean)/(3*sd); cpl=(mean-LSL)/(3*sd)
    return round(cp,2), round(min(cpu,cpl),2), round(cpu,2), round(cpl,2)
cp, cpk, cpu, cpl = cap(sigma_within)
pp, ppk, ppu, ppl = cap(sigma_overall)
# Capability excluding the shift subgroups 18-20 (what the process could do if stable)
stable=df[~df["subgroup"].between(18,20)]
# recompute within sigma for stable only via its Rbar
rs=stable.groupby("subgroup")["measurement_mm"].agg(lambda s: s.max()-s.min()).mean()
sw=rs/2.326; ms=stable["measurement_mm"].mean()
cp_s=(USL-LSL)/(6*sw); cpk_s=min((USL-ms)/(3*sw),(ms-LSL)/(3*sw))
summary=dict(characteristic="Bore diameter (mm)", nominal=NOM, lsl=LSL, usl=USL,
 design="25 subgroups x 5 = 125 measurements, time order, simulated",
 grand_mean_mm=round(float(mean),4), xbarbar_mm=round(float(xbarbar),4), rbar_mm=round(float(rbar),4),
 xbar_ucl_mm=round(float(ucl_x),4), xbar_lcl_mm=round(float(lcl_x),4),
 r_ucl_mm=round(float(ucl_r),4), r_lcl_mm=round(float(lcl_r),4),
 nelson_rule1_subgroups_beyond_3sigma=rule1,
 sigma_within_mm=round(float(sigma_within),4), sigma_overall_mm=round(float(sigma_overall),4),
 Cp=cp, Cpk=cpk, Cpu=cpu, Cpl=cpl, Pp=pp, Ppk=ppk, Ppu=ppu, Ppl=ppl,
 stable_excluding_shift_18_20=dict(n=int(len(stable)), mean_mm=round(float(ms),4),
   sigma_within_mm=round(float(sw),4), Cp=round(float(cp_s),2), Cpk=round(float(cpk_s),2)),
 verdict="Capable on the numbers (Cpk 1.63, Ppk 1.46 — both > 1.33) BUT NOT STABLE: subgroup 19 breaks Nelson Rule 1 and subgroups 18-20 show a +0.012 mm shift. Do not quote Cpk as final until the shift is fixed; stable-only Cpk 1.52 is the honest target.",
)
(DATA/"spc_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
# Visuals
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":10})
fig, ax = plt.subplots(figsize=(9,4.5))
ax.plot(xbar.index, xbar.values, marker="o", color="#2c3e50", label="Subgroup mean")
ax.axhline(xbarbar, color="green", ls="-", label=f"Centre {xbarbar:.4f}")
ax.axhline(ucl_x, color="red", ls="--", label=f"UCL {ucl_x:.4f}"); ax.axhline(lcl_x, color="red", ls="--", label=f"LCL {lcl_x:.4f}")
for s in rule1: ax.plot(s, xbar[s], marker="o", ms=10, mfc="none", mec="red", mew=2)
ax.set_xlabel("Subgroup (time order)"); ax.set_ylabel("Mean bore diameter (mm)")
ax.set_title("X-bar chart — bore diameter (simulated). Red rings = Nelson Rule 1")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(VIS/"xbar_chart.png", dpi=200); plt.close(fig)
fig, ax = plt.subplots(figsize=(9,4.5))
ax.plot(r.index, r.values, marker="o", color="#2c3e50")
ax.axhline(rbar, color="green", label=f"R-bar {rbar:.4f}"); ax.axhline(ucl_r, color="red", ls="--", label=f"UCL {ucl_r:.4f}")
ax.set_xlabel("Subgroup"); ax.set_ylabel("Range (mm)"); ax.set_title("R chart — within-subgroup variation")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(VIS/"r_chart.png", dpi=200); plt.close(fig)
fig, ax = plt.subplots(figsize=(8,4.5))
ax.hist(df["measurement_mm"], bins=18, color="#34495e", edgecolor="white")
ax.axvline(LSL, color="red", ls="--", label="LSL 49.950"); ax.axvline(USL, color="red", ls="--", label="USL 50.050")
ax.axvline(mean, color="green", ls="-", label=f"Mean {mean:.4f}")
ax.set_xlabel("Bore diameter (mm)"); ax.set_title(f"Distribution — Cp {cp}, Cpk {cpk}, Pp {pp}, Ppk {ppk}")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(VIS/"capability_histogram.png", dpi=200); plt.close(fig)
print("Wrote", DATA/"spc_measurements.csv")
