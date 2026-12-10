"""Local, synthetic reference rules for an append-only asset governance ledger."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import re


DIGEST = re.compile(r"[0-9a-f]{64}")
LOCAL_ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def seal(body):
    text = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def present(row, keys):
    return isinstance(row, dict) and all(isinstance(row.get(key), str) and row[key] for key in keys)


def timestamp(value):
    if not isinstance(value, str):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def new_ledger():
    return {"revision": 0, "event_hashes": {}, "events": [], "asset_index": {}, "releases": {}, "heads": {},
            "metadata_history": {}, "permissions": {}, "withdrawals": {}, "article_notices": {}}


def owner_component(state, ref):
    release_id = ref.get("release_id")
    release = state["releases"].get(release_id)
    if not release or release["asset_id"] != ref.get("asset_id"):
        return None
    return release["components"].get(ref.get("component_id"))


def reference(release, component_id):
    return {"asset_id": release["asset_id"], "release_id": release["release_id"], "component_id": component_id,
            "sha256": release["components"][component_id]["sha256"]}


def register_asset(state, row):
    if not present(row, ["asset_id", "source_namespace", "native_asset_key", "identity_evidence_id", "custodian"]):
        return "pending_asset_identity"
    asset_id = row["asset_id"]
    if asset_id in state["asset_index"]:
        return "block_immutable_asset_id"
    if any((old["source_namespace"], old["native_asset_key"]) == (row["source_namespace"], row["native_asset_key"])
           for old in state["asset_index"].values()):
        return "block_duplicate_provider_asset"
    state["asset_index"][asset_id] = row
    return None


def verify_components(state, row):
    components = row.get("components")
    if not isinstance(components, dict) or not components or seal(components) != row.get("manifest_sha256"):
        return "pending_or_conflicted_release_manifest"
    if any(not isinstance(component, dict) or component.get("role") not in {"payload_file", "metadata_record"}
           for component in components.values()):
        return "pending_component_scope"
    for component_id, component in components.items():
        if (not LOCAL_ID.fullmatch(component_id)
                or not present(component, ["sha256", "distribution_key", "representation_kind", "source_locator"])
                or not DIGEST.fullmatch(component["sha256"]) or type(component.get("bytes")) is not int or component["bytes"] < 0):
            return "pending_component_fixity_identity"
        expected = reference(row, component_id)
        if component["role"] == "payload_file" and component["representation_kind"] == "landing_page":
            return "block_landing_page_as_payload"
        proof = row.get("component_proofs", {}).get(component_id)
        if (not present(proof, ["evidence_id"]) or proof.get("ref") != expected or type(proof.get("bytes")) is not int
                or proof["bytes"] != component["bytes"]):
            return "pending_component_fixity_evidence"
        if proof.get("verification") != "independent_bytes_checked_in_fixture":
            return "pending_component_fixity_evidence"
        inputs = component.get("inputs", [])
        kind = component.get("provenance_kind")
        if kind == "derived":
            activity = component.get("activity")
            if not inputs or not present(activity, ["activity_id", "software_version", "configuration_sha256", "evidence_id"]):
                return "pending_derived_activity_or_inputs"
            for ref in inputs:
                source = owner_component(state, ref)
                if (not source or source["sha256"] != ref.get("sha256") or not present(ref, ["record_locator", "evidence_id"])):
                    return "pending_fixed_source_lineage"
                if withdrawn(state, ref) or lineage_affected(state, source):
                    return "block_derived_from_withdrawn_input"
        elif kind != "provider_origin" or inputs:
            return "pending_component_provenance_role"
    return None


def register_release(state, row):
    if not present(row, ["asset_id", "release_id", "external_release_id", "version_evidence_id", "metadata_sha256", "authority_id"]):
        return "pending_release_identity"
    asset_id, release_id = row["asset_id"], row["release_id"]
    if not LOCAL_ID.fullmatch(release_id):
        return "pending_release_identity"
    if asset_id not in state["asset_index"] or row.get("identity_scope") != "source_fixed_release":
        return "pending_exact_source_release"
    if release_id in state["releases"]:
        return "block_immutable_release_id"
    if any((entry["asset_id"], entry["external_release_id"]) == (asset_id, row["external_release_id"])
           for entry in state["releases"].values()):
        return "block_duplicate_external_release"
    if row.get("predecessor") != state["heads"].get(asset_id):
        return "block_wrong_predecessor"
    if row.get("predecessor") and not present(row, ["predecessor_evidence_id"]):
        return "pending_version_relation_evidence"
    if not DIGEST.fullmatch(row["metadata_sha256"]):
        return "pending_metadata_fixity"
    problem = verify_components(state, row)
    if problem:
        return problem
    state["releases"][release_id] = row
    state["heads"][asset_id] = release_id
    state["metadata_history"][release_id] = []
    return None


def record_permission(state, row, policy):
    scope = row.get("scope")
    if not present(scope, policy["permissions"]["scope_keys"]) or scope.keys() != set(policy["permissions"]["scope_keys"]):
        return "pending_permission_scope"
    component = owner_component(state, scope)
    if not component or scope["action"] not in policy["permissions"]["per_role_actions"][component["role"]]:
        return "block_permission_scope_role"
    if not present(row, ["permission_id", "reviewer_id", "rights_evidence_id", "access_evidence_id", "terms_version"]):
        return "pending_permission_evidence"
    since, until, observed = (timestamp(row.get(key)) for key in ("valid_from", "valid_until", "reviewed_at"))
    if not all((since, until, observed)) or not since < until or observed >= until:
        return "pending_permission_validity"
    if row.get("verdict") not in {"allow", "deny", "unknown"}:
        return "pending_permission_verdict"
    if row["permission_id"] in state["permissions"]:
        return "block_immutable_permission_id"
    state["permissions"][row["permission_id"]] = row
    return None


def correct_metadata(state, row):
    release_id = row.get("release_id")
    release = state["releases"].get(release_id)
    if not release or release["asset_id"] != row.get("asset_id"):
        return "pending_correction_release"
    if (row.get("field_pointer") not in {"/title", "/description"}
            or row.get("caster_authority") != "metadata_curator_fixture"
            or not present(row, ["evidence_id", "old_snapshot", "new_snapshot"])):
        return "pending_metadata_field_scope"
    history = state["metadata_history"][release_id]
    current = history[-1]["new_snapshot"] if history else release["metadata_sha256"]
    if row["old_snapshot"] != current or not DIGEST.fullmatch(row["new_snapshot"]) or row["new_snapshot"] == current:
        return "block_metadata_snapshot_conflict"
    history.append(row)
    return None


def withdrawn(state, scope):
    release_id, component_id = scope.get("release_id"), scope.get("component_id")
    return release_id in state["withdrawals"] or f"{release_id}/{component_id}" in state["withdrawals"]


def withdraw(state, row):
    release = state["releases"].get(row.get("release_id"))
    if not release or release["asset_id"] != row.get("asset_id"):
        return "pending_withdrawal_release"
    if (not present(row, ["evidence_id", "tombstone_pointer", "caster_authority", "reason", "authority_id"])
            or row["caster_authority"] != "data_publisher_fixture" or row["authority_id"] != release["authority_id"]):
        return "pending_data_publisher_notice"
    if row.get("target_kind") == "component" and row.get("component_id") in release["components"]:
        target = f"{row['release_id']}/{row['component_id']}"
    elif row.get("target_kind") == "release" and not row.get("component_id"):
        target = row["release_id"]
    else:
        return "pending_precise_withdrawal_scope"
    if target in state["withdrawals"]:
        return "block_replace_withdrawal_tombstone"
    state["withdrawals"][target] = row
    return None


def annotate_publication_update(state, row):
    if not present(row, ["article_id", "notice_id", "notice_kind", "evidence_id"]) or row.get("caster_authority") != "publication_editor_fixture":
        return "pending_article_notice"
    if row["notice_id"] in state["article_notices"]:
        return "block_replace_article_notice"
    state["article_notices"][row["notice_id"]] = row
    return None


def write(state, request, policy):
    if request.get("scope") != policy["fixture_scope"]:
        raise ValueError("This ledger accepts only synthetic local governance records")
    event, body = request.get("event_id"), request.get("body")
    if not present(request, ["event_id", "kind", "observer", "occurred_at", "evidence_id"]) or not timestamp(request["occurred_at"]) or not isinstance(body, dict):
        return state, "pending_write_envelope"
    key_digest = seal({key: value for key, value in request.items() if key != "expected_revision"})
    previous = state["event_hashes"].get(event)
    if previous:
        return state, "idempotent_replay" if previous == key_digest else "block_event_identity_conflict"
    if type(request.get("expected_revision")) is not int or request["expected_revision"] != state["revision"]:
        return state, "block_stale_expected_revision"
    working = deepcopy(state)
    data = deepcopy(body)
    handlers = {"register_asset": register_asset, "register_release": register_release, "correct_metadata": correct_metadata,
                "withdraw": withdraw, "annotate_publication_update": annotate_publication_update}
    kind = request["kind"]
    if kind == "record_permission":
        reason = record_permission(working, data, policy)
    elif kind in handlers and kind in policy["transitions"]:
        reason = handlers[kind](working, data)
    else:
        reason = "pending_unrecognized_write"
    if reason:
        return state, reason
    working["revision"] += 1
    working["event_hashes"][event] = key_digest
    working["events"].append({"revision": working["revision"], "event_sha256": key_digest, "request": deepcopy(request)})
    return working, "recorded_in_fixture"


def lineage_affected(state, component):
    for ref in component.get("inputs", []):
        if withdrawn(state, ref):
            return True
        ancestor = owner_component(state, ref)
        if ancestor and lineage_affected(state, ancestor):
            return True
    return False


def assess_use(state, scope, permission_ids, as_of, policy):
    if not present(scope, policy["permissions"]["scope_keys"]) or scope.keys() != set(policy["permissions"]["scope_keys"]):
        return "pending_permission_scope"
    component = owner_component(state, scope)
    if not component or scope["action"] not in policy["permissions"]["per_role_actions"][component["role"]]:
        return "block_permission_scope_role"
    if withdrawn(state, scope):
        return "block_withdrawn_scope"
    if lineage_affected(state, component):
        return "pending_withdrawn_source_impact"
    point = timestamp(as_of)
    matching = [proof for proof in state["permissions"].values() if proof["scope"] == scope and point
                and max(timestamp(proof["valid_from"]), timestamp(proof["reviewed_at"])) <= point < timestamp(proof["valid_until"])]
    if any(proof["verdict"] == "deny" for proof in matching):
        return "block_permission_denied_or_conflict"
    if any(proof["verdict"] == "unknown" for proof in matching):
        return "pending_unresolved_permission"
    if not any(proof["permission_id"] in permission_ids and proof["verdict"] == "allow"
               and proof.get("conditions") == "verified_in_fixture" for proof in matching):
        return "pending_fresh_scoped_permission"
    if scope["action"] == "release_output" and component.get("inputs"):
        for upstream in component["inputs"]:
            source_scope = {**scope, **{key: upstream[key] for key in ("asset_id", "release_id", "component_id")}}
            decision = assess_use(state, source_scope, permission_ids, as_of, policy)
            if decision == "block_permission_denied_or_conflict":
                return "block_upstream_output_permission"
            if decision != "matched_in_fixture_for_independent_review":
                return "pending_upstream_output_permission"
    return "matched_in_fixture_for_independent_review"
