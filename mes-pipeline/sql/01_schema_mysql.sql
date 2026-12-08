-- Project 7 — MES / quality data pipeline (SIMULATED)
-- MySQL 8.0. No Tesla / supplier / customer data.
CREATE DATABASE IF NOT EXISTS quality_mes;
USE quality_mes;

CREATE TABLE IF NOT EXISTS inspection (
  inspection_id  VARCHAR(20) PRIMARY KEY,
  ts             DATETIME    NOT NULL,   -- timestamp
  part_serial    VARCHAR(20) NOT NULL,
  station        VARCHAR(10) NOT NULL,   -- ST-1 / ST-2 / ST-3
  operator       CHAR(1)     NOT NULL,   -- A / B / C
  true_part_mm   DECIMAL(7,4) NULL,      -- simulation ground truth ONLY; never in production tables
  measured_mm    DECIMAL(7,4) NOT NULL,
  pass_fail      ENUM('pass', 'fail') NOT NULL,
  shift_inserted ENUM('yes', 'no') NOT NULL DEFAULT 'no',  -- simulation label, not a plant field
  INDEX idx_serial (part_serial),
  INDEX idx_ts (ts),
  INDEX idx_station_ts (station, ts),
  INDEX idx_operator_ts (operator, ts)
);

-- In a real MES, true_part_mm and shift_inserted would NOT exist.
-- The production table is: inspection_id, ts, part_serial, station, operator,
-- measured_mm, pass_fail. Load data/inspections.csv with LOAD DATA INFILE
-- and drop those two columns on load if you want the production shape.
