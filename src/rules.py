"""Configurable, explainable compliance rules."""
from dataclasses import dataclass
from datetime import date
from typing import Any

@dataclass(frozen=True)
class RuleResult:
    code: str
    passed: bool
    severity: str
    message: str
    points: int

# Demonstration-only settings. Replace with organization-approved policy.
MAX_TRANSACTION_AMOUNT = 10_000
WATCHLIST_COUNTRIES = {"XY", "ZZ"}

def evaluate_record(record: dict[str, Any]) -> list[RuleResult]:
    results: list[RuleResult] = []

    required = ("record_id", "customer_id", "amount", "country", "submission_date")
    missing = [field for field in required if str(record.get(field, "")).strip() == ""]
    results.append(RuleResult(
        "REQUIRED_FIELDS", not missing, "HIGH",
        "All required fields are present." if not missing else f"Missing fields: {', '.join(missing)}.",
        50
    ))

    identity_ok = str(record.get("identity_status", "")).upper() == "VERIFIED"
    results.append(RuleResult(
        "IDENTITY_VERIFICATION", identity_ok, "HIGH",
        "Identity is verified." if identity_ok else "Identity is not verified.",
        50
    ))

    try:
        amount = float(record.get("amount", ""))
        amount_ok = 0 <= amount <= MAX_TRANSACTION_AMOUNT
    except (TypeError, ValueError):
        amount_ok = False
    results.append(RuleResult(
        "TRANSACTION_LIMIT", amount_ok, "MEDIUM",
        f"Amount is within the configured limit ({MAX_TRANSACTION_AMOUNT})." if amount_ok
        else f"Amount is invalid or exceeds the configured limit ({MAX_TRANSACTION_AMOUNT}).",
        20
    ))

    docs_ok = str(record.get("documents_complete", "")).strip().lower() in {"true", "yes", "1"}
    results.append(RuleResult(
        "DOCUMENT_COMPLETENESS", docs_ok, "MEDIUM",
        "Supporting documents are complete." if docs_ok else "Supporting documents are incomplete.",
        20
    ))

    country = str(record.get("country", "")).strip().upper()
    country_ok = bool(country) and country not in WATCHLIST_COUNTRIES
    results.append(RuleResult(
        "COUNTRY_SCREENING", country_ok, "HIGH",
        "Country passed the demonstration screening rule." if country_ok
        else "Country is missing or appears on the demonstration watchlist.",
        50
    ))

    try:
        submitted = date.fromisoformat(str(record.get("submission_date", "")))
        date_ok = submitted <= date.today()
    except (TypeError, ValueError):
        date_ok = False
    results.append(RuleResult(
        "DATE_VALIDITY", date_ok, "LOW",
        "Submission date is valid." if date_ok else "Submission date is invalid or in the future.",
        10
    ))
    return results
