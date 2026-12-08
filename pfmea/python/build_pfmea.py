"""
PFMEA — Project 3: bore-diameter inspection step.
SIMULATED portfolio study. No Tesla / supplier / customer data.

Ratings are ASSESSED JUDGEMENT for a simulated study (1-10, AIAG-style):
  Severity   10 = bad part escapes to the customer / downstream, 1 = no effect.
  Occurrence tied where possible to Projects 1-2 evidence (see rationale
  in each row); where no direct evidence exists the rating is labelled
  judgement and the basis is stated.
  Detection    1 = almost certain to catch it before accept/reject,
               10 = almost certain NOT to catch it.
RPN = S x O x D. RPN is a ranking aid only — severity 9-10 rows are
flagged for action even at a moderate RPN (AIAG guidance).

Evidence used (verified, Projects 1-2):
  Gage R&R 23.83% study / 24.91% tolerance, Marginal, ndc 5.
  Repeatability 19.81% > reproducibility 13.24%
  (operator 7.34%, part x operator 11.02%).
  Operator means A 49.9947, B 49.9920, C 49.9946 mm.
  Part means 49.965 to 50.0175 mm — simulated draws around nominal,
  NOT near both spec limits.
  SPC: Cp 1.70, Cpk 1.63, not stable; subgroups 18-20 shift +0.012 mm,
  subgroup 19 Nelson Rule 1. Stable-only Cpk 1.52.
"""
import csv, json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, VIS = ROOT / "data", ROOT / "outputs", ROOT / "visuals"
for d in (DATA, OUT, VIS):
    d.mkdir(parents=True, exist_ok=True)

