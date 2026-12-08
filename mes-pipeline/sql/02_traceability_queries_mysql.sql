-- Project 7 — traceability queries (SIMULATED data)
-- Run against quality_mes.inspection after loading data/inspections.csv.
USE quality_mes;

-- 1. Full history of one part (traceability by serial):
-- SELECT * FROM inspection WHERE part_serial = 'SN-20420' ORDER BY ts;

-- 2. Everything measured at one station on one day:
-- SELECT inspection_id, ts, part_serial, operator, measured_mm, pass_fail
--   FROM inspection WHERE station = 'ST-2' AND DATE(ts) = '2026-11-10' ORDER BY ts;

-- 3. Failures by station and by operator (the dashboard's first two tiles):
-- SELECT station, COUNT(*) AS n, SUM(pass_fail = 'fail') AS fails FROM inspection GROUP BY station;
-- SELECT operator, COUNT(*) AS n, SUM(pass_fail = 'fail') AS fails FROM inspection GROUP BY operator;

-- 4. Parts measured since the last good master-part check (containment):
--    In this model there is no master-part table; in a real MES this joins the
--    inspection table to a calibration-check table on ts. The Project 6 CAPA
--    system is where a containment hold would be recorded as an NCR.

-- 5. Subgroup means in time order (what build_mes.py computes in Python):
--    MySQL has no built-in X-bar chart; compute subgroup means in Python or in
--    the dashboard tool from the ordered measured_mm values, 5 per subgroup.
-- SELECT measured_mm FROM inspection ORDER BY ts;
