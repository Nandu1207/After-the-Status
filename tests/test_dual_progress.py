"""Regression replays of both civic cases; all provider outputs are mocked."""

import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from main import app, SESSIONS
from backend.resolution import resolve
from backend.workflow_guard import constraints, exhausted_address_options
from backend.bank_progress import progress
from test_resolution_progress import (
    FIRST,
    MOVED,
    NO_PROOF,
    NO_AGREEMENT,
    NO_LETTER,
    STALE,
    proposal,
    t,
)

SCHOLAR_TURNS = [
    "నేను scholarship-కి apply చేశాను. But నాకు bank verification failed అని చెప్పి చూపిస్తుంది. ఇప్పుడు నేను ఏం చేయాలి?",
    "నేను ఆంధ్రప్రదేశ్ లో Post Matric Scholarship-కి apply చేశాను. Bank account verification failure అని మాత్రమే చూపిస్తుంది. ఇంకేం లేదు.",
    "అవును నేను check చేశాను. bank account-లో ఉన్న పేరు, అసలు passbook-లో ఉన్న పేరు రెండూ same-ఏ ఉన్నాయి. bank account కూడా active-గానే ఉన్నది.",
    "IFSC code కూడా correct-గానే ఉన్నది. నేను అన్ని bank details check చేశాను. portal-లో మాత్రమే verification failed అని చూపిస్తుంది. ఇంకో reason ఇవ్వలేదు.",
    "NPCI mapping అంటే ఏంటో నాకు తెలియదు. Bank-లో కూడా నేనేం check చేయించలేదు. ఇప్పుడు నేనేం చేయాలి?",
]


def bank_proposal(**kw):
    d = {
        "style": "te-en",
        "service": "scholarship",
        "status": "bank verification failed",
        "question": "మీ బ్యాంక్ బ్రాంచ్‌కి వెళ్లి NPCI మ్యాపింగ్ యాక్టివ్‌గా ఉందో లేదో చెక్ చేయించారా?",
        "steps": [
            {"text": "Check your bank account details again.", "evidence_turns": [1]}
        ],
        "final": "Bank account verification must be completed.",
        "needs_officer": False,
    }
    d.update(kw)
    return d


