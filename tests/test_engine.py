import unittest
from backend.engine import build_result, redact, style_guess


class EngineTests(unittest.TestCase):
    def test_status_only(self):
        h = [
            {
                "kind": "speech",
                "text": "My income certificate application says deficient.",
            }
        ]
        d = {
            "style": "en",
            "service": "income certificate",
            "status": "deficient",
            "reason": "missing document",
            "category": "missing",
        }
        r = build_result(d, h)
        self.assertEqual(r["phase"], "clarify")
        self.assertIn("status alone", r["reply"])
        r = build_result(d, h, force_finish=True)
        self.assertEqual(r["card"]["evidence"], "")
        self.assertNotIn("missing document", r["reply"])

    def test_mismatch(self):
        h = [
            {
                "kind": "notice",
                "text": "Residence certificate returned. The address entered in your application does not match the address on your supporting document.",
            },
            {
                "kind": "speech",
                "text": "I moved recently and my old address is on the document.",
            },
        ]
        d = {
            "style": "en",
            "service": "Residence certificate",
            "status": "returned",
            "reason": "The address entered in your application does not match the address on your supporting document.",
            "context": "I moved recently",
            "category": "mismatch",
        }
        r = build_result(d, h)
        self.assertEqual(r["phase"], "plan")
        self.assertEqual(len(r["card"]["steps"]), 4)
        self.assertIn("old address", " ".join(r["card"]["steps"]))
        self.assertIn("issuing office", " ".join(r["card"]["steps"]))

    def test_context_not_reason(self):
        h = [
            {
                "kind": "speech",
                "text": "My residence certificate is rejected. I moved recently.",
            }
        ]
        d = {
            "style": "en",
            "service": "residence certificate",
            "status": "rejected",
            "reason": "I moved recently",
            "context": "I moved recently",
            "category": "mismatch",
        }
        self.assertEqual(build_result(d, h, force_finish=True)["card"]["evidence"], "")

    def test_wrong_category(self):
        h = [{"kind": "notice", "text": "Income certificate: address deficient"}]
        d = {
            "style": "en",
            "service": "Income certificate",
            "status": "deficient",
            "reason": "address deficient",
            "category": "verification",
        }
        r = build_result(d, h, force_finish=True)
        self.assertNotIn("verification", r["card"]["meaning"])
        self.assertEqual(r["card"]["evidence"], "address deficient")

    def test_short_plan(self):
        h = [{"kind": "speech", "text": "My income certificate says deficient"}]
        r = build_result(
            {"style": "en", "service": "income certificate", "status": "deficient"},
            h,
            force_finish=True,
        )
        self.assertEqual(r["reply"], r["card"]["meaning"])

    def test_redaction(self):
        self.assertEqual(
            redact("1234 5678 9012 test@example.com"), "[redacted] [redacted]"
        )

    def test_style(self):
        self.assertEqual(style_guess("నేను apply చేశాను"), "te-en")


if __name__ == "__main__":
    unittest.main()
