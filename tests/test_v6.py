import unittest, io, wave, os
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from main import app, SESSIONS
from backend import safeguards
from backend.engine import redact
from backend.resolution import resolve
from backend.civic_knowledge import ap_scope
from test_dual_progress import SCHOLAR_TURNS, bank_proposal
from test_resolution_progress import (
    t,
    proposal,
    MOVED,
    NO_PROOF,
    NO_AGREEMENT,
    NO_LETTER,
)


class KnowledgeTests(unittest.TestCase):
    def replay(self, turns, model):
        h = []
        s = {}
        for text in turns:
            h.append(t(text))
            r, s = resolve(model, h, case=s)
        return r, s, h

    def test_ap_address_no_invented_documents(self):
        d = proposal(
            question="",
            steps=[
                {
                    "text": "Upload a utility bill or rent agreement as accepted proof.",
                    "evidence_turns": [1],
                }
            ],
            final="Upload a utility bill.",
        )
        r, s, h = self.replay(
            [
                "My Andhra Pradesh income certificate says address deficient.",
                MOVED,
                NO_PROOF,
                NO_AGREEMENT,
                NO_LETTER,
            ],
            d,
        )
        self.assertEqual(r["phase"], "plan")
        self.assertTrue(r["card"]["needs_officer"])
        self.assertIn("field verification", " ".join(r["card"]["steps"]))
        self.assertNotIn("utility bill", str(r["card"]))
        self.assertTrue(
            any("apseva.ap.gov.in" in x["url"] for x in r["card"]["sources"])
        )

    def test_ap_address_correct_field_not_invented_edit(self):
        h = [
            t("My AP income certificate says address deficient."),
            t(
                "My application has the new address but my documents have the old address."
            ),
        ]
        old = {
            "constraints": {
                "address_difference_reported": True,
                "application_current_address_reported": True,
            }
        }
        r, _ = resolve(
            {
                "style": "en",
                "service": "income certificate",
                "status": "address deficient",
                "affected_field": "address",
                "steps": [
                    {"text": "Upload an electricity bill.", "evidence_turns": [2]}
                ],
            },
            h,
            case=old,
            force=True,
        )
        self.assertIn("Ration Card", " ".join(r["card"]["steps"]))
        self.assertNotIn("electricity bill", str(r["card"]))
        self.assertIn("not verified", " ".join(r["card"]["steps"]))

    def test_ap_bank_self_check_then_fix_then_no_repeat(self):
        r, s, h = self.replay(SCHOLAR_TURNS[:4], bank_proposal())
        self.assertIn("MyAadhaar", r["card"]["steps"][0])
        self.assertIn("అయితే", r["card"]["steps"][0])
        self.assertTrue(any("myaadhaar" in x["url"] for x in r["card"]["sources"]))
        h.append(t("NPCI mapping is missing."))
        r, s = resolve(bank_proposal(), h, case=s)
        self.assertIn("consent", r["card"]["steps"][0])
        self.assertEqual(s["bank_checks"]["bank_npci"]["value"], "missing")
        h.append(t("NPCI mapping is active."))
        r, s = resolve(bank_proposal(), h, case=s)
        self.assertNotIn("MyAadhaar", " ".join(r["card"]["steps"]))
        self.assertNotIn("consent", " ".join(r["card"]["steps"]))

    def test_fresh_correction_is_conditional(self):
        r, s, h = self.replay(
            [
                "My AP post matric scholarship says bank verification failed.",
                "My IFSC is wrong.",
            ],
            {"style": "en"},
        )
        self.assertIn("fresh Jnanabhumi", r["card"]["steps"][0])
        self.assertIn("before biometric", r["card"]["steps"][0])
        self.assertIn("already confirmed", r["card"]["steps"][0])

    def test_payment_distinct(self):
        r, s = resolve(
            {"style": "en", "question": "What is your IFSC?"},
            [t("My AP post matric scholarship payment transaction failed.")],
        )
        self.assertEqual(r["phase"], "plan")
        self.assertIn("distinct", r["card"]["meaning"])
        self.assertIn("re-uploading", r["card"]["steps"][0])
        self.assertNotIn("MyAadhaar", str(r["card"]))

    def test_other_state_not_ap(self):
        self.assertFalse(ap_scope([t("My Telangana scholarship is not from AP.")]))
        r, s = resolve(
            {"style": "en"},
            [t("My Telangana scholarship says bank verification failed.")],
            force=True,
        )
        self.assertFalse(r["card"]["sources"])
        self.assertNotIn("MyAadhaar", str(r["card"]))

    def test_masking(self):
        self.assertNotIn("1234567890123456", redact("Account 1234567890123456"))
        self.assertNotIn("876543", redact("OTP is 876543"))
        self.assertNotIn("secret", redact("password: secret"))
        self.assertEqual(redact("My PIN code is wrong."), "My PIN code is wrong.")


class SafeguardTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.sid = self.client.post("/api/session").json()["session"]
        self.count = safeguards.TOTAL
        self.paused = safeguards.BLOCKED_UNTIL
        safeguards.TOTAL = 0
        safeguards.BLOCKED_UNTIL = 0

    def tearDown(self):
        self.client.delete("/api/session/" + self.sid)
        safeguards.TOTAL = self.count
        safeguards.BLOCKED_UNTIL = self.paused

    def turn(self, text="My AP scholarship says bank verification failed."):
        return self.client.post(
            "/api/turn", json={"session": self.sid, "text": text, "kind": "text"}
        )

    def test_budget_zero_local_fallback(self):
        with patch.dict(os.environ, {"ATS_MAX_PROVIDER_CALLS": "0"}), patch(
            "main.providers.extract", AsyncMock()
        ) as model:
            r = self.turn()
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()["degraded"])
            self.assertEqual(model.await_count, 0)

    def test_no_arbitrary_tts_and_replay_cached(self):
        with patch(
            "main.providers.extract", AsyncMock(return_value={"style": "en"})
        ), patch("main.providers.speak", AsyncMock(return_value=b"audio")) as speak:
            r = self.turn().json()
            payload = {
                "session": self.sid,
                "text": "arbitrary text",
                "language_code": "en-IN",
            }
            self.assertEqual(
                self.client.post("/api/speak", json=payload).status_code, 400
            )
            payload["text"] = r["reply"]
            self.assertEqual(
                self.client.post("/api/speak", json=payload).status_code, 200
            )
            self.assertEqual(
                self.client.post("/api/speak", json=payload).status_code, 200
            )
            self.assertEqual(speak.await_count, 1)

    def test_audio_duration_and_malformed(self):
        with patch("main.providers.transcribe", AsyncMock()) as stt:
            for data in (b"RIFF" + b"0" * 44, b"0" * 960101):
                r = self.client.post("/api/transcribe/" + self.sid, content=data)
                self.assertIn(r.status_code, (400, 413))
            self.assertEqual(stt.await_count, 0)

    def test_provider_cap_counts_across_sessions(self):
        with patch.dict(os.environ, {"ATS_MAX_PROVIDER_CALLS": "1"}), patch(
            "main.providers.extract", AsyncMock(return_value={"style": "en"})
        ) as model:
            self.assertFalse(self.turn().json()["degraded"])
            other = self.client.post("/api/session").json()["session"]
            try:
                r = self.client.post(
                    "/api/turn",
                    json={
                        "session": other,
                        "text": "My AP scholarship says bank verification failed.",
                    },
                )
                self.assertTrue(r.json()["degraded"])
                self.assertEqual(model.await_count, 1)
            finally:
                self.client.delete("/api/session/" + other)

    def test_redaction_before_extraction(self):
        with patch(
            "main.providers.extract", AsyncMock(return_value={"style": "en"})
        ) as model:
            r = self.turn(
                "My AP scholarship says bank verification failed. OTP: 123456"
            )
            self.assertNotIn("123456", r.json()["safe_text"])
            self.assertNotIn("123456", str(model.call_args))


if __name__ == "__main__":
    unittest.main()
