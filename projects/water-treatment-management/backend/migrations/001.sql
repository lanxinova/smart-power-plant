CREATE TABLE water_lines (
 line_id VARCHAR(40) PRIMARY KEY,
 name TEXT NOT NULL,
 topology_json TEXT NOT NULL,
 baseline_json TEXT NOT NULL,
 tariff_json TEXT NOT NULL,
 created_by TEXT NOT NULL,
 created_at TEXT NOT NULL
);
CREATE TABLE water_shifts (
 shift_id VARCHAR(60) PRIMARY KEY,
 line_id VARCHAR(40) REFERENCES water_lines(line_id) NOT NULL,
 device VARCHAR(40) NOT NULL,
 status VARCHAR(20) NOT NULL,
 condition VARCHAR(40) NOT NULL,
 started_at TEXT NOT NULL,
 ended_at TEXT NOT NULL,
 start_epoch BIGINT NOT NULL,
 end_epoch BIGINT NOT NULL,
 payload_json TEXT NOT NULL,
 metrics_json TEXT NOT NULL,
 actor TEXT NOT NULL,
 created_at TEXT NOT NULL
);
CREATE TABLE water_anomalies (
 shift_id VARCHAR(60) PRIMARY KEY REFERENCES water_shifts(shift_id),
 line_id VARCHAR(40) REFERENCES water_lines(line_id) NOT NULL,
 severity VARCHAR(16) NOT NULL,
 status VARCHAR(20) NOT NULL,
 revision INTEGER NOT NULL,
 triggers_json TEXT NOT NULL,
 history_json TEXT NOT NULL,
 updated_at TEXT NOT NULL
);
CREATE TABLE water_audit (
 id VARCHAR(36) PRIMARY KEY,
 occurred_at TEXT NOT NULL,
 actor TEXT NOT NULL,
 action TEXT NOT NULL,
 subject TEXT NOT NULL
);
