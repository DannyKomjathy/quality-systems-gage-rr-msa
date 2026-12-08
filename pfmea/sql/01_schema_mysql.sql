-- PFMEA + Control Plan — Project 3. MySQL 8.0.
-- SIMULATED portfolio study. No Tesla / supplier / customer data.
-- Ratings are assessed judgement; see pfmea/README.md and data/pfmea.csv
-- for the rationale behind each S/O/D rating.
CREATE DATABASE IF NOT EXISTS quality_systems;
USE quality_systems;

CREATE TABLE IF NOT EXISTS pfmea (
  id VARCHAR(4) PRIMARY KEY,
  process_step VARCHAR(80) NOT NULL,
  function_text VARCHAR(120),
  potential_failure_mode VARCHAR(200) NOT NULL,
  potential_effect VARCHAR(200),
  potential_cause VARCHAR(200),
  current_prevention_control VARCHAR(200),
  current_detection_control VARCHAR(200),
  severity TINYINT NOT NULL CHECK (severity BETWEEN 1 AND 10),
  occurrence TINYINT NOT NULL CHECK (occurrence BETWEEN 1 AND 10),
  detection TINYINT NOT NULL CHECK (detection BETWEEN 1 AND 10),
  rpn INT GENERATED ALWAYS AS (severity * occurrence * detection) STORED,
  recommended_action VARCHAR(300),
  responsibility VARCHAR(60),
  action_taken_status VARCHAR(120)
);

CREATE TABLE IF NOT EXISTS control_plan (
  id INT AUTO_INCREMENT PRIMARY KEY,
  characteristic VARCHAR(80) NOT NULL,
  specification VARCHAR(60),
  measurement_method VARCHAR(160),
  sample_size VARCHAR(40),
  frequency VARCHAR(60),
  control_method VARCHAR(120),
  reaction_plan VARCHAR(250)
);

-- Example rows (full 14-row PFMEA is in data/pfmea.csv):
-- INSERT INTO pfmea VALUES ('F09','3. Measure bore diameter',
--   'Measure the bore accurately with the gauge',
--   'Poor repeatability — same operator, same part, different reading',
--   'Measurement noise eats the tolerance; parts near a limit pass or fail on noise alone',
--   'Gauge / fixturing variation within a trial', 'None effective — this is the Project 1 finding',
--   'Re-measure — but the spread itself is the problem',
--   9, 6, 5,
--   'Fix gauge / fixturing first; re-run Gage R&R, target <10%',
--   'Quality Engineer', 'Proposed — Project 1 action 1; highest-priority action');

-- Useful checks:
-- SELECT id, potential_failure_mode, severity, occurrence, detection, rpn
--   FROM pfmea ORDER BY rpn DESC LIMIT 5;
-- SELECT id, potential_failure_mode FROM pfmea WHERE severity >= 9 ORDER BY rpn DESC;
-- SELECT characteristic, reaction_plan FROM control_plan;
