# Project 7 — MES / Quality Data Pipeline: Dashboard Spec

**SIMULATED data only. No published Tableau workbook exists for this project — this is the spec for one, plus the Python-computed SPC that would feed it.**

## Source
`data/inspections.csv` (600 rows) or the `quality_mes.inspection` table in MySQL (`sql/01_schema_mysql.sql`). Fields: inspection_id, timestamp, part_serial, station, operator, measured_mm, pass_fail. `true_part_mm` and `shift_inserted` are simulation labels — **exclude them from the dashboard**.

## Sheets (Tableau / Power BI)
1. **X-bar chart** — subgroup means (5 inspections per subgroup, time order), centre line = baseline Xbarbar 50.0012 mm, UCL 50.0247 / LCL 49.9777 (from baseline subgroups 1–40). Red X marks Nelson Rule 1 breaks (subgroups 89, 97, 109). Filter: station, operator, date.
2. **R chart** — subgroup ranges, UCL 0.0861 mm (D4 × Rbar; computed from the unrounded Rbar, rounded Rbar 0.0407). Shows spread did not change when the mean shifted — the shift is a mean shift, not a spread problem.
3. **Measurement histogram** — measured_mm, bins ~0.005 mm, spec lines at 49.950 / 50.050. Shows 592 pass / 8 fail (98.7% pass).
4. **Pass/fail by station and by operator** — small tables/bars: ST-1 2 fails / 190, ST-2 1 / 181, ST-3 5 / 229; operators A 3 / 188, B 2 / 215, C 3 / 197. No station or operator stands out — do not claim one does.
5. **Traceability lookup** — filter by part_serial: shows that part's timestamp, station, operator, measured value and pass/fail, plus the 4 inspections before and after it (containment view).

## Alerts (what the pipeline must do, not just display)
- **Nelson Rule 1:** any subgroup mean outside UCL/LCL → alert, hold last subgroup, notify supervisor (the Project 3 control-plan reaction plan). First fired at subgroup 89.
- **Nelson Rule 4:** 8 consecutive subgroup means on one side of the centre → alert, investigate. First sustained run in the shifted period starts at subgroup 89; one chance run also occurred in the baseline (subgroup 9) — a run alone is a signal to look, not proof.
- **Fail:** any single measurement outside spec → hold that part, record an NCR in the Project 6 system.

## Refresh
In this model the feed is a static CSV. In a real MES the dashboard would refresh on each new inspection (or every subgroup), and the SPC limits would be frozen from a baseline period and re-based only after a verified process change — not recomputed every day, which would hide shifts.
