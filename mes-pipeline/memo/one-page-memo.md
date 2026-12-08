# Project 7 — MES / Quality Data Pipeline: one-page memo

**SIMULATED. Model pipeline, not a real MES. No published Tableau workbook.**

## The problem
Projects 1–2 were one-off studies: a CSV, an analysis, a chart. A quality engineer in production does not get a CSV — they get a stream of inspections all day, and the system has to store them, chart them, catch a shift, and find a bad part by its serial number. This project models that pipeline for the same bore.

## What was built
A simulated feed of 600 inspections (seed 303, 20 days, 3 stations, 3 operators), a MySQL inspection table, traceability queries, Python SPC with frozen baseline limits, a dashboard spec for Tableau / Power BI, and two visuals. A +0.012 mm shift was inserted from inspection 421 onward, labelled, to test whether the alerts catch it.

## What happened
- 592 pass, 8 fail (98.7%). No station or operator stands out.
- Baseline (subgroups 1–40): Xbarbar 50.0012 mm, Rbar 0.0407, UCL 50.0247, LCL 49.9777.
- The shift was caught at subgroup 89 — first Rule 1 break and first sustained Rule 4 run, 4 subgroups (about 20 parts) after it started. Three Rule 1 breaks in total (89, 97, 109).
- The shifted-period mean moved +0.0111 mm, against +0.012 inserted. The R chart did not change — spread was fine, the mean moved.

## The honest reading
Two things matter here, and both are in the numbers. First, a small shift is hard for Rule 1 to see when the limits are wide: +0.012 mm is only about 1.3 sigma of a subgroup mean here, because subgroups carry part-to-part variation. That is why the pipeline needs Rule 4 and the period mean as well as Rule 1 — one rule alone would have taken much longer, or missed it. Second, Rule 4 fires by chance too: one 8-run appeared in the baseline with no shift. So the pipeline's job is not to shout "shift!" at the first signal; it is to hold, check the tool offset and fixture first (the Project 3 reaction plan), and let the sustained signal confirm it.

## What this does not prove
It proves Danny can design the data model, the SPC logic, and the alert rules for a quality data pipeline. It does not prove he has built or run a real MES, integrated a gauge, or handled live production data. The dashboard is a spec, not a published workbook — that distinction is kept on purpose.
