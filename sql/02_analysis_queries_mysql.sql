-- Gage R&R — MySQL analysis queries (MySQL 8.0: CTEs + window functions)
-- These reproduce the descriptive checks before the ANOVA in Minitab/JMP.
USE quality_msa;

-- 1. Study completeness: 10 parts x 3 operators x 3 trials = 90
SELECT COUNT(*) AS n_measurements,
       COUNT(DISTINCT part_id) AS n_parts,
       COUNT(DISTINCT operator_code) AS n_operators
FROM gage_rr_measurements;

-- 2. Operator means — is one inspector systematically high/low?
SELECT operator_code,
       COUNT(*) AS n,
       ROUND(AVG(measurement_mm),4) AS mean_mm,
       ROUND(STDDEV_SAMP(measurement_mm),4) AS sd_mm,
       ROUND(MIN(measurement_mm),4) AS min_mm,
       ROUND(MAX(measurement_mm),4) AS max_mm
FROM gage_rr_measurements GROUP BY operator_code ORDER BY operator_code;

-- 3. Part means — part-to-part variation should dominate a good study
SELECT part_id,
       ROUND(AVG(measurement_mm),4) AS mean_mm,
       ROUND(STDDEV_SAMP(measurement_mm),4) AS sd_mm
FROM gage_rr_measurements GROUP BY part_id ORDER BY part_id;

-- 4. Repeatability preview: within-cell range (same part, same operator)
WITH cell_stats AS (
  SELECT part_id, operator_code,
         MAX(measurement_mm)-MIN(measurement_mm) AS range_mm,
         STDDEV_SAMP(measurement_mm) AS sd_mm
  FROM gage_rr_measurements GROUP BY part_id, operator_code
)
SELECT ROUND(AVG(range_mm),4) AS mean_range_mm,
       ROUND(AVG(sd_mm),4) AS mean_within_cell_sd_mm
FROM cell_stats;

-- 5. Out-of-spec check (descriptive only — MSA verdict is %Study / %Tolerance, not this)
SELECT COUNT(*) AS n_out_of_spec
FROM gage_rr_measurements
WHERE measurement_mm < 49.9500 OR measurement_mm > 50.0500;

-- 6. Export for Minitab/JMP: one row per measurement, no ground-truth column
SELECT measurement_order, part_id, operator_code AS operator,
       trial_no AS trial, measurement_mm
FROM gage_rr_measurements ORDER BY measurement_order;
