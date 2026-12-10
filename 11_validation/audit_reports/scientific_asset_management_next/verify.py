#!/usr/bin/env python3
"""Verify proposed asset-write and governance behavior with local fixtures."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess

from governance import assess_use, new_ledger, reference, seal, write


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EARLIEST = "2030-01-01T00:00:00Z"
MID = "2030-01-02T00:00:00Z"
LATEST = "2030-01-03T00:00:00Z"


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def request(policy, state, kind, event_id, body):
    return {"scope": policy["fixture_scope"], "kind": kind, "event_id": event_id,
            "expected_revision": state["revision"], "occurred_at": EARLIEST, "observer": "synthetic-steward",
            "evidence_id": "synthetic-event-receipt", "body": body}


def record(policy, state, kind, event_id, body):
    updated, status = write(state, request(policy, state, kind, event_id, body), policy)
    if status != "recorded_in_fixture":
        raise ValueError(f"{event_id}: {status}")
    return updated


def asset(asset_id, native_key):
    return {"asset_id": asset_id, "source_namespace": "fixture-observation-authority", "native_asset_key": native_key,
            "identity_evidence_id": "fixture-publisher-record", "custodian": "fixture-custodian"}


def component(text, role="payload_file", inputs=None):
    data = text.encode("utf-8")
    item = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "role": role,
            "distribution_key": "fixture-source-representation", "source_locator": "synthetic/publisher-entry",
            "representation_kind": "landing_page" if role == "metadata_record" else "download", "provenance_kind": "provider_origin"}
    if inputs:
        item.update(provenance_kind="derived", inputs=deepcopy(inputs), activity={"activity_id": "synthetic-transform",
                    "software_version": "fixture-v1", "configuration_sha256": seal("fixture configuration"),
                    "evidence_id": "synthetic-activity-receipt"})
    return item


def release(asset_id, release_id, components=None, previous=None):
    if components is None:
        components = {"metadata": component("fixed bibliography", "metadata_record"), "table": component("12,17\n"),
                      "report": component("synthetic weather method summary")}
    row = {"asset_id": asset_id, "release_id": release_id, "external_release_id": f"provider-{release_id}",
           "authority_id": "fixture-data-publisher", "version_evidence_id": "fixture-edition-notice", "identity_scope": "source_fixed_release",
           "predecessor": previous, "components": deepcopy(components), "manifest_sha256": seal(components),
           "metadata_sha256": seal(f"fixture metadata description for {release_id}"), "predecessor_evidence_id": "fixture-version-relation"}
    row["component_proofs"] = {key: {"ref": reference(row, key), "bytes": comp["bytes"], "evidence_id": "fixture-independent-fixity",
                                    "verification": "independent_bytes_checked_in_fixture"} for key, comp in components.items()}
    return row


def purpose(asset_id, release_id, component_id, action="train"):
    return {"asset_id": asset_id, "release_id": release_id, "component_id": component_id, "action": action,
            "purpose": "fixture-ecological-analysis", "principal": "fixture-team", "environment": "fixture-offline", "recipient": "fixture-steward"}


def decision(permission_id, scope, verdict="allow", conditions="verified_in_fixture"):
    return {"permission_id": permission_id, "scope": scope, "verdict": verdict, "terms_version": "fixture-contract-v1",
            "reviewer_id": "fixture-reviewer", "rights_evidence_id": "fixture-rights", "access_evidence_id": "fixture-access",
            "valid_from": EARLIEST, "valid_until": LATEST, "reviewed_at": EARLIEST, "conditions": conditions}


def notice(release_id, component_id=None):
    return {"asset_id": "weather", "release_id": release_id, "component_id": component_id,
            "target_kind": "component" if component_id else "release", "caster_authority": "data_publisher_fixture",
            "authority_id": "fixture-data-publisher", "tombstone_pointer": "synthetic/notice/location",
            "evidence_id": "fixture-source-withdrawal", "reason": "synthetic scope"}


def correction(current):
    return {"asset_id": current["asset_id"], "release_id": current["release_id"], "field_pointer": "/description",
            "caster_authority": "metadata_curator_fixture", "evidence_id": "fixture-metadata-correction",
            "old_snapshot": current["metadata_sha256"], "new_snapshot": seal("corrected fixture summary")}


def main():
    policy, evidence = read("architecture.json"), read("source_receipts.json")
    assert set(policy["sources"]) == set(evidence["sources"])
    assert all(row["status"] == 200 and row["sha256"] and row["anchors"] for row in evidence["sources"].values())
    results = []

    def outcome(label, value, expected, invariant=True):
        results.append({"case": label, "outcome": value, "expected": expected, "passed": value == expected and invariant})

    first_asset = asset("weather", "native-weather")
    created = record(policy, new_ledger(), "register_asset", "asset-first", first_asset)
    initial = release("weather", "weather-r1")
    state = record(policy, created, "register_release", "register-r1", initial)
    successor = release("weather", "weather-r2", previous="weather-r1")

    def attempt(name, kind, body, desired, before=state, adjust=None):
        envelope = request(policy, before, kind, name, body)
        if adjust:
            adjust(envelope)
        untouched, unmodified_request = deepcopy(before), deepcopy(envelope)
        after, status = write(before, envelope, policy)
        mutated = (status == "recorded_in_fixture" and after["revision"] == untouched["revision"] + 1
                   and len(after["events"]) == len(untouched["events"]) + 1) or (status != "recorded_in_fixture" and after == untouched)
        outcome(name, status, desired, before == untouched and envelope == unmodified_request and mutated)
        return after

    def modify_release(**changes):
        row = deepcopy(successor)
        row.update(changes)
        return row

    updated = attempt("new_edition", "register_release", successor, "recorded_in_fixture")
    outcome("history_and_head_separate", updated["heads"]["weather"], "weather-r2",
            updated["releases"]["weather-r1"] == initial and updated["events"][-1]["request"]["event_id"] == "new_edition")
    attempt("duplicate_provider_asset", "register_asset", asset("weather-duplicate", "native-weather"), "block_duplicate_provider_asset")
    attempt("bound_edition_not_family_pid", "register_release", modify_release(identity_scope="asset_series"), "pending_exact_source_release")
    attempt("same_local_edition_id_immutable", "register_release", modify_release(release_id="weather-r1"), "block_immutable_release_id")
    attempt("same_external_edition_id_immutable", "register_release", modify_release(external_release_id=initial["external_release_id"]), "block_duplicate_external_release")
    attempt("missing_previous_release", "register_release", modify_release(predecessor=None), "block_wrong_predecessor")
    attempt("missing_previous_relation_evidence", "register_release", modify_release(predecessor_evidence_id=None), "pending_version_relation_evidence")
    attempt("wrong_manifest_digest", "register_release", modify_release(manifest_sha256=seal("wrong")), "pending_or_conflicted_release_manifest")
    attempt("stale_writer_state_is_unchanged", "register_release", successor, "block_stale_expected_revision", adjust=lambda q: q.update(expected_revision=0))
    meta_only = release("weather", "weather-r2", {"metadata": component("metadata summary only", "metadata_record")}, "weather-r1")
    attempt("discovered_metadata_proposes_no_payload", "register_release", meta_only, "recorded_in_fixture")
    orphan = deepcopy(successor)
    orphan["component_proofs"]["table"]["ref"].update(release_id="weather-r1")
    attempt("fixed_component_receipt_wrong_edition_same_size", "register_release", orphan, "pending_component_fixity_evidence")
    wrong_hash = deepcopy(successor)
    wrong_hash["component_proofs"]["table"]["ref"].update(sha256=seal("different content"))
    attempt("same_length_wrong_digest", "register_release", wrong_hash, "pending_component_fixity_evidence")
    invalid = deepcopy(successor)
    invalid["components"]["table"].pop("sha256")
    invalid["manifest_sha256"] = seal(invalid["components"])
    attempt("missing_expected_hash_stays_pending", "register_release", invalid, "pending_component_fixity_identity")
    landing = deepcopy(successor)
    landing["components"]["table"].update(representation_kind="landing_page")
    landing["manifest_sha256"] = seal(landing["components"])
    attempt("landing_page_not_payload", "register_release", landing, "block_landing_page_as_payload")
    attempt("identical_event_id_is_idempotent", "register_release", successor, "idempotent_replay", before=updated,
            adjust=lambda q: q.update(event_id="new_edition"))
    attempt("same_event_id_different_body", "register_release", invalid, "block_event_identity_conflict", before=updated,
            adjust=lambda q: q.update(event_id="new_edition"))
    fixed_metadata = attempt("field_level_metadata_correction", "correct_metadata", correction(initial), "recorded_in_fixture")
    outcome("field_correction_leaves_original_manifest_and_version", fixed_metadata["releases"]["weather-r1"]["manifest_sha256"],
            initial["manifest_sha256"], fixed_metadata["releases"]["weather-r1"] == initial)
    attempt("metadata_edit_cannot_mutate_file_inventory", "correct_metadata", {**correction(initial), "field_pointer": "/distributions/0"},
            "pending_metadata_field_scope")
    attempt("metadata_correction_previous_snapshot_mismatch", "correct_metadata", correction(initial), "block_metadata_snapshot_conflict", before=fixed_metadata)

    training = purpose("weather", "weather-r1", "table")
    metadata = purpose("weather", "weather-r1", "metadata", "publish_metadata")
    permission_case = record(policy, state, "record_permission", "sign-training", decision("training-permit", training))
    permission_case = record(policy, permission_case, "record_permission", "sign-metadata", decision("metadata-permit", metadata))
    ids = ["training-permit", "metadata-permit"]
    matched = "matched_in_fixture_for_independent_review"

    def use(name, scope, expected, before=permission_case, proofs=ids, as_of=MID):
        frozen = deepcopy(before)
        outcome(name, assess_use(before, scope, proofs, as_of, policy), expected, frozen == before)

    use("verified_metadata_suitable_for_independent_review", metadata, matched)
    use("verified_training_scope_suitable_for_independent_review", training, matched)
    use("metadata_permission_cannot_cover_training", training, "pending_fresh_scoped_permission", proofs=["metadata-permit"])
    use("old_edition_permission_cannot_cover_new_edition", {**training, "release_id": "weather-r2"}, "pending_fresh_scoped_permission",
        before=record(policy, permission_case, "register_release", "advance-with-permission", successor))
    use("expired_training_evidence", training, "pending_fresh_scoped_permission", as_of=LATEST)
    use("recipient_or_purpose_changed", {**training, "recipient": "different-audience"}, "pending_fresh_scoped_permission")
    use("metadata_cannot_be_redistribution_payload", {**metadata, "action": "redistribute_payload"}, "block_permission_scope_role")
    attempt("incomplete_permission_scope_not_registered", "record_permission", decision("bad-scope", {**training, "recipient": None}), "pending_permission_scope")
    restricted = record(policy, permission_case, "record_permission", "record-explicit-denial", decision("training-denial", training, "deny"))
    use("omitting_known_denial_does_not_hide_it", training, "block_permission_denied_or_conflict", before=restricted, proofs=["training-permit"])
    unconfirmed = record(policy, permission_case, "record_permission", "record-pending-review", decision("training-pending", training, "unknown"))
    use("known_pending_decision_blocks_automatic_review", training, "pending_unresolved_permission", before=unconfirmed)

    withheld = attempt("component_withdrawn", "withdraw", notice("weather-r1", "table"), "recorded_in_fixture", before=permission_case)
    use("withdrawn_component_halts_even_with_permission", training, "block_withdrawn_scope", before=withheld)
    use("metadata_outside_partial_withdrawal_scope", metadata, matched, before=withheld)
    outcome("tombstone_persists_and_file_digest_historical", withheld["withdrawals"]["weather-r1/table"]["tombstone_pointer"],
            "synthetic/notice/location", withheld["releases"]["weather-r1"] == initial)
    full = attempt("whole_release_withdrawn", "withdraw", notice("weather-r1"), "recorded_in_fixture", before=permission_case)
    use("whole_release_halts_read_projection_use", metadata, "block_withdrawn_scope", before=full)
    attempt("wrong_publisher_cannot_withdraw_data", "withdraw", {**notice("weather-r1"), "authority_id": "different-publisher"}, "pending_data_publisher_notice")
    attempt("withdrawal_scope_needs_real_component_reference", "withdraw", notice("weather-r1", "unrelated"), "pending_precise_withdrawal_scope")
    paper = {"article_id": "fixture-paper", "notice_id": "fixture-retraction", "notice_kind": "retraction", "evidence_id": "fixture-editorial-receipt",
             "caster_authority": "publication_editor_fixture", "linked_release_id": "weather-r1"}
    paper_state = attempt("editorial_notification_recorded_separately", "annotate_publication_update", paper, "recorded_in_fixture", before=permission_case)
    use("paper_retraction_does_not_withdraw_dataset", training, matched, before=paper_state)

    derived_asset = record(policy, permission_case, "register_asset", "derived-asset", asset("derived", "native-derived"))
    source_ref = {**reference(initial, "table"), "record_locator": "fixture/table#row=1", "evidence_id": "fixture-pinned-source"}
    derived = release("derived", "derived-r1", {"output": component("synthetic output only", inputs=[source_ref])})
    ds = attempt("declared_derived_activity_with_fixed_input", "register_release", derived, "recorded_in_fixture", before=derived_asset)
    broken = deepcopy(derived)
    broken["components"]["output"]["inputs"][0].update(release_id="weather-r2")
    broken["manifest_sha256"] = seal(broken["components"])
    attempt("derived_with_mismatched_source_edition", "register_release", broken, "pending_fixed_source_lineage", before=derived_asset)
    output_scope = purpose("derived", "derived-r1", "output", "release_output")
    source_output_scope = purpose("weather", "weather-r1", "table", "release_output")
    ds = record(policy, ds, "record_permission", "sign-release-output", decision("output-permit", output_scope))
    use("output_scope_alone_does_not_cover_inputs", output_scope, "pending_upstream_output_permission", before=ds, proofs=["output-permit"])
    ds = record(policy, ds, "record_permission", "sign-source-for-output", decision("source-output-permit", source_output_scope))
    ds_ids = ["output-permit", "source-output-permit"]
    use("derived_output_and_licensed_source_scopes_match", output_scope, matched, before=ds, proofs=ds_ids)
    ds_withheld = record(policy, ds, "withdraw", "withdraw-source-with-derived", notice("weather-r1", "table"))
    use("source_withdrawal_pauses_derived_output", output_scope, "pending_withdrawn_source_impact", before=ds_withheld, proofs=ds_ids)

    source_files = evidence["inherited_artifacts"]
    paths_checked = 0
    for row in source_files:
        frozen = subprocess.run(["git", "show", f"{policy['baseline']}:{row['path']}"], cwd=ROOT, capture_output=True, check=True).stdout
        if hashlib.sha256(frozen).hexdigest() == row["sha256"]:
            paths_checked += 1
    outcome("frozen_repository_references", paths_checked, len(source_files))
    schema = json.loads((ROOT / "01_research/phase_07a/m1/dataset.schema.json").read_text(encoding="utf-8"))
    view = schema["properties"]
    outcome("existing_version_shape_and_governance_separation", view["schema_version"]["const"],
            policy["phase07a"]["candidate_dataset_schema"],
            list(view["classification"]["properties"]) == ["A", "E"] and "distributions" in view and "governance_events" not in view)
    passed = sum(row["passed"] for row in results)
    summary = {"baseline": policy["baseline"], "scope": policy["fixture_scope"], "passed": passed, "total": len(results),
               "official_sources": len(evidence["sources"]), "inherited_fixed_artifacts": paths_checked,
               "real_assets_read": 0, "real_authorizations_made": 0, "production_deployments": 0,
               "gates": policy["gates"], "cases": results}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
