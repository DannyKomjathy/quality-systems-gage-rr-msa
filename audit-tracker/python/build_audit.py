"""Project 8 — Internal audit / ISO 9001 tracker (SIMULATED).

Model audit program for the same bore-diameter inspection process.
Checklist mapped to ISO 9001:2015 clauses (clause numbers/names as in the
standard; this is NOT a certification audit and claims none).
15 simulated findings, seed 404, reference date 2026-12-07.

Outputs: data/checklist.csv (18 items), data/findings.csv (15 findings),
outputs/audit_summary.json, visuals/findings_by_clause.png,
visuals/findings_by_status.png.
Run: python3 python/build_audit.py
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
SEED = 404
rng = np.random.default_rng(SEED)

# (checklist_id, ISO 9001:2015 clause, clause name, checkpoint)
CHECKLIST = [
    ("C01", "4.4", "Quality management system and its processes",
     "Inspection process is defined, with inputs, outputs and sequence"),
    ("C02", "5.1", "Leadership and commitment",
     "Management reviews quality performance and provides resources for the gauge fix"),
    ("C03", "6.1", "Actions to address risks and opportunities",
     "Risks from the PFMEA (F09/F14/F03) have actions with owners"),
    ("C04", "6.2", "Quality objectives and planning to achieve them",
     "A measurable objective exists for Gage R&R (e.g. <10% on re-run)"),
    ("C05", "7.1.5", "Monitoring and measuring resources",
     "Gauge is calibrated; master-part check done at shift start"),
    ("C06", "7.1.5", "Monitoring and measuring resources",
     "Gage R&R study exists and its result (marginal) is acted on, not filed"),
    ("C07", "7.2", "Competence",
     "Inspectors are trained to the standardised probe path"),
    ("C08", "7.5", "Documented information",
     "Work instruction matches current practice (seating check, cleaning, soak)"),
    ("C09", "8.1", "Operational planning and control",
     "Control plan is followed: X-bar/R chart reviewed every subgroup"),
    ("C10", "8.4", "Control of externally provided processes, products and services",
     "Gauge / fixture suppliers are evaluated; calibration supplier is controlled"),
    ("C11", "8.5.1", "Control of production and service provision",
     "Seating, clamping and cleaning are controlled as the work instruction requires"),
    ("C12", "8.5.2", "Identification and traceability",
     "Every measurement links to a part serial, station and operator"),
    ("C13", "8.6", "Release of products and services",
     "No part is released on a single borderline reading"),
    ("C14", "8.7", "Control of nonconforming outputs",
     "Nonconforming parts are held, dispositioned, and recorded as NCRs"),
    ("C15", "9.1", "Monitoring, measurement, analysis and evaluation",
     "SPC data is analysed; out-of-control signals trigger the reaction plan"),
    ("C16", "9.2", "Internal audit",
     "Internal audits are planned, carried out and recorded"),
    ("C17", "10.2", "Nonconformity and corrective action",
     "Corrective actions address the cause and are checked for recurrence"),
    ("C18", "10.3", "Continual improvement",
     "Improvement from the DOE (best setting) is put into practice, not just reported"),
]
with open(ROOT / "data" / "checklist.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["checklist_id", "iso_9001_clause", "clause_name", "checkpoint"])
    w.writerows(CHECKLIST)

# Findings: (checklist_id, severity, evidence — SIMULATED, corrective action, owner role)
FINDINGS_SPEC = [
    ("C06", "major", "Gage R&R 23.83% study / 24.91% tolerance is marginal, yet parts were still "
     "accepted/rejected on single readings with no interim control",
     "Hold borderline parts; re-run Gage R&R at the DOE best setting", "Quality Engineer"),
    ("C14", "major", "2 of 15 sampled NCRs had no recorded disposition; parts could not be traced "
     "to a hold location", "Re-train on NCR recording; weekly NCR completeness check", "Quality Engineer"),
    ("C09", "minor", "X-bar chart reviewed at end of shift, not every subgroup (PFMEA F14)",
     "Written reaction plan; chart review every subgroup", "Supervisor"),
    ("C05", "minor", "Master-part check missed on 3 of 20 sampled shift starts",
     "Master-part log checked daily by supervisor", "Calibration"),
    ("C11", "minor", "Seating check not done on 4 of 20 sampled measurements",
     "Seating stop + check in work instruction; spot checks", "Fixture owner"),
    ("C08", "minor", "Work instruction does not yet include the cleaning step or soak time",
     "Update work instruction; brief all operators", "Quality Engineer"),
    ("C15", "minor", "Subgroup 19 Rule 1 break was plotted but no reaction-plan entry exists",
     "Reaction plan entries required for every Rule 1 break", "Supervisor"),
    ("C12", "minor", "3 measurement records missing operator; traceability incomplete",
     "Gauge-to-system entry with operator auto-filled", "Quality Engineer / IT"),
    ("C17", "minor", "Corrective action for repeat F03 (part not seated) closed without a "
     "recurrence check; F03 recurred within 30 days", "Reopen as 8D; recurrence check before closure",
     "Quality Engineer"),
    ("C07", "minor", "2 of 3 sampled operators could not describe the standardised probe path",
     "Train all operators to the standard probe path; record training", "Supervisor"),
    ("C03", "observation", "PFMEA actions F09/F03 have owners but no due dates in the action list",
     "Add due dates and review dates to PFMEA actions", "Quality Engineer"),
    ("C10", "observation", "Calibration supplier evaluation is documented but 2 years old",
     "Re-evaluate calibration supplier", "Quality Engineer"),
    ("C18", "observation", "DOE best setting (+,+,+) is reported but not yet in the work instruction",
     "Put the DOE best setting into the work instruction after verification", "Quality Engineer"),
    ("C02", "observation", "Management review minutes note the gauge problem but record no decision",
     "Management review to record a decision and owner for the gauge fix", "Quality Manager"),
    ("C16", "observation", "Internal audit schedule exists but last audit was 5 months ago",
     "Keep the audit schedule; audit this process next quarter", "Quality Manager"),
]
assert len(FINDINGS_SPEC) == 15

rows = []
for i, (cid, severity, evidence, action, owner) in enumerate(FINDINGS_SPEC):
    opened = AS_OF - timedelta(days=int(rng.integers(10, 120)))
    due = opened + timedelta(days=30)
    age = (AS_OF - opened).days
    # Status by age: old findings mostly closed (some verified), recent ones open.
    if age > 75:
        status = "verified closed" if rng.random() < 0.7 else "closed pending verification"
    elif age > 40:
        status = rng.choice(["verified closed", "closed pending verification", "open"],
                            p=[0.4, 0.3, 0.3])
    else:
        status = "open" if rng.random() < 0.7 else "closed pending verification"
    status = str(status)
    if status == "open":
        closed, overdue = None, AS_OF > due
    else:
        closed = opened + timedelta(days=int(rng.integers(10, 29)))
        if closed > AS_OF:
            closed = AS_OF
        overdue = False
    clause = next(c[1] for c in CHECKLIST if c[0] == cid)
    rows.append({
        "finding_id": f"AF-2026-{i+1:02d}",
        "checklist_id": cid,
        "iso_9001_clause": clause,
        "severity": severity,
        "evidence_simulated": evidence,
        "corrective_action": action,
        "owner_role": owner,
        "date_opened": opened.isoformat(),
        "due_date": due.isoformat(),
        "date_closed": closed.isoformat() if closed else "",
        "status": status,
        "overdue": "yes" if overdue else "no",
    })

out_csv = ROOT / "data" / "findings.csv"
with open(out_csv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# --- Analysis (computed from the CSV just written) ---
with open(out_csv) as f:
    data = list(csv.DictReader(f))

def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0

n = len(data)
by_status = Counter(r["status"] for r in data)
by_sev = Counter(r["severity"] for r in data)
by_clause = Counter(r["iso_9001_clause"] for r in data)
overdue = [r for r in data if r["overdue"] == "yes"]
open_rows = [r for r in data if r["status"] == "open"]
closed_rows = [r for r in data if r["status"] != "open"]
major_open = [r for r in data if r["severity"] == "major" and r["status"] == "open"]
summary = {
    "note": "SIMULATED model audit. 15 findings, seed 404. Clause numbers/names are ISO 9001:2015. "
            "This is NOT a certification audit and claims no certification. No Tesla / supplier / "
            "customer data. Evidence notes are simulated.",
    "as_of": AS_OF.isoformat(), "seed": SEED,
    "n_checklist_items": len(CHECKLIST), "n_findings": n,
    "by_status": {k: {"count": v, "pct": pct(v, n)} for k, v in by_status.most_common()},
    "by_severity": {k: {"count": v, "pct": pct(v, n)} for k, v in by_sev.most_common()},
    "by_clause": {k: by_clause[k] for k in sorted(by_clause, key=lambda c: -by_clause[c])},
    "overdue": {"n": len(overdue), "pct_of_all": pct(len(overdue), n),
                "pct_of_open": pct(len(overdue), len(open_rows)),
                "definition": "open and past its due date as of 2026-12-07"},
    "open": {"n": len(open_rows), "pct": pct(len(open_rows), n)},
    "closed_or_pending": {"n": len(closed_rows), "pct": pct(len(closed_rows), n),
                          "note": "Closed means the action was done; 'closed pending verification' "
                                  "means effectiveness has NOT yet been verified."},
    "major_findings_open": len(major_open),
    "clauses_with_findings": sorted(by_clause),
    "clauses_with_no_findings": sorted({c[1] for c in CHECKLIST} - set(by_clause)),
    "link_to_projects": "Findings C05/C06 tie to Project 1 (Gage R&R marginal); C09/C15 to Project 2/4 "
                        "(SPC shift, 8D); C17 to Project 6 (CAPA recurrence); C12 to Project 7 (traceability).",
}
with open(ROOT / "outputs" / "audit_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# --- Visuals ---
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(figsize=(9, 4.5))
clauses = list(summary["by_clause"].keys())
ax.bar(clauses, [summary["by_clause"][c] for c in clauses])
ax.set_title("Audit findings by ISO 9001 clause (simulated, n=15)")
ax.set_xlabel("ISO 9001:2015 clause"); ax.set_ylabel("Findings")
for i, c in enumerate(clauses):
    ax.text(i, summary["by_clause"][c] + 0.1, str(summary["by_clause"][c]), ha="center")
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "findings_by_clause.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.5))
labels = list(by_status.keys())
ax.bar(labels, [by_status[k] for k in labels])
ax.set_title(f"Audit findings by status as of {AS_OF} (simulated, n={n})")
ax.set_xlabel("Status"); ax.set_ylabel("Findings")
for i, k in enumerate(labels):
    ax.text(i, by_status[k] + 0.2, str(by_status[k]), ha="center")
fig.tight_layout(); fig.savefig(ROOT / "visuals" / "findings_by_status.png", dpi=150); plt.close(fig)

print(f"Findings: {n}  by status: {dict(by_status)}  by severity: {dict(by_sev)}")
print(f"Overdue: {len(overdue)}  open: {len(open_rows)}  major open: {len(major_open)}")
print(f"Clauses with findings: {sorted(by_clause)}")
print(f"Clauses with no findings: {summary['clauses_with_no_findings']}")
