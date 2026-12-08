# Project 6 — Nonconformance / CAPA System

**Status: built locally, not yet published. SIMULATED — model system, not a real plant system. No Tesla / supplier / customer data.**

## The question
When a part fails inspection, where does it go — and how do we know the fix worked?

## Answer in one line
**90 simulated NCRs: 46 closed (51.1%), 44 open, 21 open-and-overdue (47.7% of open), 21 linked to an 8D (23.3%), median time to close 14 days.**
The top three defect types — SPC signal ignored (F14, 16), part not seated (F03, 15), poor repeatability (F09, 12) — are 47.8% of all NCRs, and they are the same three risks the PFMEA ranked highest.

## What this is
A model nonconformance / corrective-action system for the same bore-diameter story as Projects 1–5. Every NCR is tied to a PFMEA failure mode (F01–F14, Project 3), with a severity taken from that PFMEA, a disposition, a due date, a status, and a corrective action. Severe cases get an 8D; ordinary cases get a simple correction.

- `data/ncr.csv` — 90 NCRs, seed 202, reference date 2026-12-07.
- `python/build_capa.py` — generates the data and computes every number in `outputs/capa_summary.json`. Re-run it to reproduce.
- `sql/01_schema_mysql.sql` — MySQL 8.0 schema for NCRs and linked 8D cases, plus the analysis queries.
- `visuals/` — Pareto by failure mode, open-NCR aging.

## The NCR lifecycle (the rule this system runs on)
1. **Open** — a defect is found at inspection; the part is held and the NCR records defect, part serial, operator, station, severity.
2. **Disposition** — use-as-is, rework, scrap, or return. An escape (F12, bad part accepted) is never use-as-is.
3. **Correct / contain** — fix the part and stop more bad parts being made.
4. **8D or simple correction?** — open an 8D for an escape, an ignored SPC signal, or any severity-9/10 case that keeps recurring. Everything else gets the PFMEA's recommended action and a due date (14 days; 30 days with an 8D).
5. **Verify and close** — the corrective action is checked, not just claimed. A closed NCR records days to close; a late closure is counted separately from an open overdue item.
6. **Recurrence check** — 3+ NCRs of the same failure mode in any 30 days flags a repeat problem, which is how a "fixed" issue gets reopened as an 8D.

One NCR is the Project 4 8D case itself: the SPC shift, subgroups 18–20. That 8D is a walkthrough, not a real investigation, and its D6 verification is a plan.

## Results — read them honestly
- **Overdue is high, and the reason is in the design, not hidden:** the ordinary due date is 14 days and the median time to close is also 14 days, so about a third of closed NCRs (32.6%) close late and 47.7% of open NCRs are past due. In a real system that would mean the 14-day target is unrealistic for this workload, or the workload needs more resource — it is a finding, not a pass.
- **The Pareto matches the PFMEA.** F14/F03/F09 top both lists. That is the point of linking NCRs to PFMEA IDs: the risks we predicted are the defects we actually see, in this simulated data.
- **Recurrence is widespread:** 9 of 14 failure modes have a 30-day window with 3+ NCRs. A corrective action that does not stop recurrence is not a corrective action — it is a correction.
- **8D rate 23.3%** is high for a real plant, and it is driven by the severity rule (every escape, most F14s). In a real system the bar for opening an 8D would be set by the quality manager, not by a script rule.

## How to reproduce
```bash
python3 python/build_capa.py
# expected: 90 NCRs, 46 closed / 44 open, 21 overdue, 21 linked to 8D, median close 14 days
```

## Limits
- Simulated NCRs, seeded and weighted by the author — the Pareto reflects the weights chosen, not a real plant's defect mix. Do not quote these rates as plant performance.
- No real CAPA workflow, approval, or audit trail is modelled. This is the data model and the analysis, not a working QMS.
- See `memo/one-page-memo.md`.
