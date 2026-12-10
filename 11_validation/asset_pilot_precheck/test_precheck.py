"""Positive and negative offline checks for the WorldCover metadata preflight."""

from copy import deepcopy
from unittest import TestCase, main

from precheck import ENDPOINTS, HERE, ROOT, load, receipt, verify


class PrecheckTests(TestCase):
    def setUp(self):
        self.manifest = load(HERE / "worldcover.json")
        self.observations = load(HERE / "live_receipts.json")
        self.previous = load(ROOT / self.manifest["previous_receipts"]["path"])

    def assert_failure(self, code, manifest=None, observations=None):
        result = verify(manifest or self.manifest, observations or self.observations, self.previous)
        self.assertFalse(result["passed"])
        self.assertIn(code, result["checks"])
        self.assertFalse(result["checks"][code])
        self.assertEqual("open", result["g3_status"])

    def test_pinned_receipts(self):
        result = verify(self.manifest, self.observations, self.previous)
        self.assertTrue(result["passed"])
        self.assertEqual("metadata_and_head_only", result["scope"])
        self.assertEqual("open", result["g3_status"])

    def test_mismatched_release_and_concept_doi(self):
        for key, value in (("release", "v100"), ("doi", "10.5281/zenodo.7254220")):
            with self.subTest(key=key):
                observed = deepcopy(self.observations)
                observed["zenodo"][key] = value
                self.assert_failure("zenodo_identity", observations=observed)

    def test_mismatched_object_and_length(self):
        for key, value in (("url", ENDPOINTS["object_head"][1].replace("N00E006", "N00E009")),
                           ("content_length", "2552808")):
            with self.subTest(key=key):
                observed = deepcopy(self.observations)
                observed["object_head"][key] = value
                self.assert_failure("frozen_object", observations=observed)

    def test_conflicting_license(self):
        for licenses in (["cc0-1.0"], ["cc-by-4.0", "cc0-1.0"]):
            with self.subTest(licenses=licenses):
                observed = deepcopy(self.observations)
                observed["datacite"]["license_ids"] = licenses
                self.assert_failure("matching_license", observations=observed)

    def test_invalid_truth_claim(self):
        for role in ("Map", "InputQuality"):
            with self.subTest(role=role):
                manifest = deepcopy(self.manifest)
                manifest["ground_truth_for_current_candidate"] = role
                self.assert_failure("independent_truth_guard", manifest=manifest)

    def test_premature_acceptance_and_payload(self):
        for key in ("payload_fetched", "g3_accepted"):
            with self.subTest(key=key):
                manifest = deepcopy(self.manifest)
                manifest[key] = True
                self.assert_failure("metadata_scope", manifest=manifest)

    def test_head_does_not_read_response_body(self):
        class HeaderResponse:
            status = 200
            headers = {"Content-Length": "2552807", "ETag": "fixture", "Accept-Ranges": "bytes"}

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, *args):
                raise AssertionError("A HEAD probe must never read a payload")

        class HeadOpener:
            def open(self, request, timeout):
                assert (request.get_method(), request.full_url) == ENDPOINTS["object_head"]
                return HeaderResponse()

        result = receipt("object_head", HeadOpener())
        self.assertEqual("2552807", result["content_length"])


if __name__ == "__main__":
    main()