# (id, step, function, failure mode, effect, cause,
#  prevention control, detection control, S, O, D,
#  S rationale, O rationale, D rationale,
#  recommended action, responsibility, action taken / status)
ROWS = [
 ("F01", "1. Receive / clean part", "Present a clean, correct part for measurement",
  "Bore dirty — chips, coolant or oil residue in the bore",
  "Measurement biased; good part rejected or bad part accepted",
  "No standard cleaning step; residue left from upstream",
  "None written — cleaning is operator habit", "Visual check only, before measuring",
  7, 4, 5,
  "S7: wrong accept/reject decision, contained at inspection",
  "O4: judgement — no cleaning standard, residue is common in a shop; no count in Projects 1-2",
  "D5: visual check catches gross dirt, not a thin film",
  "Write cleaning into the work instruction; lint-free wipe + air blow, check bore visually under light",
  "Quality Engineer / Inspector", "Proposed — not yet in the work instruction"),
 ("F02", "1. Receive / clean part", "Present a clean, correct part for measurement",
  "Wrong part measured (part mix-up)",
  "Result recorded against the wrong part; bad part can escape",
  "Parts not labelled / staged together; no part-ID check at the bench",
  "Part traveller / label at the bench", "Operator reads the label",
  8, 2, 6,
  "S8: a bad part can escape if the wrong (good) part is measured instead",
  "O2: judgement — labelling exists, mix-ups are rare; no mix-up in the simulated data",
  "D6: a label read is easy to skip under time pressure; no scan / barcode check",
  "Scan or read back the part ID before measuring; stage one part at a time",
  "Quality Engineer", "Proposed"),
 ("F03", "2. Seat / clamp in fixture", "Hold the part repeatably, same position every time",
  "Part not fully seated / cocked in the fixture",
  "Repeat measurements vary on the same part; false reject or false accept",
  "Seating force and check are operator-dependent; no seating stop / feel check",
  "Fixture has a locating face, no seating verification", "Repeat trial — but a cocked part can repeat the same way",
  8, 6, 4,
  "S8: directly drives wrong accept/reject decisions",
  "O6: GROUNDED — repeatability is 19.81%, the largest gage component in Project 1, and seating is the main repeatability driver the study points to",
  "D4: a second trial often shows the same seating error, so re-measure does not reliably catch it",
  "Add a seating stop + a seating check (light / feel / indicator) to the work instruction; re-run Gage R&R after the fix and target <10%",
  "Quality Engineer / Fixture owner", "Proposed — linked to Project 1 action 1"),
 ("F04", "2. Seat / clamp in fixture", "Hold the part repeatably, same position every time",
  "Clamping force varies and distorts the bore",
  "Bore reads small / oval while clamped; part reads fine after release",
  "Hand clamping, no torque / force limit",
  "Fixture design (assumed adequate)", "None — distortion is not visible on the gauge reading",
  7, 4, 5,
  "S7: wrong decision on a good part, plus rework",
  "O4: judgement — hand clamping varies; no force data in Projects 1-2",
  "D5: the gauge cannot tell a clamped-distorted bore from a real one",
  "Specify a clamping force / use a torque-limited clamp; check bore roundness clamped vs unclamped once",
  "Quality Engineer", "Proposed"),
 ("F05", "2. Seat / clamp in fixture", "Hold the part repeatably, same position every time",
  "Fixture / locating pin worn — part sits differently over time",
  "Slow drift in readings; looks like a process shift",
  "Wear, no fixture inspection interval",
  "None", "SPC chart — but a slow drift is hard to see until it is large",
  8, 3, 6,
  "S8: drift can mimic a process shift and drive wrong corrections",
  "O3: judgement — wear is slow; the SPC shift in Project 2 was +0.012 mm over 3 subgroups, not gradual wear",
  "D6: X-bar chart catches a step, not a slow drift, until it is large",
  "Add fixture to the preventive-maintenance / inspection schedule; log fixture ID on the SPC chart",
  "Maintenance / Quality Engineer", "Proposed"),
 ("F06", "3. Measure bore diameter", "Measure the bore accurately with the gauge",
  "Gauge probe worn / calibration drifted — systematic bias",
  "All readings shift by the bias; good parts rejected or bad parts accepted in bulk",
  "Probe wear; calibration interval too long or missed",
  "Calibration schedule (assumed in place)", "Calibration check / master part at shift start",
  9, 3, 3,
  "S9: a bias hits every part, not one part",
  "O3: judgement — no calibration failure in the simulated data; drift is a known gauge failure mode",
  "D3: a master-part check at shift start would catch a bias before production measurement",
  "Measure a master part at every shift start and log it; stop and recalibrate on a failed check",
  "Quality Engineer / Calibration", "Proposed"),
 ("F07", "3. Measure bore diameter", "Measure the bore accurately with the gauge",
  "Probe path / number of points differs between operators",
  "Operator-to-operator variation; same part, different result by who measures it",
  "No written probe path; each operator uses their own routine",
  "None written", "Gage R&R study — only when a study is run",
  8, 5, 4,
  "S8: wrong accept/reject decisions, by operator",
  "O5: GROUNDED — part x operator is 11.02% of study variation in Project 1; operator means differ by only ~0.003 mm, so the effect is in routine, not bias",
  "D4: day-to-day measurement gives no warning; only a Gage R&R exposes it",
  "Standardise the probe path and number of points in the work instruction; train all operators to it; re-run Gage R&R",
  "Quality Engineer", "Proposed — linked to Project 1 action 2"),
 ("F08", "3. Measure bore diameter", "Measure the bore accurately with the gauge",
  "Part not temperature-soaked — thermal expansion",
  "Bore reads large while warm, shrinks as it cools; apparent shift over a shift",
  "Part measured straight from machining / handling, no soak time",
  "None", "None — temperature is not recorded with the result",
  7, 4, 6,
  "S7: apparent process shift, wrong corrections",
  "O4: judgement — no temperature data in Projects 1-2; warm parts are plausible after machining",
  "D6: no temperature is logged, so the cause is invisible in the data",
  "Require a soak time and log part temperature with the measurement; check the SPC shift in Project 2 against soak practice",
  "Quality Engineer", "Proposed"),
 ("F09", "3. Measure bore diameter", "Measure the bore accurately with the gauge",
  "Poor repeatability — same operator, same part, different reading on re-measure",
  "Measurement noise eats the tolerance; parts near a limit pass or fail on noise alone",
  "Gauge / fixturing variation within a trial (see F03, F07); probe repeatability",
  "None effective — this is the Project 1 finding", "Re-measure — but the spread itself is the problem",
  9, 6, 5,
  "S9: at 24.91% of tolerance, noise alone can flip an accept/reject call near a limit",
  "O6: GROUNDED — repeatability 19.81% of study variation, the single largest gage component in Project 1",
  "D5: re-measuring shows the spread but does not remove it; no control catches a noisy reading in time",
  "Fix gauge / fixturing first (probe, fixture repeatability, soak, cleaning); re-run Gage R&R, target <10% of study and <10% of tolerance, ndc >= 5 with margin",
  "Quality Engineer", "Proposed — Project 1 action 1; highest-priority action in this PFMEA"),
 ("F10", "4. Record result", "Record the correct result against the correct part",
  "Manual data-entry error — transposed / wrong digit",
  "A good part is recorded as bad (or vice versa); SPC chart gets a false point",
  "Hand entry, no double-check, no range check in the entry form",
  "None", "Range check only if the entry system has one — assumed none",
  7, 3, 4,
  "S7: a wrong record can scrap a good part or pass a bad one, and corrupts SPC",
  "O3: judgement — hand entry errors are known but infrequent; no entry errors in the simulated data",
  "D4: a transposed digit inside spec looks plausible and is hard to spot",
  "Enter results directly from the gauge where possible; add a range / limit check (49.950-50.050) to the entry form; second-person check on out-of-spec entries",
  "Quality Engineer / IT", "Proposed"),
 ("F11", "4. Record result", "Record the correct result against the correct part",
  "Result recorded against the wrong part / operator",
  "Traceability lost; a bad part cannot be found, a good part is held",
  "No part-ID link between measurement and record",
  "Operator writes part ID by hand", "Audit of records — after the fact",
  8, 2, 5,
  "S8: loss of traceability on a nonconforming part",
  "O2: judgement — rare; no case in the simulated data",
  "D5: the error is only found by an audit, after the part has moved on",
  "Link the measurement record to the scanned part ID (see F02); hold the part until the record is complete",
  "Quality Engineer", "Proposed"),
 ("F12", "5. Accept / reject decision", "Accept good parts, reject bad parts, hold the borderline ones",
  "Bad part accepted — escapes to the next operation / customer",
  "Downstream failure, rework, customer complaint",
  "Marginal gauge + a part near a limit + a single reading (see F09)",
  "Accept/reject against spec limits", "Second measurement on borderline parts — not a written rule",
  10, 3, 5,
  "S10: escape to the customer / downstream is the worst effect in this PFMEA",
  "O3: GROUNDED in part — Gage R&R is 24.91% of tolerance, so a part near a limit can flip on noise; occurrence is kept at 3 because most parts sit mid-tolerance (part means 49.965-50.0175 mm, none near both limits in the simulated set)",
  "D5: a single reading gives no warning that it is a noise-driven pass",
  "Do not accept/reject on a single reading when the result is within the gauge-uncertainty band of a limit; re-measure with a second operator / seating, and hold borderline parts for review",
  "Quality Engineer / Inspector", "Proposed — rule to write into the work instruction"),
 ("F13", "5. Accept / reject decision", "Accept good parts, reject bad parts, hold the borderline ones",
  "Good part rejected — scrap / rework for no reason",
  "Scrap cost, rework time, apparent yield loss",
  "Same noise as F12, on the other side of a limit",
  "Accept/reject against spec limits", "Re-measure on request — not a written rule",
  6, 4, 4,
  "S6: cost and yield, no customer escape",
  "O4: GROUNDED in part — same 24.91% of tolerance as F12; more likely than an escape because a false reject is caught by rework, a false accept is not",
  "D4: a re-measure usually shows the part is good, so this is caught more often than F12",
  "Same borderline-part rule as F12; track false-reject rate as a gauge-health metric",
  "Quality Engineer", "Proposed"),
 ("F14", "5. Accept / reject decision", "Accept good parts, reject bad parts, hold the borderline ones",
  "SPC out-of-control signal ignored — process shift continues (subgroups 18-20)",
  "Shift runs on; more bad parts made before anyone acts",
  "No written reaction plan; operator is unsure what a Rule 1 break means",
  "SPC chart is plotted", "Chart review at end of shift — not in real time",
  9, 4, 6,
  "S9: an unacted-on shift makes bad parts for a whole run",
  "O4: GROUNDED — it happened in the simulated data: subgroup 19 broke Nelson Rule 1 and subgroups 18-20 shifted +0.012 mm",
  "D6: a chart plotted but not reviewed in real time does not stop the process",
  "Write a reaction plan into the Control Plan (stop / hold / notify on any Rule 1 break, check tool offset first); review the X-bar chart every subgroup, not at end of shift",
  "Quality Engineer / Supervisor", "Proposed — see Control Plan and Project 4 (8D)"),
]