class DualProgressTests(unittest.TestCase):
    def test_both_cases_in_separate_api_sessions(self):
        client = TestClient(app)
        a = client.post("/api/session").json()["session"]
        b = client.post("/api/session").json()["session"]
        try:
            with patch(
                "main.providers.extract", AsyncMock(return_value=bank_proposal())
            ):
                bank = []
                for text in SCHOLAR_TURNS:
                    response = client.post(
                        "/api/turn", json={"session": b, "text": text}
                    )
                    self.assertEqual(response.status_code, 200, response.text)
                    bank.append(response.json())
                self.assertEqual(
                    [r["phase"] for r in bank],
                    ["clarify", "clarify", "clarify", "plan", "plan"],
                )
                self.assertIn("name", bank[1]["reply"])
                self.assertIn("IFSC", bank[2]["reply"])
                self.assertIn("NPCI mapping అంటే", bank[-1]["reply"])
                self.assertIn("MyAadhaar", bank[-1]["reply"])
                self.assertNotIn("చేయించారా?", bank[-1]["reply"])
                self.assertTrue(bank[-1]["card"]["needs_officer"])
                self.assertEqual(bank[-1]["card"]["unknown"], "")
                self.assertIn("వర్తిస్తుందో", bank[-1]["card"]["meaning"])
                self.assertIn("IFSC", bank[3]["card"]["meaning"])
                checks = SESSIONS[b]["case"]["bank_checks"]
                self.assertEqual(
                    [
                        checks[k]["value"]
                        for k in ("bank_name", "bank_active", "bank_ifsc")
                    ],
                    ["confirmed"] * 3,
                )
                self.assertEqual(checks["bank_npci"]["value"], "unknown")
            # The address case still passes even with stale or irrelevant model proposals.
            responses = [
                proposal(facts=[], question="మీ address proof లో ఉన్న address ఏంటి?"),
                proposal(),
                proposal(question="కొత్త address proof ఉందా?"),
                proposal(question="మీరు సొంత ఇంట్లో ఉంటున్నారా, rented house లోనా?"),
                proposal(question="మీరు addresses compare చేశారా?"),
            ]
            with patch("main.providers.extract", AsyncMock(side_effect=responses)):
                address = []
                for text in (FIRST, MOVED, NO_PROOF, NO_AGREEMENT, NO_LETTER):
                    response = client.post(
                        "/api/turn", json={"session": a, "text": text}
                    )
                    self.assertEqual(response.status_code, 200, response.text)
                    address.append(response.json())
                self.assertNotIn("ఏంటి?", address[0]["reply"])
                self.assertIn("confirmation letter", address[3]["reply"])
                self.assertEqual(address[-1]["phase"], "plan")
                self.assertTrue(address[-1]["card"]["needs_officer"])
                self.assertIn("verification", address[-1]["card"]["officer"])
                self.assertTrue(all(s not in str(address[-1]["card"]) for s in STALE))
                self.assertTrue(
                    exhausted_address_options(SESSIONS[a]["case"]["constraints"])
                )
                self.assertNotIn("bank_checks", SESSIONS[a]["case"])
                self.assertFalse(
                    exhausted_address_options(SESSIONS[b]["case"]["constraints"])
                )
        finally:
            client.delete("/api/session/" + a)
            client.delete("/api/session/" + b)

    def test_bank_reason_only_is_not_diagnosis(self):
        h = [t(SCHOLAR_TURNS[0])]
        r, state = resolve(
            bank_proposal(
                question="",
                notice_reason={"turn": 1, "quote": "bank verification failed"},
            ),
            h,
        )
        self.assertEqual(r["phase"], "clarify")
        self.assertIsNone(state["notice_reason"])
        self.assertIn("reason", r["reply"])

    def test_english_short_answers_progress_once(self):
        h = []
        state = {}
        model = {"style": "en", "question": "What is your account number?"}
        for text, expected in [
            (
                "My scholarship says bank account verification failed.",
                "specific reason",
            ),
            ("No.", "name"),
            ("Yes.", "active"),
            ("Yes.", "IFSC"),
        ]:
            h.append(t(text))
            r, state = resolve(model, h, case=state)
            self.assertEqual(r["phase"], "clarify")
            self.assertIn(expected, r["reply"])
        h.append(t("Yes."))
        r, state = resolve(model, h, case=state)
        self.assertEqual(r["phase"], "plan")
        self.assertIn("NPCI", r["card"]["meaning"])
        self.assertTrue(r["card"]["needs_officer"])
        h.append(t("What is NPCI mapping? I do not know."))
        r, state = resolve(model, h, case=state)
        self.assertEqual(r["phase"], "plan")
        self.assertIn("route certain government payments", r["reply"])
        self.assertIn("may not apply", r["reply"])

    def test_no_false_confirmation_from_negative(self):
        h = [t("The account is not active. IFSC is wrong. The name does not match.")]
        s = progress(h, {})
        self.assertEqual(
            [s[k]["value"] for k in ("bank_name", "bank_active", "bank_ifsc")],
            ["not_confirmed"] * 3,
        )

    def test_bank_force_gives_safe_plan_without_claiming_checks(self):
        r, state = resolve(bank_proposal(), [t(SCHOLAR_TURNS[0])], force=True)
        self.assertEqual(r["phase"], "plan")
        self.assertNotIn("ఇప్పటికే check", r["card"]["meaning"])
        self.assertTrue(r["card"]["needs_officer"])
        self.assertEqual(state["bank_checks"], {})

    def test_owner_total_refusal_vs_single_agreement(self):
        single = constraints([t("My landlord will not give a rental agreement.")], {})
        self.assertFalse(single.get("owner_confirmation_unavailable", False))
        both = constraints([t("My owner refuses to give anything.")], {})
        self.assertTrue(both["rent_agreement_unavailable"])
        self.assertTrue(both["owner_confirmation_unavailable"])

    def test_address_handoff_stays_unconfirmed_even_if_model_overstates(self):
        h = [t(FIRST), t(MOVED), t(NO_PROOF), t(NO_AGREEMENT), t(NO_LETTER)]
        old = {
            "constraints": {
                "address_difference_reported": True,
                "application_current_address_reported": True,
                "new_address_proof_unavailable": True,
                "rent_agreement_unavailable": True,
                "owner_confirmation_unavailable": True,
            }
        }
        r, state = resolve(
            proposal(
                meaning="The government confirmed your address is wrong.",
                possible_cause="Confirmed mismatch.",
            ),
            h,
            case=old,
        )
        self.assertEqual(r["phase"], "plan")
        self.assertNotIn("Confirmed mismatch", r["card"]["meaning"])
        self.assertIn("confirm కాలేదు", r["card"]["meaning"])
        self.assertTrue(r["card"]["needs_officer"])
        self.assertIsNone(state["notice_reason"])


if __name__ == "__main__":
    unittest.main()
