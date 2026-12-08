"""Project 6 — Nonconformance / CAPA system (SIMULATED).

Generates a simulated NCR dataset tied to the bore-diameter story and the
PFMEA failure modes F01-F14 (Project 3), then analyses it:
Pareto of defect types, aging of open NCRs, recurrence, time-to-close,
% linked to an 8D, % overdue.

SIMULATED portfolio study. No Tesla / supplier / customer data.
Reference ("as of") date is fixed at 2026-12-07 so aging is reproducible.
Seed 202. Run: python3 python/build_capa.py
Expected: 90 NCRs in data/ncr.csv, summary in outputs/capa_summary.json.
"""
import csv
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 12, 7)
SEED = 202
N_NCR = 90
rng = np.random.default_rng(SEED)

# (pfmea_id, defect type, severity, weight) — severity from Project 3 PFMEA.
DEFECTS = [
    ("F09", "Poor repeatability — same part, different reading on re-measure", 9, 0.16),
    ("F03", "Part not fully seated / cocked in fixture", 8, 0.13),
    ("F07", "Probe path differs between operators", 8, 0.10),
    ("F01", "Bore dirty — chips / coolant / oil residue", 7, 0.09),
    ("F14", "SPC out-of-control signal ignored", 9, 0.08),
    ("F06", "Gauge probe worn / calibration drifted", 9, 0.07),
    ("F10", "Manual data-entry error", 7, 0.07),
    ("F08", "Part not temperature-soaked", 7, 0.06),
    ("F04", "Clamping force varies, distorts bore", 7, 0.05),
    ("F13", "Good part rejected — false reject", 6, 0.05),
    ("F05", "Fixture / locating pin worn", 8, 0.04),
    ("F02", "Wrong part measured (part mix-up)", 8, 0.04),
    ("F11", "Result recorded against wrong part / operator", 8, 0.03),
    ("F12", "Bad part accepted — escape to next operation", 10, 0.03),
]
ACTIONS = {
    "F09": "Fix gauge/fixturing; re-run Gage R&R (target <10%)",
    "F03": "Add seating stop + seating check to work instruction",
    "F07": "Standardise probe path in work instruction",
    "F01": "Write cleaning step into work instruction",
    "F14": "Written SPC reaction plan; review X-bar chart every subgroup",
    "F06": "Master-part check at shift start; recalibrate on failed check",
    "F10": "Gauge-to-system entry; range check 49.950-50.050 mm",
    "F08": "Require soak time; log part temperature",
    "F04": "Specify clamping force / torque-limited clamp",
    "F13": "Borderline-part rule; track false-reject rate",
    "F05": "Add fixture to PM / inspection schedule",
    "F02": "Scan / read back part ID before measuring",
    "F11": "Link record to scanned part ID",
    "F12": "Hold borderline parts; second measurement, second operator",
}
OPERATORS = ["A", "B", "C"]
STATIONS = ["ST-1", "ST-2", "ST-3"]

weights = np.array([d[3] for d in DEFECTS], dtype=float)
weights /= weights.sum()
idx = rng.choice(len(DEFECTS), size=N_NCR, p=weights)

