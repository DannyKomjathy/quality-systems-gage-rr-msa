-- SPC + Capability — MySQL analysis queries (MySQL 8.0: CTEs + window functions)
USE quality_msa;

-- 1. Subgroup means and ranges — the X-bar/R inputs (n=5, A2=0.577, D4=2.114)
WITH sub AS (
  SELECT subgroup_no,
         AVG(measurement_mm) AS xbar,
         MAX(measurement_mm)-MIN(measurement_mm) AS r
  FROM spc_measurements GROUP BY subgroup_no
), limits AS (
  SELECT AVG(xbar) AS xbarbar, AVG(r) AS rbar FROM sub
)
SELECT s.subgroup_no, ROUND(s.xbar,4) AS xbar_mm, ROUND(s.r,4) AS range_mm,
       ROUND(l.xbarbar + 0.577*l.rbar,4) AS ucl_xbar,
       ROUND(l.xbarbar - 0.577*l.rbar,4) AS lcl_xbar,
       CASE WHEN s.xbar > l.xbarbar + 0.577*l.rbar OR s.xbar < l.xbarbar - 0.577*l.rbar
            THEN 'RULE 1 — beyond 3 sigma' ELSE '' END AS flag
FROM sub s CROSS JOIN limits l ORDER BY s.subgroup_no;

-- 2. Overall mean / SD — the Pp/Ppk inputs (do NOT quote Cpk until stable)
SELECT ROUND(AVG(measurement_mm),4) AS grand_mean_mm,
       ROUND(STDDEV_SAMP(measurement_mm),4) AS sigma_overall_mm,
       COUNT(*) AS n
FROM spc_measurements;

-- 3. Shift check: subgroups 18-20 vs the rest
SELECT CASE WHEN subgroup_no BETWEEN 18 AND 20 THEN 'shift_18-20' ELSE 'rest' END AS period,
       COUNT(*) AS n, ROUND(AVG(measurement_mm),4) AS mean_mm
FROM spc_measurements GROUP BY period;
