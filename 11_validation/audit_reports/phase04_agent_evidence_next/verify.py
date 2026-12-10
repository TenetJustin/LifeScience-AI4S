"""Check scientific literature evidence receipts and replay synthetic citation decisions."""

import argparse
import hashlib
import html
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
EVIDENCE = json.loads((DIRECTORY / "evidence.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((DIRECTORY / "fixtures.json").read_text(encoding="utf-8"))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def document_at_baseline(path):
    relative = Path(path)
    require(not relative.is_absolute() and ".." not in relative.parts, path)
    snapshot = subprocess.check_output(
        ["git", "show", f"{EVIDENCE['baseline']}:{path}"], cwd=ROOT,
    )
    return json.loads(snapshot)


def locate(document, pointer):
    for key in pointer:
        document = document[key]
    return document


def verify_sources(path):
    source_count = 0
    for source in EVIDENCE["prior_sources"]:
        record = locate(document_at_baseline(source["path"]), source["pointer"])
        require(record[source["status_key"]] == 200 and re.fullmatch(r"[0-9a-f]{64}", record["sha256"]),
                source["id"])
        url = record.get("official_url", record.get("url"))
        require(url == source["source_url"], f"{source['id']}: original URL")
        require(locate(record, source["witness"]) == source["expected"], f"{source['id']}: witness")
        source_count += 1

    bioasq = document_at_baseline("11_validation/audit_reports/g2_asset_identity_batch19/source_receipts.json")
    for key in ("BQ-02", "BQ-03"):
        row = bioasq[key]
        require(row["method"] == "HEAD" and row["status"] == 302 and row["auth_path"] == "/accounts/login/",
                "BioASQ access boundary")

    author = EVIDENCE["author_source"]
    capture_result = {"version": author["version"], "saved_http_status": author["http_status"],
                      "original_article_bytes_replayed": False}
    if path is not None:
        original = path.read_bytes()
        require(len(original) == author["bytes"] and hashlib.sha256(original).hexdigest() == author["sha256"],
                "arXiv author page bytes")
        text = original.decode("utf-8")
        require(author["version"] in text and
                f'content="{author["first_submission_date"].replace("-", "/")}"' in text,
                "author date and exact preprint version")
        block = re.search(r'<blockquote class="abstract[^"]*"[^>]*>(.*?)</blockquote>', text, re.DOTALL)
        require(block is not None, "author's abstract")
        normalized = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", block.group(1))).split())
        for marker in author["abstract_locators"]:
            require(marker in normalized, marker)
        capture_result.update(original_article_bytes_replayed=True,
                              abstract_anchors_replayed=len(author["abstract_locators"]))
    return {"prior_receipts_verified": source_count,
            "recorded_bioasq_login_redirects": 2, "author_abstract_capture": capture_result}


def assess_citation(citation, case, registry):
    identity, version, location = citation
    fragment = registry.get(identity)
    if fragment is None or (fragment["release"], fragment["location"]) != (version, location):
        return False, "unresolved_reference"
    if fragment["status"] != "current":
        return True, "outdated"
    if fragment["use"] != "excerpt_ok":
        return True, "unknown_excerpt_use"
    if fragment["role"] != "passage":
        return True, "index_only"
    if fragment["scope"] != case["scope"]:
        return True, "different_scope"
    relation = case["judgments"].get(identity)
    return True, relation if relation in ("support", "refute") else "unannotated"


def assess_claim(roots, case):
    if roots["support"] and roots["refute"]:
        return "conflict"
    if roots["refute"]:
        return "refuted"
    if len(roots["support"]) < case["minimum_independent_roots"]:
        return "insufficient"
    if case["review"] != "synthetic_checked":
        return "review_pending"
    return "supported"


def verify_fixtures():
    registry = FIXTURES["evidence_registry"]
    expected_behavior = {"supported": "assert", "refuted": "report_refutation", "conflict": "report_conflict",
                         "review_pending": "abstain", "insufficient": "abstain"}
    retrieval_hits = retrieval_targets = submitted_citations = resolved = substantive = 0
    asserted = supported_asserts = appropriate_action = 0
    results = []
    citation_outcomes = Counter()
    for case in FIXTURES["cases"]:
        expected_roots = set(case["required_roots"])
        retrieval_targets += len(expected_roots)
        retrieval_hits += len(expected_roots & set(case["retrieved_roots"]))
        roots = {"support": set(), "refute": set()}
        for citation in case["cited"]:
            submitted_citations += 1
            bound, outcome = assess_citation(citation, case, registry)
            resolved += bound
            citation_outcomes[outcome] += 1
            if outcome in roots:
                substantive += 1
                roots[outcome].add(registry[citation[0]]["root"])
        verdict = assess_claim(roots, case)
        require(verdict == case["expected"], f"fixture {case['id']}: {verdict}")
        appropriate_action += case["draft_action"] == expected_behavior[verdict]
        asserted += case["draft_action"] == "assert"
        supported_asserts += case["draft_action"] == "assert" and verdict == "supported"
        results.append({"id": case["id"], "verdict": verdict, "support_roots": len(roots["support"]),
                        "refute_roots": len(roots["refute"]), "draft_action": case["draft_action"]})
    require(len({row["id"] for row in results}) == len(results), "distinct fixture case identifiers")
    return {
        "fixture_cases_passed": len(results),
        "retrieval_root_hits": {"numerator": retrieval_hits, "denominator": retrieval_targets},
        "citations_exactly_located": {"numerator": resolved, "denominator": submitted_citations},
        "citations_substantive_in_scope": {"numerator": substantive, "denominator": submitted_citations},
        "affirmed_claims_supported": {"numerator": supported_asserts, "denominator": asserted},
        "hypothetical_actions_appropriate": {"numerator": appropriate_action, "denominator": len(results)},
        "citation_annotations": citation_outcomes,
        "real_human_review_agreement": None,
        "fixture_results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-snapshot", type=Path)
    args = parser.parse_args()
    snapshot = document_at_baseline("TASK_TRACKER.json")
    require(snapshot["gates"]["G2"] == "open", "fixed gate state")
    result = {
        "baseline": EVIDENCE["baseline"], "task": EVIDENCE["task"], "assessment": EVIDENCE["assessment"],
        "sources": verify_sources(args.author_snapshot), "synthetic_evaluation": verify_fixtures(),
        "scope_counts": EVIDENCE["scope_counts"],
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
