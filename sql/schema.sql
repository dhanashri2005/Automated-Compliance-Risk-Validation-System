PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS compliance_records (
    record_id TEXT PRIMARY KEY,
    customer_id TEXT,
    amount TEXT,
    country TEXT,
    identity_status TEXT,
    documents_complete TEXT,
    submission_date TEXT
);

CREATE TABLE IF NOT EXISTS validation_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    executed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS validation_results (
    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    record_id TEXT NOT NULL,
    decision TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    rules_passed INTEGER NOT NULL,
    rules_checked INTEGER NOT NULL,
    FOREIGN KEY(run_id) REFERENCES validation_runs(run_id),
    FOREIGN KEY(record_id) REFERENCES compliance_records(record_id)
);

CREATE TABLE IF NOT EXISTS validation_exceptions (
    exception_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    record_id TEXT NOT NULL,
    rule_code TEXT NOT NULL,
    severity TEXT NOT NULL,
    message TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES validation_runs(run_id),
    FOREIGN KEY(record_id) REFERENCES compliance_records(record_id)
);

CREATE INDEX IF NOT EXISTS idx_results_run_decision
ON validation_results(run_id, decision);
CREATE INDEX IF NOT EXISTS idx_exceptions_rule
ON validation_exceptions(rule_code);
