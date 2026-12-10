#!/usr/bin/env python3
"""Verify synthetic scientific-retrieval evidence boundaries."""
from hashlib import sha256
import unittest


def supports_locator(text, snapshot_digest, start, end, expected):
    return (
        sha256(text.encode()).hexdigest() == snapshot_digest
        and 0 <= start < end <= len(text)
        and text[start:end] == expected
    )


def review_passage(passage, as_of, expected_scope):
    if not passage.get("released_at") or passage["released_at"] > as_of:
        return "release_time_excluded"
    if passage.get("status") == "retracted":
        return "historical_only"
    if passage.get("status") != "current_observed":
        return "version_or_status_requires_review"
    if not passage.get("retrieval_rights"):
        return "metadata_only"
    if not passage.get("locator_verified"):
        return "unverified_passage"
    if passage["scope"] != expected_scope:
        return "different_scientific_scope"
    if passage["relation"] == "author_statement":
        return "attributed_statement_only"
    if passage["relation"] not in {"supports", "refutes"}:
        return "reference_only"
    return "candidate_evidence"


def answer_route(passages, as_of, scope, wants_exact_quote=False):
    candidate = [
        doc for doc in passages
        if review_passage(doc, as_of, scope) == "candidate_evidence"
        and doc.get("canonical_origin")
    ]
    if not candidate:
        return {"mode": "abstain", "origins": 0}
    origins = {doc["canonical_origin"] for doc in candidate}
    if {doc["relation"] for doc in candidate} == {"supports", "refutes"}:
        return {"mode": "report_conflict", "origins": len(origins)}
    if wants_exact_quote and not any(doc.get("quotation_rights") for doc in candidate):
        return {"mode": "citation_only_review", "origins": len(origins)}
    return {"mode": "scoped_evidence_review", "origins": len(origins)}


class EvidenceRoutingTests(unittest.TestCase):
    def setUp(self):
        self.base = {"released_at": 2, "status": "current_observed", "retrieval_rights": True,
                     "locator_verified": True, "scope": "example-wetland-period",
                     "canonical_origin": "original-study-a", "relation": "supports"}

    def test_text_span_is_bound_to_one_snapshot(self):
        text = "Wetland record: site sample. Status report: site sample."
        digest = sha256(text.encode()).hexdigest()
        start = text.index("site sample")
        end = start + len("site sample")
        self.assertTrue(supports_locator(text, digest, start, end, "site sample"))
        self.assertFalse(supports_locator(text + " Corrected.", digest, start, end, "site sample"))

    def test_retracted_document_stays_historical(self):
        self.assertEqual(review_passage(dict(self.base, status="retracted"), 3, self.base["scope"]),
                         "historical_only")

    def test_corrected_and_unknown_status_need_current_version_evidence(self):
        for status in ("corrected", "status_unknown"):
            self.assertEqual(review_passage(dict(self.base, status=status), 3, self.base["scope"]),
                             "version_or_status_requires_review")

    def test_future_document_cannot_answer_past_query(self):
        self.assertEqual(review_passage(self.base, 1, self.base["scope"]), "release_time_excluded")

    def test_retrieval_and_quotation_rights_are_distinct(self):
        no_index = dict(self.base, retrieval_rights=False)
        self.assertEqual(review_passage(no_index, 3, self.base["scope"]), "metadata_only")
        self.assertEqual(answer_route([self.base], 3, self.base["scope"], wants_exact_quote=True),
                         {"mode": "citation_only_review", "origins": 1})

    def test_author_statement_stays_attributed(self):
        author = dict(self.base, relation="author_statement")
        self.assertEqual(review_passage(author, 3, self.base["scope"]), "attributed_statement_only")

    def test_bibliographic_citation_does_not_support_scientific_claim(self):
        citation = dict(self.base, relation="cites")
        self.assertEqual(review_passage(citation, 3, self.base["scope"]), "reference_only")
        self.assertEqual(answer_route([citation], 3, self.base["scope"]), {"mode": "abstain", "origins": 0})

    def test_scope_mismatch_does_not_create_conflict(self):
        wider_scope = dict(self.base, relation="refutes", scope="other-wetland-period")
        self.assertEqual(answer_route([self.base, wider_scope], 3, self.base["scope"]),
                         {"mode": "scoped_evidence_review", "origins": 1})

    def test_mirrors_do_not_outvote_distinct_counterevidence(self):
        mirror = dict(self.base, replica_id="open-mirror-of-study-a")
        counter = dict(self.base, relation="refutes", canonical_origin="different-study-b")
        self.assertEqual(answer_route([self.base, mirror, counter], 3, self.base["scope"]),
                         {"mode": "report_conflict", "origins": 2})

    def test_locator_or_canonical_origin_gap_triggers_abstention(self):
        unknown_anchor = dict(self.base, locator_verified=False)
        unknown_origin = dict(self.base, canonical_origin=None)
        self.assertEqual(answer_route([unknown_anchor, unknown_origin], 3, self.base["scope"]),
                         {"mode": "abstain", "origins": 0})


if __name__ == "__main__":
    unittest.main()
