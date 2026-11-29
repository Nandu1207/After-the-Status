import unittest
from backend.resolution import resolve
from backend.workflow_guard import blocked, constraints


def t(text):
    return {"kind": "speech", "text": text}


class LiveRegression(unittest.TestCase):
    def test_telugu_repeated_notice_and_obstacle(self):
        h = [
            t(
                "నేను income certificate కి apply చేశాను. status deficient అని చూపిస్తుంది."
            )
        ]
        d = {
            "style": "te-en",
            "service": "income certificate",
            "status": "deficient",
            "question": "పోర్టల్‌లో ఏదైనా నిర్దిష్ట కారణం లేదా రిమార్క్ కనిపిస్తుందా?",
        }
        r, c = resolve(d, h)
        h.append(
            t(
                "అవును, address deficient అని చూపిస్తుంది. కానీ ఎందుకు అలా వచ్చిందో నాకు తెలియదు."
            )
        )
        d.update(
            affected_field="address",
            question="పోర్టల్‌లో address deficient దగ్గర ఏదైనా రిమార్క్ ఉందా?",
        )
        r, c = resolve(d, h, case=c)
        self.assertIn("documents", r["reply"])
        self.assertNotIn("రిమార్క్", r["reply"])
        h.append(t("లేదు, address insufficient అని మాత్రమే ఉంది, ఇంకేం చూపించలేదు."))
        d["question"] = "పోర్టల్‌లో నిర్దిష్ట కారణం కనిపిస్తుందా?"
        r, c = resolve(d, h, case=c)
        self.assertTrue(c["constraints"]["notice_unavailable"])
        self.assertNotIn("పోర్టల్", r["reply"])
        h.append(
            t(
                "నేను recently house shift అయ్యాను. Application లో new address ఇచ్చాను, కానీ నా documents లో old address ఉంది."
            )
        )
        steps = [
            "పోర్టల్‌లో రిమార్క్ ఉందేమో చూడండి.",
            "కొత్త address proof (rent agreement) అప్లోడ్ చేయండి.",
            "application లో address details update చేయండి.",
        ]
        d.update(
            question="",
            meaning="మీ address details వేరు.",
            steps=[{"text": x, "evidence_turns": [4]} for x in steps],
            final=steps[-1],
        )
        r, c = resolve(d, h, case=c, force=True)
        self.assertNotIn(steps[0], r["card"]["steps"])
        self.assertNotIn(steps[2], r["card"]["steps"])
        h.append(
            t(
                "కానీ నా దగ్గర new address ఉన్న documents ఏవీ లేవు. Rent agreement కూడా లేదు."
            )
        )
        r, c = resolve(d, h, case=c)
        self.assertEqual(r["phase"], "clarify")
        self.assertIsNone(r["card"])
        self.assertEqual(c["actions"], [])
        self.assertTrue(c["constraints"]["new_address_proof_unavailable"])
        r, c = resolve(d, h, case=c, force=True)
        self.assertTrue(r["card"]["needs_officer"])
        self.assertTrue(all(x not in r["card"]["steps"] for x in steps))
        self.assertNotEqual(r["card"]["officer"], steps[-1])

    def test_new_proof_supersedes_obstacle(self):
        old = {"constraints": {"new_address_proof_unavailable": True}}
        self.assertFalse(
            constraints([t("I now have a document with my current address.")], old).get(
                "new_address_proof_unavailable", False
            )
        )

    def test_no_unavailable_proof_in_final(self):
        self.assertTrue(
            blocked("Upload your rent agreement.", {"rent_agreement_unavailable": True})
        )
