import unittest
import io, wave
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from main import app, SESSIONS


class ApiTests(unittest.TestCase):
    def test_case_is_saved_and_reused(self):
        c = TestClient(app)
        sid = c.post("/api/session").json()["session"]
        model = AsyncMock(
            side_effect=[
                {
                    "style": "en",
                    "service": "income certificate",
                    "status": "deficient",
                    "affected_field": "address",
                    "question": "Does your address match your document?",
                },
                {
                    "style": "en",
                    "facts": [{"turn": 2, "quote": "My PIN code is wrong."}],
                    "meaning": "You reported an incorrect PIN code.",
                    "steps": [
                        {
                            "text": "Check the correct PIN code and prepare the corrected detail.",
                            "evidence_turns": [2],
                        }
                    ],
                    "needs_officer": False,
                    "final": "Check whether an edit option is available.",
                },
            ]
        )
        try:
            with patch("main.providers.extract", model):
                r = c.post(
                    "/api/turn",
                    json={
                        "session": sid,
                        "text": "My income certificate says address deficient.",
                    },
                )
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json()["phase"], "clarify")
                r = c.post(
                    "/api/turn", json={"session": sid, "text": "My PIN code is wrong."}
                )
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json()["phase"], "plan")
                self.assertEqual(model.call_args.args[2]["affected_field"], "address")
                self.assertEqual(SESSIONS[sid]["case"]["revision"], 1)
        finally:
            c.delete("/api/session/" + sid)

    def test_transcribe_has_no_confirmation(self):
        c = TestClient(app)
        sid = c.post("/api/session").json()["session"]
        try:
            with patch(
                "main.providers.transcribe",
                AsyncMock(
                    return_value={
                        "transcript": "నా application deficient",
                        "language_code": "te-IN",
                    }
                ),
            ):
                buf = io.BytesIO()
                with wave.open(buf, "wb") as w:
                    w.setparams((1, 2, 16000, 0, "NONE", ""))
                    w.writeframes(b"\0" * 320)
                r = c.post("/api/transcribe/" + sid, content=buf.getvalue())
                self.assertEqual(r.status_code, 200)
                self.assertNotIn("confirmation", r.json())
                self.assertEqual(r.json()["style"], "te-en")
        finally:
            c.delete("/api/session/" + sid)
