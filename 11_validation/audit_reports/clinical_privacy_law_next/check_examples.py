#!/usr/bin/env python3
"""Deterministically route synthetic privacy cases to separate evidence reviews."""
import unittest


def review_route(record):
    hgr = record.get("hgr_scope")
    privacy = record.get("personal_information")
    region = record.get("applicable_region_resolved")
    action = record.get("action")
    triggers = []

    if region is not True:
        triggers.append("verify_jurisdiction")
    if hgr is True:
        triggers.append("hgr_activity_review")
        if record.get("foreign_recipient") is True:
            triggers.append("hgr_foreign_provision_review")
        if record.get("changed_recipient_or_use") is True:
            triggers.append("reassess_activity_scope")
    elif hgr is not False:
        triggers.append("hgr_scope_unknown")

    if privacy is True or record.get("reversibly_deidentified") is True:
        triggers.append("personal_information_review")
        if record.get("health_information") is True:
            triggers.append("sensitive_health_review")
        if record.get("cross_border_flow") is True:
            triggers.append("privacy_transfer_review")
    elif record.get("anonymity_claim") and not record.get("anonymity_evidence"):
        triggers.append("anonymity_evidence_pending")
    elif privacy is not False:
        triggers.append("personal_information_scope_unknown")

    if action == "controlled_clinical_payload":
        triggers.append("controlled_access_review")
        if record.get("credential_and_dua") is not True:
            triggers.append("credential_and_dua_pending")
        if record.get("external_destination") is True:
            triggers.append("destination_and_processing_terms_review")
    if not triggers:
        triggers.append("classification_record_only")
    return {"triggers": triggers, "issues_actual_authorization": False}


class ClinicalPrivacyTests(unittest.TestCase):
    def setUp(self):
        self.base = {"hgr_scope": False, "personal_information": False,
                     "applicable_region_resolved": True, "action": "bibliography_only"}

    def review(self, **updates):
        return review_route(dict(self.base, **updates))

    def test_nonpersonal_bibliography_stays_catalogue_only(self):
        self.assertEqual(self.review()["triggers"], ["classification_record_only"])

    def test_catalogue_url_does_not_authorize_clinical_payload(self):
        result = self.review(action="controlled_clinical_payload")
        self.assertIn("controlled_access_review", result["triggers"])
        self.assertIn("credential_and_dua_pending", result["triggers"])
        self.assertFalse(result["issues_actual_authorization"])

    def test_health_privacy_review_can_apply_without_hgr_scope(self):
        result = self.review(personal_information=True, health_information=True)
        self.assertIn("sensitive_health_review", result["triggers"])
        self.assertNotIn("hgr_activity_review", result["triggers"])

    def test_unknown_mixed_scope_preserves_both_questions(self):
        result = self.review(hgr_scope=None, personal_information=None, applicable_region_resolved=False)
        self.assertEqual(result["triggers"], [
            "verify_jurisdiction", "hgr_scope_unknown", "personal_information_scope_unknown",
        ])

    def test_reversible_deidentification_is_not_anonymity(self):
        result = self.review(reversibly_deidentified=True, health_information=True)
        self.assertIn("personal_information_review", result["triggers"])

    def test_anonymity_claim_requires_evidence(self):
        result = self.review(personal_information=None, anonymity_claim=True)
        self.assertIn("anonymity_evidence_pending", result["triggers"])

    def test_foreign_provision_and_privacy_transfer_are_separate(self):
        result = self.review(hgr_scope=True, foreign_recipient=True, personal_information=True,
                             cross_border_flow=True, changed_recipient_or_use=True)
        for trigger in ("hgr_foreign_provision_review", "privacy_transfer_review", "reassess_activity_scope"):
            self.assertIn(trigger, result["triggers"])

    def test_credentialed_asset_still_checks_external_destination(self):
        result = self.review(action="controlled_clinical_payload", credential_and_dua=True,
                             external_destination=True)
        self.assertIn("destination_and_processing_terms_review", result["triggers"])
        self.assertFalse(result["issues_actual_authorization"])


if __name__ == "__main__":
    unittest.main()
