-- SPC + Capability — MySQL schema (extends quality_msa, MySQL 8.0+)
-- Same bore diameter, same spec: 49.950-50.050 mm. Time-ordered subgroups.
USE quality_msa;

CREATE TABLE IF NOT EXISTS spc_measurements (
  measurement_id INT AUTO_INCREMENT PRIMARY KEY,
  subgroup_no    INT NOT NULL CHECK (subgroup_no BETWEEN 1 AND 25),
  sample_no      TINYINT NOT NULL CHECK (sample_no BETWEEN 1 AND 5),
  measurement_mm DECIMAL(7,4) NOT NULL,
  shift_flag     VARCHAR(16) NOT NULL DEFAULT 'baseline',
  UNIQUE KEY uq_spc_cell (subgroup_no, sample_no)
);
-- Load data/spc_measurements.csv (125 rows, simulated — see python script).
