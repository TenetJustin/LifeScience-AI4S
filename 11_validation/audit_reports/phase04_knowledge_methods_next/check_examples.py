#!/usr/bin/env python3
"""Re-run the scoped evidence-boundary examples for Phase 04.10."""
import unittest


def review_claim(*, relation, source_locator=False, version_match=False,
                 context_match=False, independent_review=False):
    """Small synthetic model of the handoff rules, with no production data."""
    if relation in {"bibliographic_link", "author_statement"}:
        return "candidate_only"
    if relation == "not_enough_information":
        return "insufficient"
    if relation not in {"supports", "refutes"}:
        raise ValueError("unrecognized candidate relation")
    if not source_locator:
        return "missing_evidence"
    if not version_match:
        return "source_version_mismatch"
    if not context_match:
        return "context_mismatch"
    if not independent_review:
        return "pending_review"
    return f"scoped_{relation}"


class ClaimBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.match = dict(source_locator=True, version_match=True, context_match=True)

    def test_citation_and_attribution_are_candidates(self):
        for relation in ("bibliographic_link", "author_statement"):
            with self.subTest(relation=relation):
                self.assertEqual(review_claim(relation=relation, **self.match), "candidate_only")

    def test_missing_abstract_is_insufficient(self):
        self.assertEqual(review_claim(relation="not_enough_information"), "insufficient")

    def test_support_needs_a_verifiable_locator(self):
        self.assertEqual(review_claim(relation="supports"), "missing_evidence")

    def test_superseded_revision_does_not_qualify(self):
        self.assertEqual(
            review_claim(relation="refutes", source_locator=True, context_match=True),
            "source_version_mismatch",
        )

    def test_scope_mismatch_invalidates_claim_edge(self):
        self.assertEqual(
            review_claim(relation="supports", source_locator=True, version_match=True),
            "context_mismatch",
        )

    def test_model_judgment_requires_independent_review(self):
        self.assertEqual(review_claim(relation="supports", **self.match), "pending_review")

    def test_source_and_review_support_a_scoped_edge(self):
        for relation in ("supports", "refutes"):
            with self.subTest(relation=relation):
                self.assertEqual(
                    review_claim(relation=relation, independent_review=True, **self.match),
                    f"scoped_{relation}",
                )


if __name__ == "__main__":
    unittest.main()
