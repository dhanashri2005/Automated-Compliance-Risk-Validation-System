"""Compliance decision and risk scoring."""
from typing import Any
from .rules import evaluate_record

def validate_record(record: dict[str, Any]) -> dict[str, Any]:
    rule_results = evaluate_record(record)
    failed = [rule for rule in rule_results if not rule.passed]
    score = min(100, sum(rule.points for rule in failed))

    if any(not rule.passed and rule.severity == "HIGH" for rule in rule_results):
        decision = "REJECTED"
    elif failed or score >= 30:
        decision = "MANUAL_REVIEW"
    else:
        decision = "APPROVED"

    risk_level = "HIGH" if score >= 50 else "MEDIUM" if score >= 20 else "LOW"
    return {
        "record_id": str(record.get("record_id", "")).strip(),
        "decision": decision,
        "risk_score": score,
        "risk_level": risk_level,
        "exceptions": [
            {
                "rule_code": rule.code,
                "severity": rule.severity,
                "message": rule.message,
            }
            for rule in failed
        ],
        "rules_passed": len(rule_results) - len(failed),
        "rules_checked": len(rule_results),
    }
