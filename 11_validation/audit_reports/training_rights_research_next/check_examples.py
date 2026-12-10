#!/usr/bin/env python3
"""Deterministic synthetic routing examples for rights evidence review."""
import unittest


def flag_for_review(record):
    """Return evidence routing only. No result is actual use authorization."""
    license_id = record.get("license")
    stage = record.get("stage")
    if record.get("express_access_denial"):
        return "recorded_access_block"
    if stage not in {"training", "evaluation", "redistribution"}:
        return "action_scope_unverified"
    if license_id not in {"CC0-1.0", "CC-BY-4.0", "CC-BY-NC-4.0", "MIT", "ODbL-1.0",
                          "EU-DSM-ART3", "EU-DSM-ART4", "PHYSIONET-1.5.0"}:
        return "license_unverified"
    if license_id == "MIT" and record.get("requested_layer") == "data":
        return "software_license_does_not_cover_data"
    if not all(record.get(key) for key in ("release_match", "actor_scope", "licensor_verified")):
        return "release_actor_or_authority_unverified"
    if license_id == "CC-BY-NC-4.0":
        commercial_purpose = record.get("commercial_purpose")
        if commercial_purpose is None:
            return "actual_purpose_unverified"
        if commercial_purpose:
            return "noncommercial_term_conflict"
    if license_id == "PHYSIONET-1.5.0":
        if not record.get("access_and_dua"):
            return "credential_and_agreement_unverified"
        if stage == "redistribution" and record.get("contains_restricted_data"):
            return "restricted_sharing_conflict"
        if record.get("externally_processed") and not record.get("external_scope_confirmed"):
            return "external_destination_requires_review"
    if license_id == "ODbL-1.0":
        if not record.get("underlying_content_chain"):
            return "database_contents_rights_unverified"
        if stage == "redistribution" and not record.get("output_category"):
            return "output_category_unverified"
        if stage == "redistribution":
            return "public_output_obligations_review_required"
    if license_id in {"EU-DSM-ART3", "EU-DSM-ART4"}:
        if not record.get("lawful_access"):
            return "lawful_access_unverified"
        if license_id == "EU-DSM-ART4":
            if record.get("rights_reserved") is None:
                return "art4_reservation_not_evidenced"
            if record["rights_reserved"]:
                return "art4_reservation_review"
        return "applicable_implementation_and_research_review"
    if not record.get("all_required_layers_evidenced"):
        return "remaining_rights_layers_unverified"
    if stage == "redistribution" and license_id in {"CC-BY-4.0", "CC-BY-NC-4.0"}:
        if not record.get("sharing_notices_ready"):
            return "attribution_and_notices_pending"
    return "ready_for_scoped_rights_review"


class RightsReviewTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(stage="training", release_match=True, actor_scope=True,
                         licensor_verified=True, all_required_layers_evidenced=True)

    def check_result(self, actual, expected, **updates):
        record = {**self.base, "license": actual, **updates}
        self.assertEqual(flag_for_review(record), expected)

    def test_https_does_not_replace_release_or_actor_binding(self):
        self.check_result("CC-BY-4.0", "release_actor_or_authority_unverified", release_match=False)
        self.check_result("CC-BY-4.0", "release_actor_or_authority_unverified", actor_scope=False)

    def test_cc0_does_not_clear_other_rights(self):
        self.check_result("CC0-1.0", "remaining_rights_layers_unverified", all_required_layers_evidenced=False)

    def test_open_software_license_does_not_cover_data(self):
        self.check_result("MIT", "software_license_does_not_cover_data", requested_layer="data")

    def test_bync_uses_purpose_not_organization(self):
        self.check_result("CC-BY-NC-4.0", "actual_purpose_unverified", organization="university")
        self.check_result("CC-BY-NC-4.0", "noncommercial_term_conflict", commercial_purpose=True)

    def test_ccby_sharing_checks_notices(self):
        self.check_result("CC-BY-4.0", "attribution_and_notices_pending", stage="redistribution")
        self.check_result("CC-BY-4.0", "ready_for_scoped_rights_review", stage="redistribution",
                          sharing_notices_ready=True)

    def test_odbl_requires_separate_contents_and_output_review(self):
        self.check_result("ODbL-1.0", "database_contents_rights_unverified", stage="evaluation")
        self.check_result("ODbL-1.0", "output_category_unverified",
                          stage="redistribution", underlying_content_chain=True)
        self.check_result("ODbL-1.0", "public_output_obligations_review_required",
                          stage="redistribution", underlying_content_chain=True,
                          output_category="derivative_database")

    def test_dsm_art4_and_art3_are_distinct_routes(self):
        self.check_result("EU-DSM-ART4", "art4_reservation_review", lawful_access=True, rights_reserved=True)
        self.check_result("EU-DSM-ART3", "applicable_implementation_and_research_review",
                          lawful_access=True, rights_reserved=True)
        self.check_result("EU-DSM-ART3", "lawful_access_unverified")

    def test_clinical_scope_requires_separate_destination_review(self):
        self.check_result("PHYSIONET-1.5.0", "credential_and_agreement_unverified", stage="evaluation")
        self.check_result("PHYSIONET-1.5.0", "external_destination_requires_review", access_and_dua=True,
                          externally_processed=True)
        self.check_result("PHYSIONET-1.5.0", "restricted_sharing_conflict", access_and_dua=True,
                          stage="redistribution", contains_restricted_data=True)

    def test_unknown_license_and_reservation_stay_unknown(self):
        self.check_result("unknown", "license_unverified")
        self.check_result("EU-DSM-ART4", "art4_reservation_not_evidenced", lawful_access=True)

    def test_unknown_action_requires_review(self):
        self.check_result("CC-BY-4.0", "action_scope_unverified", stage=None)

    def test_express_access_denial_cannot_be_ignored(self):
        self.check_result("CC0-1.0", "recorded_access_block", express_access_denial=True)


if __name__ == "__main__":
    unittest.main()
