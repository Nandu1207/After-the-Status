"""Offline regressions from the V5 browser failure (simulated model responses)."""

import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from main import app, SESSIONS
from backend.resolution import resolve
from backend.workflow_guard import constraints, blocked, exhausted_address_options


def t(text):
    return {"kind": "speech", "text": text}


FIRST = "నేను income certificate-కి apply చేశాను, but నాకు response-లో address deficient అని చూపిస్తుంది. ఇప్పుడు నేను ఏం చేయాలి?"
MOVED = "నేను application-లో కొత్త address ఇచ్చాను కానీ documents-లో పాత address ఉంది. నేను recent-గా house shift అయ్యాను."
NO_PROOF = "నేను already 2 addresses check చేశాను. 2 different-గా ఉన్నాయి. కానీ నాకు కొత్త address-కి సంబంధించిన documents ఏమీ లేవు."
NO_AGREEMENT = "లేదు నా దగ్గర ఏమీ లేవు. కొత్త address-కి సంబంధించిన documents ఏమీ లేవు. మా rent owner, మా house owner కూడా documents, rent agreement document ఇవ్వడానికి ఒప్పుకోవట్లేదు."
NO_LETTER = "లేదు, మా house owner ఏమీ ఇవ్వడానికి ఒప్పుకోవట్లేదు. నాకు ఇంకేదైనా option ఉందా చెప్పండి."
RENTED = "Rented house-లోనే ఉంటున్నా."
STALE = [
    "portal లో మీ application status ఓపెన్ చేసి, ప్రస్తుతం అక్కడ ఏ address కనిపిస్తుందో ఒకసారి చెక్ చేయండి.",
    "మీ దగ్గర ఉన్న పాత address documents ని application లో ఇచ్చిన కొత్త address తో పోల్చి చూడండి, అవి నిజంగా వేరుగా ఉన్నాయో లేదో తెలుసుకోండి.",
]


def proposal(**overrides):
    d = {
        "style": "te-en",
        "service": "income certificate",
        "status": "deficient",
        "affected_field": "address",
        "facts": [{"turn": 2, "quote": MOVED}],
        "meaning": "Address mismatch ఒక possible reason.",
        "possible_cause": "Address mismatch ఒక possible reason.",
        "steps": [{"text": s, "evidence_turns": [2]} for s in STALE],
        "final": STALE[-1],
        "needs_officer": False,
    }
    d.update(overrides)
    return d


class ProgressTests(unittest.TestCase):
    def test_exact_live_failure_through_api(self):
        # Provider deliberately forgets all newer obstacles and proposes stale steps.
        responses = [
            proposal(facts=[], question="మీ application address లో ఏ detail missing?"),
            proposal(),
            proposal(
                question="కొత్త address కి సంబంధించిన ఏదైనా document మీ దగ్గర ఉందా?"
            ),
            proposal(
                question="Rental agreement కాకుండా confirmation letter ఇవ్వడానికి owner ఒప్పుకుంటారా?"
            ),
            proposal(question="మీరు సొంత ఇంట్లో ఉంటున్నారా, rented house లోనా?"),
            proposal(),
        ]
        c = TestClient(app)
        sid = c.post("/api/session").json()["session"]
        try:
            with patch(
                "main.providers.extract", AsyncMock(side_effect=responses)
            ) as mocked:
                results = []
                for text in (FIRST, MOVED, NO_PROOF, NO_AGREEMENT, NO_LETTER, RENTED):
                    r = c.post("/api/turn", json={"session": sid, "text": text})
                    self.assertEqual(r.status_code, 200, r.text)
                    results.append(r.json())
                self.assertEqual(results[1]["phase"], "plan")
                self.assertTrue(
                    all(s not in results[1]["card"]["steps"] for s in STALE)
                )
                self.assertNotIn("document మీ దగ్గర ఉందా", results[2]["reply"])
                self.assertEqual(results[3]["phase"], "clarify")
                self.assertIn("confirmation letter", results[3]["reply"])
                for r in results[4:]:
                    self.assertEqual(r["phase"], "plan")
                    self.assertTrue(r["card"]["needs_officer"])
                    self.assertIn("confirmation letter", r["card"]["officer"])
                    self.assertIn("verification", r["card"]["officer"])
                    self.assertTrue(all(s not in str(r["card"]) for s in STALE))
                    self.assertNotIn("పోల్చి చూడండి", r["reply"])
                state = SESSIONS[sid]["case"]
                self.assertTrue(exhausted_address_options(state["constraints"]))
                self.assertEqual(
                    state["constraint_evidence"]["owner_confirmation_unavailable"][
                        "turn"
                    ],
                    5,
                )
                self.assertEqual(
                    state["constraint_evidence"]["new_address_proof_unavailable"][
                        "turn"
                    ],
                    3,
                )
                self.assertTrue(
                    mocked.call_args.args[2]["constraints"][
                        "owner_confirmation_unavailable"
                    ]
                )
        finally:
            c.delete("/api/session/" + sid)

    def test_stale_advice_paraphrases(self):
        guard = {"address_comparison_complete": True}
        for text in STALE + [
            "Compare your application address with your old document.",
            "Check whether the addresses are different.",
            "आवेदन और दस्तावेज़ में पता मिलाएँ।",
        ]:
            self.assertTrue(blocked(text, guard), text)
        self.assertFalse(
            blocked(
                "Ask the issuing office which alternative address verification is accepted.",
                guard,
            )
        )
        self.assertFalse(
            blocked(
                "Check the notice for the stated address correction instructions.",
                guard,
            )
        )

    def test_housing_answer_not_repeated(self):
        h = [t(FIRST), t(MOVED), t(RENTED)]
        _, state = resolve(proposal(), h[:2], force=True)
        r, state = resolve(
            proposal(question="మీరు సొంత ఇంట్లో ఉంటున్నారా, rented house లోనా?"),
            h,
            case=state,
        )
        self.assertTrue(state["constraints"]["housing_reported"])
        self.assertEqual(r["phase"], "plan")

    def test_reopen_after_actual_new_proof(self):
        old = {
            "constraints": {
                "address_difference_reported": True,
                "new_address_proof_unavailable": True,
                "rent_agreement_unavailable": True,
                "owner_confirmation_unavailable": True,
            }
        }
        s = constraints([t("I now have a document showing my current address.")], old)
        self.assertFalse(exhausted_address_options(s))
        self.assertTrue(s["owner_confirmation_unavailable"])

    def test_non_address_case_not_forced_into_address_handoff(self):
        h = [t("My scholarship is rejected."), t("I entered the wrong course year.")]
        r, state = resolve(
            {
                "style": "en",
                "service": "scholarship",
                "status": "rejected",
                "affected_field": "course year",
                "facts": [{"turn": 2, "quote": h[1]["text"]}],
                "steps": [
                    {
                        "text": "Check whether course year correction is available.",
                        "evidence_turns": [2],
                    }
                ],
            },
            h,
            force=True,
        )
        self.assertIn("course year", r["card"]["steps"][0])
        self.assertFalse(exhausted_address_options(state["constraints"]))

    def test_owner_agreement_is_not_confirmation_refusal(self):
        s = constraints([t("My owner will not give a rental agreement.")], {})
        self.assertTrue(s["rent_agreement_unavailable"])
        self.assertFalse(s.get("owner_confirmation_unavailable", False))


if __name__ == "__main__":
    unittest.main()