FIELDNAMES = ["id", "process_step", "function", "potential_failure_mode", "potential_effect",
              "potential_cause", "current_prevention_control", "current_detection_control",
              "severity", "occurrence", "detection", "rpn",
              "severity_rationale", "occurrence_rationale", "detection_rationale",
              "recommended_action", "responsibility", "action_taken_status"]

rows = []
for r in ROWS:
    (fid, step, fn, fm, eff, cause, prev, det, s, o, d,
     rs, ro, rd, action, resp, taken) = r
    rows.append(dict(zip(FIELDNAMES,
        [fid, step, fn, fm, eff, cause, prev, det, s, o, d, s * o * d,
         rs, ro, rd, action, resp, taken])))

rows.sort(key=lambda x: -x["rpn"])
with open(DATA / "pfmea.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FIELDNAMES)
    w.writeheader()
    w.writerows(rows)

# Control Plan, derived from the PFMEA (one row per controlled characteristic)
CONTROL = [
 ("Bore diameter", "49.950-50.050 mm", "Gauge (same as Project 1); standardised probe path, seated in fixture",
  "5 parts per subgroup", "Every subgroup / production run", "X-bar/R chart, Nelson Rule 1",
  "Stop, hold last subgroup, notify supervisor, check tool offset / fixture / soak first — see Project 4 (8D)"),
 ("Part seating / fixturing", "Fully seated, locating face in contact", "Seating check (stop + indicator) before measuring",
  "Every part", "Every measurement", "Seating check in the work instruction",
  "Re-seat the part; if it will not seat, hold it and check the fixture / locating pin"),
 ("Gauge calibration / master part", "Master part within its check limits", "Master-part check at shift start",
  "1 master part", "Start of every shift", "Master-part log",
  "Stop measuring; recalibrate the gauge; re-check parts measured since the last good master check"),
 ("Part cleanliness", "Bore clean, no chips / residue", "Wipe + air blow, visual check under light",
  "Every part", "Every measurement", "Cleaning step in the work instruction",
  "Clean again; if residue will not clear, hold the part and check upstream"),
 ("Borderline accept/reject", "Result within gauge-uncertainty band of a limit", "Second measurement, second seating / operator",
  "Every borderline result", "As it occurs", "Borderline-part rule in the work instruction",
  "Hold the part for review; do not accept on a single reading"),
 ("Fixture condition", "Locating pin / fixture within wear limits", "Fixture inspection",
  "1 fixture", "Per preventive-maintenance schedule", "Fixture inspection log",
  "Remove the fixture from service; repair / replace the locating pin"),
]
with open(DATA / "control_plan.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["characteristic", "specification", "measurement_method",
                "sample_size", "frequency", "control_method", "reaction_plan"])
    w.writerows(CONTROL)

