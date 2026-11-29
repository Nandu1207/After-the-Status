"""Adversarial variations of both flows; no network/provider credentials needed."""

import unittest
from backend.resolution import resolve
from backend.workflow_guard import constraints, exhausted_address_options
from backend.bank_progress import progress
from test_resolution_progress import (
    t,
    FIRST,
    MOVED,
    NO_PROOF,
    NO_AGREEMENT,
    NO_LETTER,
    STALE,
    proposal,
)
from test_dual_progress import SCHOLAR_TURNS, bank_proposal


class IndependentAudit(unittest.TestCase):
    def test_short_address_answer_records_completed_comparison(self):
        state = {
            "last_question": "మీ application లో address, documents లో address ఒకటేనా?"
        }
        guard = constraints([t("లేదు.")], state)
        self.assertTrue(guard["address_difference_reported"])
        self.assertTrue(guard["address_comparison_complete"])
        guard = constraints([t("అవును.")], state)
        self.assertTrue(guard["addresses_match_reported"])
        self.assertFalse(guard.get("address_difference_reported", False))

    def test_short_english_different_question(self):
        guard = constraints(
            [t("Yes.")],
            {
                "last_question": "Do the addresses in your application and documents differ?"
            },
        )
        self.assertTrue(guard["address_difference_reported"])

    def test_address_fact_and_followup_question_in_same_turn(self):
        guard = constraints([t("My addresses are different. What should I do?")], {})
        self.assertTrue(guard["address_difference_reported"])

    def test_address_correction_clears_mismatch(self):
        guard = constraints(
            [t("Actually both addresses match.")],
            {
                "constraints": {
                    "address_difference_reported": True,
                    "application_current_address_reported": True,
                    "address_comparison_complete": True,
                }
            },
        )
        self.assertFalse(guard.get("address_difference_reported", False))
        self.assertTrue(guard["addresses_match_reported"])

    def test_owner_uncertainty_not_refusal(self):
        guard = constraints(
            [t("I do not know.")],
            {"last_question": "Would your owner provide a confirmation letter?"},
        )
        self.assertFalse(guard.get("owner_confirmation_unavailable", False))

    def test_short_owner_yes_specific_handoff(self):
        old = {
            "constraints": {
                "address_difference_reported": True,
                "address_comparison_complete": True,
                "new_address_proof_unavailable": True,
                "rent_agreement_unavailable": True,
            },
            "last_question": "Rental agreement కాకుండా confirmation letter ఇవ్వడానికి owner ఒప్పుకుంటారా?",
            "question_topics": ["owner_confirmation"],
            "phase": "clarify",
        }
        h = [t(FIRST), t(MOVED), t(NO_PROOF), t(NO_AGREEMENT), t("అవును.")]
        r, state = resolve(
            proposal(
                question="Rental agreement కాకుండా confirmation letter ఇవ్వడానికి owner ఒప్పుకుంటారా?"
            ),
            h,
            previous="te-en",
            case=old,
        )
        self.assertEqual(r["phase"], "plan")
        self.assertTrue(state["constraints"]["owner_confirmation_available"])
        self.assertIn("accept", r["card"]["steps"][0])
        self.assertIn("letter", r["card"]["officer"])

    def test_mixed_bank_checks_not_all_negative(self):
        checks = progress(
            [t("My name matches and account is not active. IFSC is correct.")], {}
        )
        self.assertEqual(checks["bank_name"]["value"], "confirmed")
        self.assertEqual(checks["bank_active"]["value"], "not_confirmed")
        self.assertEqual(checks["bank_ifsc"]["value"], "confirmed")

    def test_npci_active_not_account_active(self):
        checks = progress(
            [t("NPCI mapping is active.")],
            {"bank_checks": {"bank_active": {"value": "not_confirmed", "turn": 1}}},
        )
        self.assertEqual(checks["bank_active"]["value"], "not_confirmed")
        self.assertEqual(checks["bank_npci"]["value"], "confirmed")

    def test_bank_unknown_short_answer(self):
        checks = progress(
            [t("I do not know.")], {"last_question": "Does the IFSC match?"}
        )
        self.assertEqual(checks["bank_ifsc"]["value"], "unknown")

    def test_bank_completed_mapping_not_recommended_again(self):
        h = []
        state = {}
        for text in SCHOLAR_TURNS[:4] + ["NPCI mapping కూడా active గా ఉంది."]:
            h.append(t(text))
            r, state = resolve(bank_proposal(), h, case=state)
        self.assertEqual(r["phase"], "plan")
        self.assertEqual(state["bank_checks"]["bank_npci"]["value"], "confirmed")
        self.assertEqual(len(r["card"]["steps"]), 1)
        self.assertIn("already check", r["card"]["officer"])
        self.assertIn("IFSC", r["card"]["officer"])
        self.assertIn("active అని", r["card"]["meaning"])

    def test_address_replay_final_handoff_not_old_advice(self):
        h = []
        state = {}
        for text in (FIRST, MOVED, NO_PROOF, NO_AGREEMENT, NO_LETTER):
            h.append(t(text))
            r, state = resolve(
                proposal(question="మీ address proof లో ఉన్న address ఏంటి?"),
                h,
                case=state,
            )
        self.assertEqual(r["phase"], "plan")
        self.assertTrue(exhausted_address_options(state["constraints"]))
        self.assertTrue(r["card"]["needs_officer"])
        self.assertIn("issuing office", r["card"]["steps"][0])
        self.assertNotIn("పోల్చి", r["reply"])

    def test_bank_replay_explains_not_repeats_and_preserves_checks(self):
        h = []
        state = {}
        for text in SCHOLAR_TURNS:
            h.append(t(text))
            r, state = resolve(bank_proposal(), h, case=state)
        self.assertEqual(r["phase"], "plan")
        self.assertIn("NPCI mapping అంటే", r["reply"])
        self.assertIn("MyAadhaar", r["reply"])
        self.assertIn("already check", r["card"]["officer"])
        self.assertNotIn("చేయించారా?", r["reply"])

    def test_address_direction_not_reversed(self):
        guard = constraints(
            [
                t(
                    "My application has my old address but my document has my new address."
                )
            ],
            {},
        )
        self.assertTrue(guard["address_difference_reported"])
        self.assertFalse(guard.get("application_current_address_reported", False))

    def test_uncertain_address_not_confirmed(self):
        guard = constraints(
            [t("I do not know whether the addresses are different.")], {}
        )
        self.assertFalse(guard.get("address_difference_reported", False))
