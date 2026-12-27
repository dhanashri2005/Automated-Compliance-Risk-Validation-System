# Automated Compliance & Risk Validation System

A Python + SQL project that validates compliance records against configurable business rules, flags exceptions, calculates a transparent risk score, and stores every validation run in SQLite for auditability.

> **Portfolio note:** The included dataset is synthetic and contains 150 records. It is intended for demonstration and does not represent real customer or regulated-industry data.

## Features

- Validates records against required-field, identity, transaction, document, and date rules.
- Assigns `LOW`, `MEDIUM`, or `HIGH` risk based on weighted rule outcomes.
- Produces a record-level decision: `APPROVED`, `MANUAL_REVIEW`, or `REJECTED`.
- Persists source records, validation results, and exception details in SQLite.
- Exports a CSV report for audit and operational review.
- Includes a reproducible sample dataset and automated tests.

## Project structure

```text
automated-compliance-risk-validation/
├── data/
│   └── compliance_records.csv
├── reports/                    # Created when the CLI runs
├── sql/
│   └── schema.sql
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── rules.py
│   └── validator.py
├── tests/
│   └── test_validator.py
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- No third-party packages required (uses Python standard library and SQLite).

## Run locally

```bash
git clone https://github.com/<your-username>/automated-compliance-risk-validation.git
cd automated-compliance-risk-validation
python main.py
```

The default run reads `data/compliance_records.csv`, creates `compliance.db`, validates all rows, and writes `reports/compliance_validation_report.csv`.

To use a different input file:

```bash
python main.py --input path/to/records.csv --db compliance.db --output reports/report.csv
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Validation rules

| Rule | Example condition | Severity |
|---|---|---|
| Required fields | Record ID, customer ID, amount, country, submission date are present | High |
| Identity verification | Identity status is `VERIFIED` | High |
| Transaction threshold | Amount does not exceed the configured limit | Medium |
| Supporting documents | Required documents are marked complete | Medium |
| Country screening | Country is not on the demonstration watchlist | High |
| Date validity | Submission date is valid and not in the future | Low |

The watchlist and transaction threshold are **illustrative configuration**, not legal or regulatory guidance. Adapt rules to the policies of the organization using the system.

## Decision logic

- `REJECTED`: at least one high-severity rule fails.
- `MANUAL_REVIEW`: no high-severity failure, but one or more medium/low rules fail, or risk score is at least 30.
- `APPROVED`: all rules pass and risk score is below 30.

Risk score is a simple, explainable weighted sum. It is not a machine-learning prediction.

## Example output

```text
Loaded 150 records
Validated: 150
Approved: <count>
Manual review: <count>
Rejected: <count>
Report: reports/compliance_validation_report.csv
Database: compliance.db
```

Exact counts depend on the supplied sample data.

## Database design

- `compliance_records`: latest source record per record ID.
- `validation_runs`: one row per execution.
- `validation_results`: decision and risk score for each record in a run.
- `validation_exceptions`: individual rule failures and their severity.

See `sql/schema.sql`.

## Example SQL queries

```sql
-- Decision summary for the latest run
SELECT decision, COUNT(*) AS records
FROM validation_results
WHERE run_id = (SELECT MAX(run_id) FROM validation_runs)
GROUP BY decision;

-- Most common exceptions
SELECT rule_code, COUNT(*) AS occurrences
FROM validation_exceptions
GROUP BY rule_code
ORDER BY occurrences DESC;

-- High-risk records
SELECT record_id, risk_score, decision
FROM validation_results
WHERE risk_level = 'HIGH'
ORDER BY risk_score DESC;
```

## Design choices and possible extensions

- Rules are separated from persistence to make policy changes easier to test.
- Every failed rule is retained as an exception for traceability.
- Each execution receives a run ID so results from different runs can be compared.
- For production use, add role-based access, encryption, policy versioning, immutable audit storage, data-retention controls, monitoring, and domain-specific legal review.
