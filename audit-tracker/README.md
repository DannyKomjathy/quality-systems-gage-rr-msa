# Project 8 — Internal Audit / ISO 9001 Tracker

**Status: built locally, not yet published. SIMULATED — model audit program, not a real audit. No ISO 9001 certification is claimed. No Tesla / supplier / customer data.**

## The question
How does an audit work as a system — not a checklist, but a loop that finds a problem, fixes it, and proves the fix worked?

## Answer in one line
**18 checklist items across 17 ISO 9001:2015 clauses, 15 simulated findings (2 major, 8 minor, 5 observations): 9 verified closed (60.0%), 1 closed pending verification, 5 open (33.3%), 1 overdue — and both majors are verified closed, so the open work is all minor.**

## What this is
A model internal-audit program for the same bore-diameter inspection process as Projects 1–7.

- `data/checklist.csv` — 18 checkpoints mapped to ISO 9001:2015 clauses (4.4 through 10.3).
- `data/findings.csv` — 15 findings, seed 404, reference date 2026-12-07. Evidence notes are labelled simulated.
- `python/build_audit.py` — generates the findings and computes every number in `outputs/audit_summary.json`. Re-run it to reproduce.
- `sql/01_schema_mysql.sql` — MySQL 8.0 schema for checklist and findings, plus the analysis queries.
- `visuals/` — findings by clause, findings by status.

## How the audit loop works (the rule this system runs on)
1. **Plan** — checklist by clause, one audit of this process (model schedule: quarterly; the last one before this model audit was 5 months ago — finding AF-2026-15, clause 9.2).
2. **Check** — each checkpoint is met or a finding is raised, with severity: major (systemic / escape risk), minor (one failure of a control), observation (improvement, no failure yet).
3. **Correct** — every finding gets a corrective action, an owner role, and a 30-day due date.
4. **Verify** — closure has two steps. "Closed pending verification" means the action was done; "verified closed" means someone checked it worked. Only the second counts as finished.
5. **Follow up** — open findings age; overdue is counted; clauses with no findings are reported too, because "no findings" can mean a strong area — or a checkpoint that was not really tested.

## Results — read them honestly
- **The two majors are the story, and they are closed:** AF-2026-01 (7.1.5 — marginal Gage R&R, parts still accepted on single readings) and AF-2026-02 (8.7 — NCRs with no recorded disposition). Both verified closed. That is what a good audit does first.
- **The open work is the slow, ordinary kind:** 5 open, all minor, including the reaction-plan entry for the subgroup 19 Rule 1 break (AF-2026-07, clause 9.1) — which is overdue, and which is the same failure the PFMEA ranked RPN 216. An overdue finding on the highest-risk control is the one to chase.
- **One finding exposes a verification gap:** AF-2026-15 (clause 9.2, audit schedule) has sat "closed pending verification" since late August 2026 (closed 2026-08-22). A system that closes actions without verifying them will keep re-finding the same problems — which is exactly what the CAPA recurrence data in Project 6 shows.
- **Three clauses had no findings** (4.4, 6.2, 8.6). That is reported, not hidden. In a real audit the auditor would ask whether those checkpoints were genuinely strong or just lightly tested.
- **Findings tie back to the earlier projects on purpose:** C05/C06 → Project 1 (Gage R&R), C09/C15 → Projects 2/4 (SPC shift, 8D), C17 → Project 6 (CAPA recurrence), C12 → Project 7 (traceability). An audit that cannot link its findings to the data is just an opinion.

## How to reproduce
```bash
python3 python/build_audit.py
# expected: 15 findings, 2 major / 8 minor / 5 observations,
# 9 verified closed / 1 pending verification / 5 open, 1 overdue
```

## Limits
- Simulated findings written by the author — the severity mix reflects the author's judgement, not a real audit. Do not quote these as audit results of any real organisation.
- Clause mapping is to ISO 9001:2015 clause numbers/names only; it is not a gap assessment against the full standard, and no certification is claimed or implied.
- See `memo/one-page-memo.md`.
