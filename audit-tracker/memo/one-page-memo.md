# Project 8 — Internal Audit / ISO 9001 Tracker: one-page memo

**SIMULATED model audit program. Not a real audit; no certification claimed.**

## The problem
Projects 1–7 built the measurements, the analysis, the control plan, the CAPA system and the data pipeline. None of them asked the question an audit asks: is the system actually being followed, and does anyone check? An audit is not a checklist — it is a loop: plan, check, correct, verify, follow up. This project models that loop for the same bore inspection process.

## What was built
An 18-item checklist mapped to ISO 9001:2015 clauses, and 15 simulated findings (seed 404) with severity, simulated evidence, corrective action, owner role, due date and status. MySQL schema, analysis in Python, two visuals.

## What the numbers say
- 2 major, 8 minor, 5 observations. 9 verified closed (60%), 1 closed pending verification, 5 open, 1 overdue.
- Both majors are verified closed: the marginal gauge still being used for accept/reject (7.1.5), and NCRs with no disposition (8.7).
- The one overdue finding is AF-2026-07 (clause 9.1): no reaction-plan entry for the subgroup 19 Rule 1 break — the same failure the PFMEA ranked RPN 216.
- One finding (AF-2026-15, clause 9.2) has sat "closed pending verification" since late August 2026 (closed 2026-08-22).

## The honest reading
The audit did its main job: it found the two systemic problems and they are closed and verified. What it has not done yet is the ordinary follow-through — five minor findings open, one overdue, one verification left hanging for months. That pattern is normal in a real audit programme, and it is the pattern that matters: systems fail in the follow-through, not in the finding.

The second honest reading is about verification. "Closed" and "verified closed" are different statuses in this model on purpose. A corrective action that was done but never checked is an unproven claim, and Project 6's recurrence data — 9 of 14 failure modes recurring within 30 days — is what happens when actions are closed without verification. The audit tracker and the CAPA system are two views of the same discipline.

## What this does not prove
It proves Danny can design an audit programme, map checkpoints to ISO 9001 clauses, grade findings, and run the closure loop. It does not prove he has audited a real system, and it is not a gap assessment against the full standard. The findings are simulated, written to tie to the earlier projects — that linkage is the point of the exercise, and it is labelled as such throughout.
