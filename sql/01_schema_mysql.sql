-- Gage R&R / MSA study — MySQL schema
-- Tesla Quality postings name MySQL + MES explicitly; this is the MES-like
-- source of truth for the study. Run in MySQL 8.0+.
-- Data are SIMULATED for a portfolio study. No Tesla/supplier/customer data.
CREATE DATABASE IF NOT EXISTS quality_msa
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE quality_msa;

CREATE TABLE parts (
  part_id        INT PRIMARY KEY,
  part_serial    VARCHAR(32) NOT NULL UNIQUE,
  true_part_mm   DECIMAL(7,4) NULL COMMENT 'Simulation ground truth only — never visible to operators',
  nominal_mm     DECIMAL(7,4) NOT NULL DEFAULT 50.0000,
  lsl_mm         DECIMAL(7,4) NOT NULL DEFAULT 49.9500,
  usl_mm         DECIMAL(7,4) NOT NULL DEFAULT 50.0500
);

CREATE TABLE operators (
  operator_code  CHAR(1) PRIMARY KEY,
  role           VARCHAR(64) NOT NULL DEFAULT 'Quality Inspector'
);

CREATE TABLE gage_rr_measurements (
  measurement_id   INT AUTO_INCREMENT PRIMARY KEY,
  measurement_order INT NOT NULL,
  part_id          INT NOT NULL,
  operator_code    CHAR(1) NOT NULL,
  trial_no         TINYINT NOT NULL CHECK (trial_no BETWEEN 1 AND 3),
  measurement_mm   DECIMAL(7,4) NOT NULL,
  measured_at      TIMESTAMP NULL,
  gauge_id         VARCHAR(32) NOT NULL DEFAULT 'CMM-01',
  FOREIGN KEY (part_id) REFERENCES parts(part_id),
  FOREIGN KEY (operator_code) REFERENCES operators(operator_code),
  UNIQUE KEY uq_study_cell (part_id, operator_code, trial_no)
);
-- Load: LOAD DATA INFILE 'gage_rr_measurements.csv' ... (see 02_load.sql)