rows = []
eight_d_counter = 0
for i in range(N_NCR):
    pfmea_id, defect, severity, _w = DEFECTS[int(idx[i])]
    # Opened dates weighted toward recent months (exponential, mean ~60 days),
    # so the open-NCR age mix at the reference date is realistic, not all old.
    opened = AS_OF - timedelta(days=min(int(rng.exponential(60)), 330))
    # Due: 14 days for ordinary NCRs, 30 days where an 8D is opened.
    needs_8d = (pfmea_id == "F12") or (pfmea_id == "F14" and rng.random() < 0.7) \
        or (severity >= 9 and rng.random() < 0.35)
    due = opened + timedelta(days=30 if needs_8d else 14)
    # Status: older NCRs mostly closed; recent ones open; some past due.
    age = (AS_OF - opened).days
    if age > 60:
        status = "closed" if rng.random() < 0.85 else "open"
    elif age > 25:
        status = "closed" if rng.random() < 0.55 else "open"
    else:
        status = "closed" if rng.random() < 0.25 else "open"
    if status == "closed":
        ttc = int(rng.integers(2, 29))  # days to close
        closed = opened + timedelta(days=ttc)
        if closed > AS_OF:
            closed, ttc = AS_OF, (AS_OF - opened).days
        # Closed after its due date: a late closure, not an "overdue" open item.
        overdue = False
        closed_late = closed > due
    else:
        ttc, closed = None, None
        overdue = AS_OF > due
        closed_late = False
    if needs_8d:
        eight_d_counter += 1
        eight_d_id = f"8D-2026-{eight_d_counter:03d}"
    else:
        eight_d_id = ""
    # Disposition driven by severity: escapes are scrapped/returned, not used-as-is.
    if pfmea_id == "F12":
        disp = rng.choice(["scrap", "return"], p=[0.6, 0.4])
    elif severity >= 9:
        disp = rng.choice(["rework", "scrap", "use-as-is", "return"], p=[0.45, 0.25, 0.2, 0.1])
    else:
        disp = rng.choice(["use-as-is", "rework", "scrap", "return"], p=[0.45, 0.35, 0.12, 0.08])
    rows.append({
        "ncr_id": f"NCR-2026-{i+1:03d}",
        "date_opened": opened.isoformat(),
        "defect_type": defect,
        "pfmea_id": pfmea_id,
        "severity": severity,
        "part_serial": f"SN-{10000 + int(rng.integers(0, 9000))}",
        "operator": OPERATORS[int(rng.integers(0, 3))],
        "station": STATIONS[int(rng.integers(0, 3))],
        "disposition": str(disp),
        "status": status,
        "due_date": due.isoformat(),
        "date_closed": closed.isoformat() if closed else "",
        "days_to_close": ttc if ttc is not None else "",
        "overdue": "yes" if overdue else "no",
        "closed_late": "yes" if closed_late else "no",
        "eight_d_id": eight_d_id,
        "corrective_action": ACTIONS[pfmea_id],
    })

# One NCR is the Project 4 8D case itself: the SPC shift, subgroups 18-20.
# Re-label the first F14 NCR as that case so the link is explicit, not invented.
for r in rows:
    if r["pfmea_id"] == "F14" and r["eight_d_id"]:
        r["eight_d_id"] = "8D-2026-001 (Project 4 walkthrough: SPC shift, subgroups 18-20)"
        r["defect_type"] = "SPC out-of-control signal ignored — subgroups 18-20 shift +0.012 mm"
        break

