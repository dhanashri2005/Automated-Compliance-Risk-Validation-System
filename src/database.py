"""SQLite persistence layer for records and auditable validation runs."""
import sqlite3
from pathlib import Path
from typing import Any

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"

def connect(db_path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    return connection

def save_run(connection: sqlite3.Connection, records: list[dict[str, Any]],
             results: list[dict[str, Any]]) -> int:
    cursor = connection.cursor()
    cursor.execute("INSERT INTO validation_runs DEFAULT VALUES")
    run_id = int(cursor.lastrowid)

    for record, result in zip(records, results):
        cursor.execute("""
            INSERT INTO compliance_records
            (record_id, customer_id, amount, country, identity_status,
             documents_complete, submission_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(record_id) DO UPDATE SET
              customer_id=excluded.customer_id, amount=excluded.amount,
              country=excluded.country, identity_status=excluded.identity_status,
              documents_complete=excluded.documents_complete,
              submission_date=excluded.submission_date
        """, (
            str(record.get("record_id", "")), str(record.get("customer_id", "")),
            str(record.get("amount", "")), str(record.get("country", "")),
            str(record.get("identity_status", "")), str(record.get("documents_complete", "")),
            str(record.get("submission_date", "")),
        ))
        cursor.execute("""
            INSERT INTO validation_results
            (run_id, record_id, decision, risk_score, risk_level, rules_passed, rules_checked)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (run_id, result["record_id"], result["decision"], result["risk_score"],
              result["risk_level"], result["rules_passed"], result["rules_checked"]))
        for exception in result["exceptions"]:
            cursor.execute("""
                INSERT INTO validation_exceptions
                (run_id, record_id, rule_code, severity, message)
                VALUES (?, ?, ?, ?, ?)
            """, (run_id, result["record_id"], exception["rule_code"],
                  exception["severity"], exception["message"]))
    connection.commit()
    return run_id
