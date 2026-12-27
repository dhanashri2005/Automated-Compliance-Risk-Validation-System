import unittest
from src.validator import validate_record

VALID_RECORD = {
    "record_id": "REC-TEST",
    "customer_id": "CUS-TEST",
    "amount": "250.00",
    "country": "IN",
    "identity_status": "VERIFIED",
    "documents_complete": "true",
    "submission_date": "2025-01-15",
}

class ValidatorTests(unittest.TestCase):
    def test_valid_record_is_approved(self):
        result = validate_record(VALID_RECORD)
        self.assertEqual(result["decision"], "APPROVED")
        self.assertEqual(result["risk_score"], 0)
        self.assertEqual(result["exceptions"], [])

    def test_unverified_identity_is_rejected(self):
        record = {**VALID_RECORD, "identity_status": "PENDING"}
        result = validate_record(record)
        self.assertEqual(result["decision"], "REJECTED")
        self.assertIn("IDENTITY_VERIFICATION", [e["rule_code"] for e in result["exceptions"]])

    def test_incomplete_documents_require_review(self):
        record = {**VALID_RECORD, "documents_complete": "false"}
        result = validate_record(record)
        self.assertEqual(result["decision"], "MANUAL_REVIEW")

    def test_watchlist_country_is_rejected(self):
        record = {**VALID_RECORD, "country": "XY"}
        result = validate_record(record)
        self.assertEqual(result["decision"], "REJECTED")

    def test_missing_required_field_is_rejected(self):
        record = {**VALID_RECORD, "customer_id": ""}
        result = validate_record(record)
        self.assertEqual(result["decision"], "REJECTED")

if __name__ == "__main__":
    unittest.main()
