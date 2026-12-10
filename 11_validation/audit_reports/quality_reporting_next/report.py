#!/usr/bin/env python3
"""Summarize fixed-scope quality receipts without loading assets or contacting sources."""

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
DIGEST = re.compile(r"[0-9a-f]{64}")
POINTER = re.compile(r"(?:/(?:[^~/]|~[01])*)+")
CHECK_ORDER = ("records", "files", "version", "lifecycle")


def unique_fields(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"Duplicate JSON field {name!r}")
        result[name] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def digest(document):
    return sha256(json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def finding(code, state, locator=None):
    return {"code": code, "state": state, "locator": locator}


def summary(findings, coverage, policy):
    states = {item["state"] for item in findings}
    if "fail" in states:
        status = "fail"
    elif states:
        status = "unknown"
    else:
        status = "pass"
    return {
        "status": status, "severity": policy["severity"][status], "coverage": coverage,
        "findings": [{**item, "severity": policy["severity"][item["state"]]} for item in findings],
    }


def record_check(native, policy):
    rows, observed, expected = native.get("findings"), native.get("inspected_rows"), native.get("expected_rows")
    findings = []
    if type(expected) is not int or type(observed) is not int or expected <= 0 or not 0 <= observed <= expected:
        return summary([finding("record_denominator_unresolved", "unknown")], None, policy)
    if not isinstance(rows, list):
        return summary([finding("record_findings_unavailable", "unknown")], None, policy)
    declared = {code: state for state, codes in policy["record_findings"].items() for code in codes}
    assessed_row_numbers = set()
    for row in rows:
        if (not isinstance(row, dict) or type(row.get("row")) is not int or not 1 <= row["row"] <= observed
                or not isinstance(row.get("field"), str) or not isinstance(row.get("code"), str)):
            findings.append(finding("record_finding_outside_inspected_scope", "unknown"))
            continue
        code = row["code"]
        state = declared.get(code, "unknown")
        findings.append(finding(code, state, f"row:{row['row']}/field:{row['field']}"))
        assessed_row_numbers.add(row["row"])
    if observed != expected:
        findings.append(finding("record_coverage_incomplete", "unknown"))
    return summary(findings, {
        "unit": "row", "expected": expected, "inspected": observed,
        "clean_rows_within_inspected_scope": observed - len(assessed_row_numbers),
        "uninspected": expected - observed,
    }, policy)


def file_check(native, target, policy):
    expected, receipts = native.get("expected_file_ids"), native.get("receipts")
    if (not isinstance(expected, list) or not expected or not all(isinstance(key, str) and key for key in expected)
            or len(set(expected)) != len(expected) or not isinstance(receipts, list)):
        return summary([finding("file_inventory_unresolved", "unknown")], None, policy)
    available = {}
    findings = []
    for item in receipts:
        if not isinstance(item, dict) or not isinstance(item.get("file_id"), str):
            findings.append(finding("file_receipt_unresolved", "unknown"))
            continue
        identifier = item["file_id"]
        if identifier not in expected or item.get("asset_id") != target["asset_id"] or item.get("release_id") != target["release_id"]:
            findings.append(finding("file_outside_pinned_identity", "fail", identifier))
            continue
        if identifier in available:
            findings.append(finding("duplicate_file_receipt", "fail", identifier))
            continue
        state = item.get("status")
        if (state == "verified_byte_match" and type(item.get("observed_bytes")) is int and item["observed_bytes"] >= 0
                and DIGEST.fullmatch(str(item.get("observed_sha256", "")))):
            available[identifier] = "verified"
        else:
            available[identifier] = "unverified"
            code = state if isinstance(state, str) and state != "verified_byte_match" else "file_byte_observation_unresolved"
            findings.append(finding(code, "fail" if code in policy["file_failures"] else "unknown", identifier))
    for identifier in sorted(set(expected) - available.keys()):
        findings.append(finding("expected_file_receipt_missing", "unknown", identifier))
    return summary(findings, {
        "unit": "file", "expected": len(expected), "inspected": len(available),
        "verified": sum(state == "verified" for state in available.values()),
        "uninspected": len(expected) - len(available), "expected_file_ids": sorted(expected),
    }, policy)


def version_check(native, files, policy):
    state = native.get("status")
    if not isinstance(state, str):
        return summary([finding("version_decision_unavailable", "unknown")], None, policy)
    if state in ("manifest_update_ready", "already_applied"):
        if files["status"] != "pass":
            return summary([finding("version_waits_for_release_scoped_fixity", "unknown")], None, policy)
        pinned_hash = native.get("target_manifest_sha256")
        file_ids = native.get("target_file_ids")
        if (not isinstance(file_ids, list) or not all(isinstance(key, str) for key in file_ids)
                or not isinstance(pinned_hash, str) or not DIGEST.fullmatch(pinned_hash)):
            return summary([finding("version_manifest_identity_unresolved", "unknown")], None, policy)
        if sorted(file_ids) != files["coverage"]["expected_file_ids"]:
            return summary([finding("version_and_file_inventory_disagree", "fail")], None, policy)
        return summary([], {"target_manifest_sha256": pinned_hash, "native_decision": state}, policy)
    return summary([finding(state, "fail" if state in policy["version_failures"] else "unknown")], None, policy)


def in_scope(scope, component):
    kind, value = scope
    return (kind == "whole" or component == "whole"
            or kind == "metadata" and component == "metadata"
            or kind == "component" and value == component)


def legal_scope(scope):
    if not isinstance(scope, list) or len(scope) != 2 or not all(isinstance(item, str) for item in scope):
        return False
    kind, value = scope
    if kind == "whole":
        return value == ""
    if kind == "component":
        return bool(value.strip())
    return kind == "metadata" and POINTER.fullmatch(value) is not None


def lifecycle_check(native, target, as_of, policy):
    if not isinstance(native.get("applied"), list) or not isinstance(native.get("pending_review"), list):
        return summary([finding("lifecycle_observations_missing", "unknown")], None, policy)
    findings = [
        finding("lifecycle_scope_or_notice_pending", "unknown", item.get("notice_id") if isinstance(item, dict) else None)
        for item in native["pending_review"]
    ]
    if native.get("scan_complete") is not True:
        findings.append(finding("lifecycle_scan_coverage_unverified", "unknown"))
    if native.get("scan_through") != as_of:
        findings.append(finding("lifecycle_scan_time_mismatch", "unknown"))
    record = f"dataset/{target['asset_id']}/{target['release_id']}"
    for event in native["applied"]:
        if (not isinstance(event, dict) or not isinstance(event.get("downstream"), list)
                or not isinstance(event.get("target"), str) or not isinstance(event.get("notice_id"), str)):
            findings.append(finding("lifecycle_event_unresolved", "unknown"))
            continue
        if event.get("target") == record and not legal_scope(event.get("scope")):
            findings.append(finding("lifecycle_scope_unresolved", "unknown", event.get("notice_id")))
            continue
        if event.get("target") == record and in_scope(event["scope"], target["component_id"]):
            action = event.get("registry_action")
            findings.append(finding(action if isinstance(action, str) and action else "lifecycle_action_unresolved",
                                    "fail" if action in policy["lifecycle_failures"] else "unknown", event.get("notice_id")))
        for dependency in event["downstream"]:
            if (not isinstance(dependency, list) or len(dependency) != 3 or not legal_scope(dependency[2])
                    or not all(isinstance(part, str) for part in dependency[:2])):
                findings.append(finding("lifecycle_dependency_unresolved", "unknown"))
                continue
            action, affected, scope = dependency
            if affected == record and in_scope(scope, target["component_id"]):
                findings.append(finding(action, "fail" if action in policy["lifecycle_failures"] else "unknown",
                                        event.get("notice_id")))
    return summary(findings, {"complete_scan_declared": native.get("scan_complete") is True}, policy)


def checks(packet, policy):
    if not isinstance(packet, dict) or packet.get("scope") != policy["scope"]:
        raise ValueError("Expected a local synthetic receipt packet")
    target = packet.get("target")
    if not isinstance(target, dict) or set(target) != {"asset_id", "release_id", "component_id", "purpose"} or not all(
            isinstance(value, str) and value.strip() for value in target.values()):
        raise ValueError("A fixed asset, release, component and purpose are required")
    captured_at = packet.get("as_of")
    if not isinstance(captured_at, str) or datetime.fromisoformat(captured_at).utcoffset() is None:
        raise ValueError("A fixed as-of timestamp and UTC offset are required")
    observations = packet.get("observations")
    if not isinstance(observations, dict):
        raise ValueError("Observations must be keyed by check")

    required = policy["required_checks"]
    if set(required) != set(CHECK_ORDER):
        raise ValueError("Unexpected required check configuration")
    ratings = {}
    for name in CHECK_ORDER:
        rule = required[name]
        observation = observations.get(name)
        evidence = observation.get("evidence") if isinstance(observation, dict) else None
        native = observation.get("native_result") if isinstance(observation, dict) else None
        expected = observation.get("native_sha256") if isinstance(observation, dict) else None
        provenance = {"metric": rule["metric"], "rule_version": rule["rule_version"], "evidence": evidence}
        if not isinstance(observation, dict):
            value = summary([finding("check_receipt_missing", "unknown")], None, policy)
        elif observation.get("scope") != target or observation.get("rule_version") != rule["rule_version"]:
            value = summary([finding("check_scope_or_rule_version_mismatch", "unknown")], None, policy)
        elif not isinstance(evidence, dict) or not all(isinstance(evidence.get(key), str) and evidence[key].strip()
                                                       for key in ("evidence_id", "locator")):
            value = summary([finding("check_evidence_missing", "unknown")], None, policy)
        elif not isinstance(native, dict) or expected != digest(native):
            value = summary([finding("check_receipt_missing_or_hash_mismatched", "unknown")], None, policy)
        else:
            provenance["native_sha256"] = expected
            if name == "records":
                value = record_check(native, policy)
            elif name == "files":
                value = file_check(native, target, policy)
            elif name == "version":
                value = version_check(native, ratings["files"], policy)
            else:
                value = lifecycle_check(native, target, captured_at, policy)
        ratings[name] = {**provenance, **value}
    counts = Counter(outcome["status"] for outcome in ratings.values())
    status = "fail" if counts["fail"] else "unknown" if counts["unknown"] else "pass"
    return {
        "policy_version": policy["policy_version"], "rule_baseline": policy["baseline"], "scope": policy["scope"],
        "method_source_ids": policy["method_sources"],
        "as_of": captured_at, "target": target, "status": status, "required_check_count": len(ratings),
        "counts": {key: counts[key] for key in ("pass", "fail", "unknown")}, "checks": ratings,
        "production_gate_approval": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, help="Local synthetic receipt packet in JSON")
    args = parser.parse_args()
    try:
        result = checks(read(args.packet), read(HERE / "report_policy.json"))
    except (ValueError, OSError) as error:
        result = {"status": "unknown", "error": {"code": "local_packet_unavailable_or_invalid", "reason": str(error)},
                  "production_gate_approval": False}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "pass" else 1)
