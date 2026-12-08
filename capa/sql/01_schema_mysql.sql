-- Project 6 — Nonconformance / CAPA system (SIMULATED)
-- MySQL 8.0. Load data/ncr.csv with LOAD DATA INFILE, or insert rows by hand.
-- No Tesla / supplier / customer data. Reference date 2026-12-07.
CREATE DATABASE IF NOT EXISTS quality_capa;
USE quality_capa;

CREATE TABLE IF NOT EXISTS ncr (
  ncr_id          VARCHAR(20)  PRIMARY KEY,
  date_opened     DATE         NOT NULL,
  defect_type     VARCHAR(200) NOT NULL,
  pfmea_id        VARCHAR(10)  NOT NULL,   -- F01-F14, Project 3 PFMEA
  severity        TINYINT      NOT NULL CHECK (severity BETWEEN 1 AND 10),
  part_serial     VARCHAR(20)  NOT NULL,
  operator        CHAR(1)      NOT NULL,
  station         VARCHAR(10)  NOT NULL,
  disposition     ENUM('use-as-is', 'rework', 'scrap', 'return') NOT NULL,
  status          ENUM('open', 'closed') NOT NULL,
  due_date        DATE         NOT NULL,
  date_closed     DATE         NULL,
  days_to_close   INT          NULL,
  overdue         ENUM('yes', 'no') NOT NULL DEFAULT 'no',
  closed_late     ENUM('yes', 'no') NOT NULL DEFAULT 'no',
  eight_d_id      VARCHAR(80)  NULL,       -- NULL unless an 8D was opened
  corrective_action VARCHAR(200) NOT NULL,
  INDEX idx_pfmea (pfmea_id),
  INDEX idx_status_due (status, due_date),
  INDEX idx_opened (date_opened)
);

CREATE TABLE IF NOT EXISTS eight_d_case (
  eight_d_id      VARCHAR(80)  PRIMARY KEY,
  ncr_id          VARCHAR(20)  NOT NULL,
  title           VARCHAR(200) NOT NULL,
  status          ENUM('open', 'closed', 'verification-planned') NOT NULL,
  d6_verification TEXT NULL,                -- plan, not a completed re-run (Project 4)
  FOREIGN KEY (ncr_id) REFERENCES ncr (ncr_id)
);

-- Example: the Project 4 8D case, linked to its F14 NCR in data/ncr.csv.
-- INSERT INTO eight_d_case VALUES
-- ('8D-2026-001 (Project 4 walkthrough: SPC shift, subgroups 18-20)',
--  '<NCR id of that F14 row>', 'SPC shift, subgroups 18-20', 'verification-planned',
--  '25 fresh subgroups, no Nelson Rule 1-4 breaks, then quote stable-only Cpk 1.52');

-- --- Analysis queries ---
-- Pareto of defect types:
-- SELECT pfmea_id, COUNT(*) AS n FROM ncr GROUP BY pfmea_id ORDER BY n DESC;
-- Open and overdue, as of 2026-12-07:
-- SELECT COUNT(*) FROM ncr WHERE status = 'open' AND overdue = 'yes';
-- Median days to close (closed NCRs only):
-- SELECT AVG(days_to_close) FROM ncr WHERE status = 'closed';
--   (use a percentile function or export to Python for the exact median)
-- Recurrence: failure modes with 3+ NCRs in any 30 days:
-- SELECT pfmea_id, COUNT(*) AS n FROM ncr
--  WHERE date_opened >= '2026-11-07' GROUP BY pfmea_id HAVING n >= 3;
-- NCRs linked to an 8D:
-- SELECT COUNT(*) FROM ncr WHERE eight_d_id IS NOT NULL AND eight_d_id <> '';
