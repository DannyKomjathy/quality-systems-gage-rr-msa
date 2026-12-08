# 8D — SPC Shift, Subgroups 18–20 — one-page memo

**Problem:** Subgroup 19 broke Nelson Rule 1 on the bore-diameter X-bar chart.
**Characteristic:** Bore diameter, nominal 50.000 mm, spec 49.950–50.050 mm.
**Data: SIMULATED for a portfolio study.** No Tesla, supplier, or customer data are used.
**Honest limit, up front:** the shift was INSERTED in the Project 2 simulation (+0.012 mm, subgroups 18–20). This 8D is a structured walkthrough of the method, not a real investigation where the cause was unknown. D4 and D6 below say exactly which parts are demonstration and which would be real work in a live case.

## The 8D, in order

**D0 — Prepare / is an 8D needed?** Yes, in this walkthrough, because a Rule 1 break plus a three-subgroup shift is a nonconformance needing containment and a documented fix — not a one-point wobble to watch. (See "When 8D is / is not necessary" below.)

**D1 — Team.** In a real case: Quality Engineer (lead), Inspector who plotted the chart, Process / Tooling owner, Supervisor. In this portfolio study the team is a one-person study — stated, not dressed up as a real team.

**D2 — Describe the problem.** X-bar chart, 25 subgroups × 5: subgroup 19 mean 50.0131 mm, above UCL 50.0108 (Nelson Rule 1, the only Rule 1 break). Subgroup means 18/19/20: 50.0046 / 50.0131 / 50.0050 mm. Mean of 18–20 is 50.0075 mm vs 49.9966 mm for subgroups 1–17 — observed shift +0.0109 mm (inserted shift in the design: +0.012 mm; the difference is sampling noise). R-bar 0.0227 mm, no R-chart break — a mean shift, not more spread. Capability on the numbers Cp 1.70, Cpk 1.63 — do not quote as final, the process is not stable.

**D3 — Containment (immediate).** Hold the parts from subgroups 18–20 and any parts made since the last in-control subgroup (17). Stop the process if the shift is still present. Sort / re-measure held parts — with the Project 1 caveat that the gauge is marginal (Gage R&R 24.91% of tolerance), so a single re-measure near a limit does not settle a held part; use the borderline-part rule from Project 3. Notify the supervisor and the next operation. Containment is about stopping bad parts going out, not about fixing anything yet.

**D4 — Root cause.** Ishikawa branches checked: Man (operator change? No — operator means in Project 1 differ by ~0.003 mm), Machine (tool offset / wear — the leading branch), Method (probe path — contributes to noise, not a step shift), Measurement (gauge drift — would shift all readings, and the master-part check in Project 3 would catch it), Material (part batch — no batch change in the data), Environment (temperature — would drift gradually, not step in 3 subgroups).
5 Whys, as a demonstration: Why did subgroup 19 break the limit? The subgroup mean shifted up. Why? The process mean shifted +0.012 mm for three subgroups. Why? In the simulation, that is the inserted cause — tool offset / wear was the modelled special cause. **In a real investigation this is the point where the answer would come from checking the tool offset log, the fixture, and the temperature log at subgroups 18–20 — not from the simulation design.** That check was not (and could not be) done here, because there is no real tool to check. The memo does not pretend otherwise.
Root cause (simulated): tool offset / wear shifting the process mean, with the gauge's marginal repeatability making the shift harder to see early.

**D5 — Corrective actions (chosen).** Reset / replace the tool offset (the simulated cause), re-seat and verify the fixture, and re-measure a master part to confirm the gauge has not also drifted. Do not widen the spec, and do not "recalculate the limits to include the shift" — that hides it.

**D6 — Verify the fix.** This is a PLAN, not a completed verification. What a real re-run would need to show: 25 fresh subgroups after the fix, no Nelson Rule 1–4 breaks, a new stable mean, and only then a recalculated Cpk — the honest target from Project 2 is the stable-only Cpk 1.52, not 1.63. No fresh subgroups were collected for this project, so D6 is not claimed as done.

**D7 — Preventive actions.** Add the tool-offset check to the Control Plan (Project 3): check offset at a set interval, log it on the SPC chart, and review the X-bar chart every subgroup with the written reaction plan (stop / hold / notify on any Rule 1 break). Add fixture ID and tool-offset log entries to the chart so the next shift can be traced in minutes, not days. Update the PFMEA (Project 3, F14) with what was learned — the reaction plan is now a lived control, not just a written one.

**D8 — Congratulate the team / close.** In a real case: close only after D6 verification passes, record the lesson in the PFMEA and Control Plan, and recognise the inspector who raised the Rule 1 break. In this study: the 8D is closed as a walkthrough, with D6 explicitly open — it would be dishonest to close a real 8D without a verification run.

## When 8D is / is not necessary — in plain English
- **Use 8D when:** a real nonconformance has escaped or could escape — a customer complaint, a failed audit finding, a Rule 1 break with parts already made, a repeat problem. It is for containment + a documented, verified fix (CAPA).
- **Do NOT use 8D when:** a chart wobbles once inside the limits, a single outlier with no pattern (like subgroup 12 in Project 2, 50.042 mm, mean still in control), or a signal you can already explain and fix in the normal reaction plan. For those, the Control Plan reaction plan is enough — an 8D would be padding.
- **Here:** it is included because it demonstrates the CAPA/8D competency, it reuses real (simulated) SPC data, and it shows containment differing from the gauge fix. If this were a live shop floor, the same shift would earn a real 8D; as a portfolio study, it earns a walkthrough, and the memo labels it as one.

## Files
- `python/build_8d.py` — recomputes subgroup means from Project 2 data, writes `outputs/8d_verification.json`
- `outputs/8d_verification.json` — subgroup 19 mean, shift, Rule 1 list
- `visuals/subgroup_means_8d.png` — subgroup means with limits, shift highlighted