out_csv = ROOT / "data" / "ncr.csv"
with open(out_csv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# --- Analysis (computed from the CSV just written, not from the generator) ---
with open(out_csv) as f:
    data = list(csv.DictReader(f))

def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0

n = len(data)
closed = [r for r in data if r["status"] == "closed"]
open_rows = [r for r in data if r["status"] == "open"]
closed_late_rows = [r for r in data if r.get("closed_late") == "yes"]
overdue = [r for r in data if r["overdue"] == "yes"]
linked_8d = [r for r in data if r["eight_d_id"]]
ttc = sorted(int(r["days_to_close"]) for r in closed if r["days_to_close"] != "")
pareto = Counter(r["pfmea_id"] for r in data)
pareto_list = [{"pfmea_id": k, "defect_type": next(d[1] for d in DEFECTS if d[0] == k),
                "count": v, "pct": pct(v, n)} for k, v in pareto.most_common()]
# Aging buckets for open NCRs, in days since opened.
buckets = {"0-7 days": 0, "8-14 days": 0, "15-30 days": 0, ">30 days": 0}
for r in open_rows:
    age = (AS_OF - date.fromisoformat(r["date_opened"])).days
    buckets["0-7 days" if age <= 7 else "8-14 days" if age <= 14
            else "15-30 days" if age <= 30 else ">30 days"] += 1
# Recurrence: same PFMEA failure mode appearing 3+ times in any 30-day window.
recurrent = []
for pf in sorted({r["pfmea_id"] for r in data}):
    dates = sorted(date.fromisoformat(r["date_opened"]) for r in data if r["pfmea_id"] == pf)
    for j in range(len(dates)):
        window = [d for d in dates if dates[j] <= d <= dates[j] + timedelta(days=30)]
        if len(window) >= 3:
            recurrent.append({"pfmea_id": pf, "count_in_30_days": len(window),
                              "window_start": dates[j].isoformat()})
            break
disp_counts = Counter(r["disposition"] for r in data)
op_counts = Counter(r["operator"] for r in data)

summary = {
    "note": "SIMULATED. 90 NCRs generated with seed 202. No Tesla / supplier / customer data. "
            "Reference date 2026-12-07. PFMEA IDs and severities are from Project 3.",
    "as_of": AS_OF.isoformat(), "seed": SEED, "n_ncr": n,
    "status": {"closed": len(closed), "open": len(open_rows),
               "closed_pct": pct(len(closed), n), "open_pct": pct(len(open_rows), n)},
    "overdue": {"n": len(overdue), "pct_of_all": pct(len(overdue), n),
                "pct_of_open": pct(len(overdue), len(open_rows)),
                "definition": "open and past its due date as of 2026-12-07"},
    "closed_late": {"n": len(closed_late_rows), "pct_of_closed": pct(len(closed_late_rows), len(closed)),
                    "definition": "closed after its due date (late closure, not an open overdue item)"},
    "linked_to_8d": {"n": len(linked_8d), "pct": pct(len(linked_8d), n)},
    "time_to_close_days": {"n_closed": len(ttc), "median": float(np.median(ttc)) if ttc else None,
                           "mean": round(float(np.mean(ttc)), 1) if ttc else None,
                           "min": min(ttc) if ttc else None, "max": max(ttc) if ttc else None},
    "pareto": pareto_list,
    "top_3_defect_types_share_pct": round(sum(p["pct"] for p in pareto_list[:3]), 1),
    "open_aging_buckets_days": buckets,
    "dispositions": {k: {"count": v, "pct": pct(v, n)} for k, v in disp_counts.most_common()},
    "by_operator": {k: op_counts[k] for k in OPERATORS},
    "recurrent_failure_modes_3plus_in_30_days": recurrent,
    "project_4_link": "One F14 NCR is the Project 4 8D walkthrough case (SPC shift, subgroups 18-20, "
                      "subgroup 19 mean 50.0131 mm, observed shift +0.0109 mm). That 8D is a walkthrough, "
                      "not a real investigation.",
}
with open(ROOT / "outputs" / "capa_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# --- Visuals ---
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(figsize=(9, 4.5))
top = pareto_list[:8]
ax.bar([p["pfmea_id"] for p in top], [p["count"] for p in top])
ax.set_title("NCR Pareto by PFMEA failure mode (simulated, n=90)")
ax.set_xlabel("PFMEA failure mode"); ax.set_ylabel("NCRs")
for i, p in enumerate(top):
    ax.text(i, p["count"] + 0.5, str(p["count"]), ha="center")
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "ncr_pareto.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.5))
labels = list(buckets.keys())
ax.bar(labels, [buckets[k] for k in labels])
ax.set_title(f"Open NCRs by age as of {AS_OF} (simulated, n={len(open_rows)} open)")
ax.set_xlabel("Days since opened"); ax.set_ylabel("Open NCRs")
for i, k in enumerate(labels):
    ax.text(i, buckets[k] + 0.3, str(buckets[k]), ha="center")
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "open_ncr_aging.png", dpi=150); plt.close(fig)

print(f"NCRs: {n}  closed: {len(closed)} ({pct(len(closed), n)}%)  open: {len(open_rows)}")
print(f"Overdue: {len(overdue)} ({pct(len(overdue), n)}%)  linked to 8D: {len(linked_8d)} ({pct(len(linked_8d), n)}%)")
print(f"Median days to close: {np.median(ttc)}  mean: {np.mean(ttc):.1f}")
print("Pareto top 3:", [(p['pfmea_id'], p['count']) for p in pareto_list[:3]],
      "share:", summary["top_3_defect_types_share_pct"], "%")
print("Open aging:", buckets)
print("Recurrent modes:", recurrent)