top = rows[:5]
summary = {
    "characteristic": "Bore diameter (mm)",
    "nominal": 50.0, "lsl": 49.95, "usl": 50.05,
    "note": "SIMULATED portfolio study. Ratings are assessed judgement, grounded in Projects 1-2 where stated. No Tesla / supplier / customer data.",
    "n_rows": len(rows),
    "top_rpn": [{"id": r["id"], "failure_mode": r["potential_failure_mode"],
                 "S": r["severity"], "O": r["occurrence"], "D": r["detection"], "rpn": r["rpn"]}
                for r in top],
    "max_rpn": rows[0]["rpn"],
    "severity_10_rows": [r["id"] for r in rows if r["severity"] == 10],
    "severity_9_rows": [r["id"] for r in rows if r["severity"] == 9],
    "rpn_threshold_note": "RPN is a ranking aid only. Severity 9-10 rows (F06, F09, F12, F14) need action even at a moderate RPN.",
    "control_plan_rows": len(CONTROL),
}
with open(OUT / "pfmea_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# Pareto chart: top 8 RPNs
top8 = rows[:8]
plt.figure(figsize=(10, 5))
plt.bar([r["id"] for r in top8], [r["rpn"] for r in top8])
plt.ylabel("RPN (S x O x D)")
plt.title("PFMEA — top RPNs (bore-diameter inspection, simulated)")
for i, r in enumerate(top8):
    plt.text(i, r["rpn"] + 6, str(r["rpn"]), ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(VIS / "pfmea_rpn_pareto.png", dpi=150)
plt.close()

print(f"PFMEA rows: {len(rows)}")
for r in rows:
    print(f"  {r['id']} RPN {r['rpn']:3d}  S{r['severity']} O{r['occurrence']} D{r['detection']}  {r['potential_failure_mode'][:70]}")
print("Control Plan rows:", len(CONTROL))
print("Top RPN:", rows[0]["id"], rows[0]["rpn"])
