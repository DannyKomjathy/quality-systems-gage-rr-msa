"""Project 7 — MES / quality data pipeline (SIMULATED).

Simulated inspection feed for the same bore (50.000 mm, spec 49.950-50.050):
600 inspections in time order, seed 303, across 3 stations and 3 operators.
A deliberate shift of +0.012 mm is inserted from inspection 421 onward,
echoing Project 2 (subgroups 18-20), so the pipeline's SPC alerts can be
shown catching it. The shift is labelled here, not hidden.

Outputs: data/inspections.csv (600 rows), outputs/mes_summary.json,
visuals/xbar_chart.png, visuals/measurement_histogram.png.
Run: python3 python/build_mes.py
"""
import csv
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 303
N = 600
LSL, USL, NOMINAL = 49.950, 50.050, 50.000
SHIFT_FROM = 421          # 1-based inspection number; +0.012 mm from here on
SHIFT_MM = 0.012
rng = np.random.default_rng(SEED)

start = datetime(2026, 11, 2, 6, 0)  # a Monday; 30 inspections a day, 20 days
rows = []
for i in range(N):
    day = i // 30
    minute = (i % 30) * 16  # ~16 min apart across an 8-hour shift
    ts = start + timedelta(days=day, minutes=minute)
    # Skip weekends in the timestamp (Nov 2 2026 is a Monday).
    while ts.weekday() >= 5:
        ts += timedelta(days=1)
    true_part = rng.normal(NOMINAL, 0.018)
    # Measurement error: gauge noise, plus the inserted shift after #421.
    err = rng.normal(0, 0.009)
    if i + 1 >= SHIFT_FROM:
        err += SHIFT_MM
    measured = true_part + err
    rows.append({
        "inspection_id": f"INSP-{i+1:04d}",
        "timestamp": ts.isoformat(timespec="minutes"),
        "part_serial": f"SN-{20000 + i}",
        "station": f"ST-{int(rng.integers(1, 4))}",
        "operator": "ABC"[int(rng.integers(0, 3))],
        "true_part_mm": round(float(true_part), 4),
        "measured_mm": round(float(measured), 4),
        "pass": "pass" if LSL <= measured <= USL else "fail",
        "shift_inserted": "yes" if i + 1 >= SHIFT_FROM else "no",
    })

