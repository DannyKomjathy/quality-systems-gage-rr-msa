-- Project 8 — Internal audit / ISO 9001 tracker (SIMULATED)
-- MySQL 8.0. Model audit program, NOT a certification audit.
-- No Tesla / supplier / customer data.
CREATE DATABASE IF NOT EXISTS quality_audit;
USE quality_audit;

CREATE TABLE IF NOT EXISTS audit_checklist (
  checklist_id VARCHAR(10) PRIMARY KEY,
  iso_clause   VARCHAR(10) NOT NULL,   -- ISO 9001:2015 clause, e.g. 7.1.5
  clause_name  VARCHAR(100) NOT NULL,
  checkpoint   VARCHAR(300) NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_finding (
  finding_id       VARCHAR(20) PRIMARY KEY,
  checklist_id     VARCHAR(10) NOT NULL,
  iso_clause       VARCHAR(10) NOT NULL,
  severity         ENUM('major', 'minor', 'observation') NOT NULL,
  evidence_simulated VARCHAR(500) NOT NULL,  -- simulated evidence note, not a real record
  corrective_action VARCHAR(300) NOT NULL,
  owner_role       VARCHAR(50)  NOT NULL,    -- model role, not a named person
  date_opened      DATE         NOT NULL,
  due_date         DATE         NOT NULL,
  date_closed      DATE         NULL,
  status           ENUM('open', 'closed pending verification', 'verified closed') NOT NULL,
  overdue          ENUM('yes', 'no') NOT NULL DEFAULT 'no',
  FOREIGN KEY (checklist_id) REFERENCES audit_checklist (checklist_id)
);

-- Load data/checklist.csv into audit_checklist and data/findings.csv into
-- audit_finding with LOAD DATA INFILE (skip the header row).

-- --- Analysis queries ---
-- Findings by status:
-- SELECT status, COUNT(*) AS n FROM audit_finding GROUP BY status;
-- Findings by clause:
-- SELECT iso_clause, COUNT(*) AS n FROM audit_finding GROUP BY iso_clause ORDER BY n DESC;
-- Open and overdue, as of 2026-12-07:
-- SELECT finding_id, iso_clause, severity, due_date FROM audit_finding
--  WHERE status = 'open' AND overdue = 'yes';
-- Closed but not yet verified (effectiveness unproven):
-- SELECT finding_id, iso_clause, date_closed FROM audit_finding
--  WHERE status = 'closed pending verification';
-- Clauses checked with no findings:
-- SELECT iso_clause FROM audit_checklist
--  WHERE iso_clause NOT IN (SELECT iso_clause FROM audit_finding);
