import unittest
from backend.resolution import resolve


def turn(text, kind="speech"):
    return {"kind": kind, "text": text}


def proposal(**kw):
    return {"style": "en", "service": "income certificate", "status": "deficient", **kw}


class ResolutionTests(unittest.TestCase):
    def test_targeted_question_and_memory(self):
        h = [turn("My income certificate says address deficient.")]
        d = proposal(
            affected_field="address",
            facts=[{"turn": 1, "quote": "address deficient"}],
            question="Do the addresses in your application and document match?",
        )
        r, c = resolve(d, h)
        self.assertEqual(r["phase"], "clarify")
        self.assertEqual(c["affected_field"], "address")
        self.assertEqual(c["questions"], [d["question"]])
        self.assertIsNone(c["notice_reason"])

    def test_plan_and_obstacle_revision(self):
        h = [
            turn("My income certificate says address deficient."),
            turn("I moved recently. My document has my old address."),
        ]
        d = proposal(
            facts=[{"turn": 2, "quote": "My document has my old address."}],
            meaning="Your document has an older address; this may explain the issue.",
            steps=[
                {
                    "text": "Look for a document showing your current address.",
                    "evidence_turns": [2],
                }
            ],
            final="Check whether the application offers a correction option.",
            needs_officer=False,
        )
        r, c = resolve(d, h)
        self.assertEqual(r["phase"], "plan")
        self.assertFalse(r["card"]["needs_officer"])
        self.assertEqual(c["revision"], 1)
        h.append(turn("I have no document with my new address."))
        d = proposal(
            facts=[{"turn": 2, "quote": "My document has my old address."}],
            obstacles=[{"turn": 3, "quote": h[2]["text"]}],
            meaning="You do not have a document showing the new address.",
            steps=[
                {
                    "text": "Note the address difference and check the notice for alternative instructions.",
                    "evidence_turns": [2, 3],
                }
            ],
            final="My document has my old address. What alternatives are accepted?",
            needs_officer=True,
        )
        r, c = resolve(d, h, case=c)
        self.assertEqual(r["phase"], "clarify")
        self.assertIsNone(r["card"])
        self.assertEqual(c["actions"], [])
        r, c = resolve(d, h, case=c, force=True)
        self.assertEqual(c["revision"], 2)
        self.assertEqual(c["obstacles"][0]["turn"], 3)
        self.assertTrue(r["card"]["needs_officer"])
        self.assertNotIn("Look for a document", str(c["actions"]))

    def test_reject_invented_evidence(self):
        h = [turn("My income certificate is deficient.")]
        r, c = resolve(
            proposal(
                facts=[{"turn": 1, "quote": "wrong PIN code"}],
                notice_reason={"turn": 1, "quote": "missing document"},
                question="Do you have the notice?",
            ),
            h,
        )
        self.assertEqual(c["facts"], [])
        self.assertIsNone(c["notice_reason"])
        self.assertEqual(r["phase"], "clarify")

    def test_unsafe_steps_filtered(self):
        h = [turn("My income certificate is deficient.")]
        r, c = resolve(
            proposal(
                steps=[
                    {"text": "Pay ₹500 now", "evidence_turns": [1]},
                    {"text": "Submit within 3 days", "evidence_turns": [1]},
                    {"text": "Check your notice", "evidence_turns": [9]},
                ]
            ),
            h,
            force=True,
        )
        self.assertNotIn("₹", str(r["card"]["steps"]))
        self.assertNotIn("3 days", str(r["card"]["steps"]))

    def test_repeat_question_bounded(self):
        h = [turn("My income certificate is deficient.")]
        d = proposal(question="Do you have the full notice?")
        _, c = resolve(d, h)
        r, c = resolve(d, h + [turn("No")], case=c)
        self.assertEqual(r["phase"], "plan")

    def test_notice_only_status(self):
        h = [turn("income certificate deficient", "notice")]
        r, c = resolve(
            proposal(notice_reason={"turn": 1, "quote": "deficient"}), h, force=True
        )
        self.assertIsNone(c["notice_reason"])

    def test_short_answer_preserves_language(self):
        r, c = resolve(
            proposal(question="మీ document లో old address ఉందా?"),
            [turn("అవును")],
            previous="te-en",
        )
        self.assertEqual(r["style"], "te-en")

    def test_citizen_guess_not_official(self):
        h = [
            turn(
                "My income certificate says deficient. I think I entered the wrong PIN code."
            )
        ]
        r, c = resolve(
            proposal(
                notice_reason={
                    "turn": 1,
                    "quote": "I think I entered the wrong PIN code.",
                }
            ),
            h,
            force=True,
        )
        self.assertIsNone(c["notice_reason"])