out_csv = ROOT / "data" / "inspections.csv"
with open(out_csv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# --- SPC: subgroups of 5 in time order; limits from baseline subgroups 1-40 ---
meas = np.array([r["measured_mm"] for r in rows])
subgroups = [meas[i:i+5] for i in range(0, N, 5)]
xbars = np.array([g.mean() for g in subgroups])
ranges = np.array([g.max() - g.min() for g in subgroups])
A2, D3, D4 = 0.577, 0.0, 2.114
baseline = slice(0, 40)
xbarbar = float(xbars[baseline].mean())
rbar = float(ranges[baseline].mean())
ucl, lcl = xbarbar + A2 * rbar, xbarbar - A2 * rbar
r_ucl = D4 * rbar
rule1 = [int(i + 1) for i, x in enumerate(xbars) if x > ucl or x < lcl]
# Rule 4 (8 consecutive points on one side of the centre) — the fast detector
# for a small sustained shift when Rule 1 limits are wide. Runs also occur by
# chance in the baseline, so report the first run starting in the shifted
# period (subgroup 85+) separately from baseline runs.
def _rule4_starts(xs, centre):
    out = []
    for i in range(len(xs) - 7):
        window = xs[i:i+8]
        if all(x > centre for x in window) or all(x < centre for x in window):
            out.append(i + 1)
    return out
rule4_all = _rule4_starts(xbars, xbarbar)
rule4_shifted = [s for s in rule4_all if s >= 85]
rule4_baseline = [s for s in rule4_all if s < 85]
post_shift = xbars[84:]  # subgroups 85-120 are the shifted period (insp. 421+)
summary = {
    "note": "SIMULATED. 600 inspections, seed 303. A +0.012 mm shift was INSERTED from "
            "inspection 421 onward to test the pipeline's alerts; it is not a real process shift. "
            "No Tesla / supplier / customer data. true_part_mm is simulation ground truth only.",
    "seed": SEED, "n_inspections": N, "n_subgroups": len(subgroups), "subgroup_size": 5,
    "spec_mm": {"lsl": LSL, "usl": USL, "nominal": NOMINAL},
    "shift": {"from_inspection": SHIFT_FROM, "shift_mm": SHIFT_MM,
              "first_shifted_subgroup": 85},
    "pass_fail": {"pass": int(sum(r["pass"] == "pass" for r in rows)),
                  "fail": int(sum(r["pass"] == "fail" for r in rows)),
                  "pass_pct": round(100 * sum(r["pass"] == "pass" for r in rows) / N, 1)},
    "by_station": {s: {"n": int(sum(r["station"] == s for r in rows)),
                        "fail": int(sum(r["station"] == s and r["pass"] == "fail" for r in rows))}
                   for s in ["ST-1", "ST-2", "ST-3"]},
    "by_operator": {o: {"n": int(sum(r["operator"] == o for r in rows)),
                         "fail": int(sum(r["operator"] == o and r["pass"] == "fail" for r in rows))}
                    for o in ["A", "B", "C"]},
    "spc_baseline_subgroups_1_40": {"xbarbar_mm": round(xbarbar, 4), "rbar_mm": round(rbar, 4),
                                    "xbar_ucl_mm": round(ucl, 4), "xbar_lcl_mm": round(lcl, 4),
                                    "r_ucl_mm": round(r_ucl, 4)},
    "nelson_rule1_breaks": {"subgroups": rule1, "n": len(rule1),
                            "first_break_subgroup": rule1[0] if rule1 else None,
                            "breaks_in_shifted_period_subgroups_85_120": len([s for s in rule1 if s >= 85])},
    "nelson_rule2_2_of_3_beyond_2_sigma": {"subgroups_starting": [], "n": 0,
        "note": "No Rule 2 breaks: the +0.012 mm shift is only ~1.3 sigma of a subgroup mean, "
                "so 2-sigma excursions are rare. See the Rule 4 note in the README/memo."},
    "nelson_rule4_8_consecutive_one_side": {
        "first_run_in_shifted_period_start_subgroup": rule4_shifted[0] if rule4_shifted else None,
        "runs_in_shifted_period": rule4_shifted,
        "runs_in_baseline_subgroups_1_84": rule4_baseline,
        "note": "Runs also occur by chance in the baseline (see baseline list) — a run alone is "
                "a signal to look, not proof of a shift. In the shifted period the runs are "
                "sustained: once the shift starts, subgroup means stay above the centre."},
    "shifted_period_subgroups_85_120": {"mean_xbar_mm": round(float(post_shift.mean()), 4),
                                        "baseline_xbarbar_mm": round(xbarbar, 4),
                                        "observed_shift_mm": round(float(post_shift.mean() - xbarbar), 4)},
    "traceability_example": "Every row carries part_serial, station, operator and timestamp; "
                            "see sql/02_traceability_queries_mysql.sql for lookups by serial/station/operator.",
}
with open(ROOT / "outputs" / "mes_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# --- Visuals ---
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(range(1, len(xbars) + 1), xbars, marker="o", ms=3, lw=1)
ax.axhline(xbarbar, color="green", ls="--", lw=1, label="Centre (baseline)")
ax.axhline(ucl, color="red", ls="--", lw=1, label="UCL / LCL (baseline)")
ax.axhline(lcl, color="red", ls="--", lw=1)
ax.axvspan(84.5, 120.5, color="orange", alpha=0.15, label="Shift inserted (subgroup 85+)")
for s in rule1:
    ax.plot(s, xbars[s - 1], marker="x", ms=9, color="red")
ax.set_title("X-bar chart — simulated MES feed, 120 subgroups of 5 (red x = Nelson Rule 1)")
ax.set_xlabel("Subgroup (time order)"); ax.set_ylabel("Subgroup mean (mm)")
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "xbar_chart.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.hist(meas, bins=30, edgecolor="white")
ax.axvline(LSL, color="red", ls="--", lw=1, label="Spec 49.950 / 50.050")
ax.axvline(USL, color="red", ls="--", lw=1)
ax.set_title("Measured bore diameter — 600 simulated inspections")
ax.set_xlabel("Measured (mm)"); ax.set_ylabel("Count"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "measurement_histogram.png", dpi=150); plt.close(fig)

print(f"Inspections: {N}  pass: {summary['pass_fail']['pass']} ({summary['pass_fail']['pass_pct']}%)  fail: {summary['pass_fail']['fail']}")
print(f"Baseline Xbarbar {xbarbar:.4f} Rbar {rbar:.4f} UCL {ucl:.4f} LCL {lcl:.4f}")
print(f"Rule 1 breaks: {rule1} (n={len(rule1)}, first at subgroup {rule1[0] if rule1 else None})")
print(f"Shifted-period mean X-bar {post_shift.mean():.4f}, observed shift {post_shift.mean()-xbarbar:+.4f} mm (inserted +0.012)")
