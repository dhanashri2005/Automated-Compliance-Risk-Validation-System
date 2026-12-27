"""Command-line entry point."""
import argparse
import csv
from collections import Counter
from pathlib import Path

from src.database import connect, save_run
from src.validator import validate_record

def load_records(path: str) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError("Input CSV must contain a header row.")
        return list(reader)

def write_report(path: str, records: list[dict], results: list[dict]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["record_id", "customer_id", "decision", "risk_score", "risk_level",
              "rules_passed", "rules_checked", "exception_codes", "exception_messages"]
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for record, result in zip(records, results):
            writer.writerow({
                "record_id": result["record_id"],
                "customer_id": record.get("customer_id", ""),
                "decision": result["decision"],
                "risk_score": result["risk_score"],
                "risk_level": result["risk_level"],
                "rules_passed": result["rules_passed"],
                "rules_checked": result["rules_checked"],
                "exception_codes": ";".join(e["rule_code"] for e in result["exceptions"]),
                "exception_messages": " | ".join(e["message"] for e in result["exceptions"]),
            })

def main() -> None:
    parser = argparse.ArgumentParser(description="Validate compliance records and generate an audit report.")
    parser.add_argument("--input", default="data/compliance_records.csv")
    parser.add_argument("--db", default="compliance.db")
    parser.add_argument("--output", default="reports/compliance_validation_report.csv")
    args = parser.parse_args()

    records = load_records(args.input)
    if not records:
        raise ValueError("No records found in input CSV.")
    results = [validate_record(record) for record in records]

    with connect(args.db) as connection:
        run_id = save_run(connection, records, results)

    write_report(args.output, records, results)
    counts = Counter(result["decision"] for result in results)
    print(f"Run ID: {run_id}")
    print(f"Loaded and validated: {len(records)}")
    for decision in ("APPROVED", "MANUAL_REVIEW", "REJECTED"):
        print(f"{decision}: {counts.get(decision, 0)}")
    print(f"CSV report: {args.output}")
    print(f"SQLite database: {args.db}")

if __name__ == "__main__":
    main()
