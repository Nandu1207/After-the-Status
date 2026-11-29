import unittest
from backend.resolution import resolve
from backend.workflow_guard import unverified_document, blocked


def t(text):
    return {"kind": "speech", "text": text}


def model(**kwargs):
    return {
        "style": "en",
        "service": "income certificate",
        "status": "deficient",
        "affected_field": "address",
        **kwargs,
    }


class ContinuityTests(unittest.TestCase):
    def test_owner_refusal_continues_existing_plan(self):
        h = [
            t("My income certificate says address deficient."),
            t("My application has my new address but my document has my old address."),
            t("I have no document with my new address."),
        ]
        d = model(
            facts=[{"turn": 2, "quote": h[1]["text"]}],
            possible_cause="The address difference may explain the deficiency.",
            steps=[
                {
                    "text": "Check whether a genuine current record can be obtained.",
                    "evidence_turns": [2, 3],
                }
            ],
            needs_officer=True,
        )
        _, c = resolve(d, h[:2], force=True)
        first, c = resolve(d, h, case=c, force=True)
        self.assertEqual(first["phase"], "plan")
        h.append(t("My house owner will not give a rental agreement."))
        d.update(
            steps=[
                {"text": "Get a letter from the ward member.", "evidence_turns": [4]}
            ]
        )
        r, c = resolve(d, h, case=c)
        self.assertEqual(r["phase"], "clarify")
        self.assertIn("separate", r["reply"])
        self.assertEqual(c["plan_snapshot"]["steps"], first["card"]["steps"])
        h.append(t("No."))
        d.update(question="", final="Get a letter from the Panchayat Secretary.")
        r, c = resolve(d, h, case=c)
        self.assertEqual(r["phase"], "plan")
        self.assertEqual(c["revision"], 3)
        self.assertTrue(c["constraints"]["owner_confirmation_unavailable"])
        self.assertNotIn("ward member", str(r["card"]))
        self.assertNotIn("Panchayat Secretary", str(r["card"]))
        self.assertNotEqual(r["reply"], r["card"]["meaning"])
        self.assertTrue(r["card"]["needs_officer"])

    def test_changed_steps_not_original_diagnosis(self):
        h = [
            t("My scholarship application is rejected."),
            t("I entered the wrong course year."),
        ]
        d = {
            "style": "en",
            "service": "scholarship",
            "status": "rejected",
            "facts": [{"turn": 2, "quote": h[1]["text"]}],
            "meaning": "The incorrect year may be relevant.",
            "steps": [{"text": "Check your course year.", "evidence_turns": [2]}],
            "final": "Check whether correction is available.",
        }
        _, c = resolve(d, h, force=True)
        h.append(t("I checked the correct year and cannot edit."))
        d["steps"] = [
            {
                "text": "Ask whether the scholarship application can be corrected after submission.",
                "evidence_turns": [3],
            }
        ]
        r, c = resolve(d, h, case=c, force=True)
        self.assertEqual(r["reply"], d["steps"][0]["text"])
        self.assertNotEqual(r["reply"], r["card"]["meaning"])

    def test_document_guard(self):
        self.assertTrue(
            unverified_document(
                "మీ area వార్డ్ మెంబర్ లేదా పంచాయితీ secretary దగ్గర నుంచి address letter తీసుకోండి."
            )
        )
        self.assertTrue(
            blocked("Get a rental agreement.", {"rent_agreement_unavailable": True})
        )
        self.assertFalse(blocked("Check the correct course year.", {}))
