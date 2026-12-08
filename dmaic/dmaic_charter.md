# DMAIC Project Charter — Bore-Diameter Measurement & Capability (SIMULATED)

| | |
|---|---|
| **Project title** | Can we trust the bore measurement, and is the process capable? |
| **Characteristic** | Bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm |
| **Problem statement** | Bore-diameter measurements vary enough that accept/reject calls near a limit can flip on noise (Gage R&R 24.91% of tolerance), and the process showed a shift of +0.012 mm in subgroups 18–20 while the capability numbers still looked good (Cpk 1.63). We do not know which is broken: the gauge, the fixture, or the process. |
| **Goal** | Decide, with data: fix the measurement system first, then judge capability only on stable data, and put a control plan + CAPA system in place so a repeat shift is caught and acted on. Targets (model targets, from the studies): Gage R&R <10% of study and <10% of tolerance on re-run; stable-only Cpk ≥ 1.33 quoted only after stability is shown. |
| **Scope** | In scope: bore-diameter inspection — receive/clean, seat/clamp, measure, record, accept/reject — for the simulated part set in Projects 1–2. Out of scope: machining itself, supplier quality, GD&T, APQP/PPAP submission, ISO 9001 certification. |
| **Data** | Simulated only. Project 1: 90 measurements, seed 42. Project 2: 125 measurements, seed 123. DOE: 24 runs, seed 77. CAPA: 90 NCRs, seed 202. No Tesla / supplier / customer data. |
| **Team (model roles)** | Quality Engineer (project lead), Inspector (measurement), Supervisor (reaction plan), Calibration (master-part checks), Fixture owner (seating/fixturing). These are roles in the model, not named people. |
| **Timeline (model)** | Define: charter and question. Measure: Gage R&R. Analyze: SPC, hypothesis tests, DOE. Improve: DOE best setting (+, +, +). Control: PFMEA control plan + CAPA system + audit tracker (Project 8). |
| **Success looks like** | A re-run Gage R&R under the improved setting that is no longer marginal; an SPC chart with a written reaction plan that is actually followed; NCRs that close on time and do not recur. None of those three has happened yet in this portfolio — they are the verification plans in Projects 4 and 6, stated as plans. |
