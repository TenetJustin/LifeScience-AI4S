"""Replay the public-view query contract over a fully synthetic, in-memory catalogue."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
MODEL = HERE.parent / "unified_data_catalog_next" / "catalog_model.json"
FIXTURE = [
    {"record_id": "01", "snapshot": "s1", "visibility": "public", "title": "Plant inventory", "edition": "first-edition",
     "path": {"A": ("a1", "a-foliage")}},
    {"record_id": "02", "snapshot": "s1", "visibility": "restricted", "title": "Project-only note", "edition": "first-edition",
     "path": {"A": ("a1", "a-water")}},
    {"record_id": "03", "snapshot": "s1", "visibility": "public", "title": "Plant observations", "edition": "second-edition",
     "path": {"A": ("a1", "a-foliage"), "E": ("e1", "e-observation")}},
    {"record_id": "04", "snapshot": "s2", "visibility": "public", "title": "New release", "edition": "third-edition",
     "path": {"A": ("a2", "a2-observation")}},
    {"record_id": "05", "snapshot": "s1", "visibility": "public", "title": "Water inventory", "edition": "first-edition",
     "path": {}},
]


def query(request, policy, cursor=None):
    scheme = request["scheme"]
    version = request.get("classification_version")
    node = request.get("node")
    edition = request.get("edition")
    term = request.get("q", "").strip().casefold()
    track_specific = scheme in {"A", "E"}
    if request["limit"] not in {1, 2, 3}:
        return {"state": "invalid_fixture_query"}
    if (track_specific and not version) or (not track_specific and (scheme != "metadata" or version or node)):
        return {"state": "invalid_fixture_query"}
    permitted = policy.get("view")
    if permitted != "public_read_fixture":
        return {"state": "unavailable_fixture_scope"}
    binding = (
        request["snapshot"], policy["revision"], policy["scope"], scheme, version,
        node, term, edition, request["limit"],
    )
    if cursor is not None and cursor["binding"] != binding:
        return {"state": "fixture_cursor_restart"}
    if request["snapshot"] not in {record["snapshot"] for record in FIXTURE}:
        return {"state": "unavailable_fixture_snapshot"}
    after_key = cursor["last_key"] if cursor else ""
    candidates = []
    facets = {}
    for row in sorted(FIXTURE, key=lambda record: record["record_id"]):
        if row["visibility"] != "public" or row["snapshot"] != request["snapshot"]:
            continue
        path = row["path"].get(scheme)
        if track_specific and (path is None or path[0] != version or (node is not None and path[1] != node)):
            continue
        if (edition is not None and row["edition"] != edition) or term not in row["title"].casefold():
            continue
        selected_node = path[1] if path is not None else None
        if selected_node is not None:
            facets[selected_node] = facets.get(selected_node, 0) + 1
        if row["record_id"] > after_key:
            candidates.append({"record_id": row["record_id"], "title": row["title"], "node": selected_node})
    page = candidates[:request["limit"]]
    next_page = {"binding": binding, "last_key": page[-1]["record_id"]} if len(page) < len(candidates) else None
    return {"state": "fixture_results", "records": page, "facets": facets, "next": next_page}


def run(cache=None):
    receipts = json.loads((HERE / "source_receipts.json").read_text())["used"]
    if len(receipts) != 4 or len({source["id"] for source in receipts}) != 4:
        raise ValueError("source receipt identities")
    for source in receipts:
        if source["status"] != 200 or not source["locators"]:
            raise ValueError(f"unverified source: {source['id']}")
        if cache is not None:
            body = (cache / source["id"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != source["sha256"] or len(body) != source["bytes_received"]:
                raise ValueError(f"source has changed: {source['id']}")
    first = {"snapshot": "s1", "scheme": "A", "classification_version": "a1", "limit": 1}
    policy = {"view": "public_read_fixture", "revision": "scope-r1", "scope": "fixture-reader"}
    page = query(first, policy)
    after = query(first, policy, page["next"])
    restart = "fixture_cursor_restart"
    checks = {
        "stable_first_page": page["records"][0]["record_id"] == "01",
        "stable_next_without_hidden_record": after["records"][0]["record_id"] == "03" and after["next"] is None,
        "facets_authorized_before_pagination": page["facets"] == after["facets"] == {"a-foliage": 2},
        "hidden_filter_not_in_facets": query({**first, "node": "a-water"}, policy)["facets"] == {},
        "stale_snapshot_restarts": query({**first, "snapshot": "s2"}, policy, page["next"])["state"] == restart,
        "missing_snapshot_is_distinct_from_empty_results": query({**first, "snapshot": "unknown"}, policy)["state"] == "unavailable_fixture_snapshot",
        "new_policy_restarts": query(first, {**policy, "revision": "scope-r2"}, page["next"])["state"] == restart,
        "changed_track_restarts": query({**first, "scheme": "E", "classification_version": "e1"}, policy, page["next"])["state"] == restart,
        "changed_scope_restarts": query(first, {**policy, "scope": "different-fixture-reader"}, page["next"])["state"] == restart,
        "different_filter_restarts": query({**first, "q": "invent"}, policy, page["next"])["state"] == restart,
        "exact_edition_filter": query({**first, "edition": "second-edition"}, policy)["records"][0]["record_id"] == "03",
        "unclassified_public_metadata_discovery": query({"snapshot": "s1", "scheme": "metadata", "q": "Water", "limit": 1}, policy)["records"][0] == {
            "record_id": "05", "title": "Water inventory", "node": None},
        "two_tracks_use_own_version": query({**first, "scheme": "E", "classification_version": "e1"}, policy)["records"][0]["record_id"] == "03",
        "unknown_track_does_not_resolve": query({**first, "scheme": "OTHER"}, policy)["state"] == "invalid_fixture_query",
        "normalization_stabilizes_whitespace": query({**first, "q": " plant "}, policy)["facets"] == {"a-foliage": 2},
        "wrong_scope_withholds_results": query(first, {**policy, "view": "unknown"})["state"] == "unavailable_fixture_scope",
    }
    for name, result in checks.items():
        if not result:
            raise ValueError(name)
    return {"contract_baseline": json.loads((HERE / "query_contract.json").read_text())["baseline"],
            "catalog_model_sha256": hashlib.sha256(MODEL.read_bytes()).hexdigest(),
            "official_receipts": len(receipts), "synthetic_checks": checks,
            "external_requests_executed_by_replay": 0, "services_deployed": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache", type=Path)
    print(json.dumps(run(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
