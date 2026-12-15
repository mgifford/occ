-- Synthetic legacy schema used only for the OCC migration experiment.
-- No real patient information is present.
CREATE TABLE legacy_bp_reading (
  reading_id TEXT NOT NULL,
  patient_id TEXT NOT NULL,
  encounter_id TEXT,
  systolic REAL,
  diastolic REAL,
  units TEXT,
  position_code TEXT,
  cuff_size TEXT,
  method_code TEXT,
  observed_at TEXT,
  recorded_at TEXT,
  recorded_by TEXT,
  status TEXT,
  version INTEGER,
  replaces_reading_id TEXT,
  provenance_source TEXT,
  record_kind TEXT,
  comment TEXT,
  source_schema_version TEXT
);
