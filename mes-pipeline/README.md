# Project 7 — MES / Quality Data Pipeline

**Status: built locally, not yet published. SIMULATED — model pipeline, not a real MES. No Tesla / supplier / customer data, no published Tableau workbook.**

## The question
If inspections flowed in all day, how would the data get stored, charted, and acted on — and would the pipeline actually catch a shift?

## Answer in one line
**600 simulated inspections, 592 pass / 8 fail (98.7%); a +0.012 mm shift inserted from inspection 421 was caught at subgroup 89 — first Nelson Rule 1 break and first sustained Rule 4 run, 4 subgroups after the shift started — and the shifted-period mean moved +0.0111 mm, matching the inserted shift.**

## What this is
A model of the pipeline a real MES would run, for the same bore: ingest → store in MySQL → SPC in Python → alert → trace.

- `data/inspections.csv` — 600 inspections, seed 303, 20 working days from 2026-11-02, 3 stations, 3 operators, every part serialised.
- `python/build_mes.py` — generates the feed and computes the SPC. Re-run it to reproduce.
- `sql/01_schema_mysql.sql` + `sql/02_traceability_queries_mysql.sql` — the inspection table and lookups by serial / station / operator / day.
- `dashboard_spec.md` — the Tableau / Power BI spec (5 sheets, alert rules). No workbook is published; the spec is the deliverable, plus the Python SPC outputs.
- `visuals/` — X-bar chart with the shift marked, measurement histogram with spec lines.

## The pipeline
1. **Ingest** — each inspection arrives with timestamp, part serial, station, operator, measured value. In a real MES this comes from the gauge; here it is generated.
2. **Store** — one row per inspection in MySQL. `true_part_mm` and `shift_inserted` exist in the CSV only as simulation labels; a production table would not have them.
3. **SPC** — subgroups of 5 in time order (120 subgroups). Limits are frozen from baseline subgroups 1–40: Xbarbar 50.0012, Rbar 0.0407, UCL 50.0247 / LCL 49.9777. They are not recomputed daily — recomputing would hide the shift.
4. **Alert** — Rule 1 break → hold the last subgroup and notify (Project 3 reaction plan). Rule 4 run → investigate. Any single fail → hold the part and open an NCR in the Project 6 system.
5. **Trace** — any part serial pulls its full history, and the inspections around it for containment.

## Results — read them honestly
- **Detection was real but not instant.** The shift started at subgroup 85; the first Rule 1 break and the first sustained Rule 4 run both came at subgroup 89. That 4-subgroup lag is the honest answer to "would the pipeline catch it" — yes, within about 20 parts, not on the first part.
- **Rule 1 is a slow detector for a small shift here, and the reason is visible:** the limits are wide (Rbar 0.0407) because subgroups contain part-to-part variation, so +0.012 mm is only ~1.3 sigma of a subgroup mean. Only 3 Rule 1 breaks fired in 36 shifted subgroups. The shifted-period mean (+0.0111 mm) is the clearer signal, and the sustained Rule 4 runs (starting 89, continuing through 111) are what confirm it is a shift, not noise.
- **Rule 4 also fires by chance.** One 8-run occurred in the baseline (starting subgroup 9) with no shift at all. A run is a signal to look, not proof — which is why the reaction plan says check the tool offset / fixture first, not "the process has shifted, adjust it."
- **No station or operator stands out.** Fails: ST-3 5/229 vs ST-1 2/190, ST-2 1/181; operators 3/2/3. With 8 fails in 600, those differences are noise — do not claim a station or operator problem.

## What a real MES would do that this model does not
Real-time ingestion from the gauge, automatic holds, master-part calibration checks feeding the same database, user access and audit trails, and integration with the CAPA system so a fail opens an NCR without retyping. This model shows the data model, the SPC logic, and the alert rules — not the integration.

## How to reproduce
```bash
python3 python/build_mes.py
# expected: 600 inspections, 592 pass / 8 fail, Rule 1 breaks at subgroups 89, 97, 109,
# shifted-period mean +0.0111 mm vs baseline
```
See `memo/one-page-memo.md`.
