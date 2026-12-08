# Project 6 — Nonconformance / CAPA: one-page memo

**SIMULATED. Model system, not a real plant system. Reference date 2026-12-07.**

## The problem
Projects 1–5 proved we could measure a bore and spot a shift. They did not answer the next question: when a part fails, what happens to it, and how do we know the fix worked? That is what a nonconformance / CAPA system is for. This project builds a small model of one, for the same bore, using the same failure modes the PFMEA already ranked.

## What was built
90 simulated NCRs (seed 202), each tied to a PFMEA failure mode F01–F14, with severity from the PFMEA, a disposition (use-as-is / rework / scrap / return), a due date (14 days, 30 with an 8D), a status, and a corrective action. MySQL schema, Pareto and aging analysis in Python, two visuals.

## What the numbers say
- 46 closed (51.1%), 44 open. Median time to close: 14 days.
- 21 open NCRs are overdue (47.7% of open). Another 15 closed NCRs closed late (32.6% of closed).
- 21 NCRs (23.3%) are linked to an 8D — every escape, most ignored SPC signals.
- Top defects: F14 SPC signal ignored (16), F03 part not seated (15), F09 poor repeatability (12) — 47.8% of all NCRs, and the same top three the PFMEA ranked by RPN (216, 192, 270).
- 9 of 14 failure modes recur: 3+ NCRs in a 30-day window.

## The honest reading
The overdue rate is not a data error; it is what happens when the due date (14 days) equals the median time to close (14 days). Half of everything will be late by construction. A real quality manager reading this would do one of two things: lengthen the due date for ordinary corrections, or add resource. Pretending the target is fine while a third of closures miss it is how a CAPA system loses credibility.

The second honest reading is about recurrence. If F03 keeps appearing month after month, the seating-stop action has not worked, or it was never actually done. A CAPA system earns its keep by reopening repeat problems as 8Ds, not by closing NCRs on time.

## When to open an 8D, and when not to
Open one for an escape, an ignored SPC signal, or a repeat severity-9/10 problem. Do not open one for a single dirty bore or a single data-entry slip — correct it, record it, watch whether it comes back. The Project 4 8D on the SPC shift is the template here, and it stays labelled a walkthrough: the cause was known by construction, and D6 verification is a plan for 25 fresh subgroups, not a completed re-run.

## What this does not prove
These are simulated NCRs weighted by the author, so the Pareto proves the system works, not that a real plant has these defect rates. It proves Danny can design the data model, the lifecycle rules, and the analysis a Quality Systems Engineer actually runs — not that he has run one in production.
