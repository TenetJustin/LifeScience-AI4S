"""Check common access policy field handling without evaluating real permissions."""

from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[2] / "01_research/phase_07a"
sys.path.insert(0, str(PHASE / "m1"))
from validate import M1Validator, original


def fixture(version):
    records = {key: [] for key in original.SCHEMA_TYPES}
    records["dataset"] = [{
        "id": "synthetic-distributed-asset", "schema_version": version,
        "title": "Synthetic controlled distribution", "asset_kind": "dataset",
        "identifiers": [{"scheme": "repository_key", "value": "synthetic-policy", "scope": "record", "authority": "Fixture"}],
        "source": {"name": "Fixture", "record_url": "https://example.invalid/synthetic-asset"},
        "distributions": [{"key": "limited-archive", "kind": "controlled_request",
                           "url": "https://example.invalid/access", "scope": "One specific synthetic bundle"}],
        "access_policy_ids": ["fixture-access-policy"],
    }]
    records["access_policy"] = [{
        "id": "fixture-access-policy", "schema_version": "0.1.0",
        "dataset_id": "synthetic-distributed-asset",
        "scope": {"kind": "distribution", "distribution_key": "limited-archive", "description": "Only this synthetic bundle"},
        "access_mode": "controlled",
        "observations": [{"status": "forbidden", "target": "https://example.invalid/access",
                          "checked_at": "2026-12-10T00:00:00Z", "method": "http_head", "http_status": 403}],
        "licenses": [{"label": "Synthetic terms", "uri": "https://example.invalid/terms"}],
        "restrictions": [{"action": "training", "determination": "conditional", "clause": "Fixture clause only",
                          "authority_url": "https://example.invalid/terms", "conditions": "Synthetic approval scope only"}],
    }]
    return {"profile": "internal", "records": records}


def verify_cases(validator, version):
    base = fixture(version)
    results = {}

    def case(name, expected, change=None):
        bundle = deepcopy(base)
        if change:
            change(bundle["records"])
        observed = sorted({issue["code"] for issue in validator.validate(bundle)})
        if observed != expected:
            raise ValueError(f"{version}/{name}: expected {expected}, observed {observed}")
        results[name] = observed

    def public_metadata_only(records):
        policy = records["access_policy"][0]
        policy.update(scope={"kind": "metadata", "description": "Public landing page only"}, access_mode="public")
        policy["observations"][0].update(status="accessible", target="https://example.invalid/synthetic-asset",
                                         http_status=200)
        del policy["licenses"], policy["restrictions"]

    case("controlled_policy_preserves_actual_403", [])
    case("public_metadata_without_payload_license_is_valid_internal_record", [], public_metadata_only)
    case("unknown_distribution", ["policy_distribution"], lambda records:
         records["access_policy"][0]["scope"].update(distribution_key="another-archive"))
    case("missing_conditional_terms", ["schema"], lambda records:
         records["access_policy"][0]["restrictions"][0].pop("conditions"))
    case("uncontrolled_action_token", ["schema"], lambda records:
         records["access_policy"][0]["restrictions"][0].update(action="anything"))
    case("metadata_scope_cannot_target_distribution", ["schema"], lambda records:
         records["access_policy"][0]["scope"].update(kind="metadata"))
    case("dataset_must_link_its_policy", ["policy_owner"], lambda records:
         records["dataset"][0].pop("access_policy_ids"))
    return results


def verify():
    editions = {"0.1.0": original.BundleValidator(PHASE / "phase07a_v0.1.0"), "0.2.0-m1": M1Validator()}
    left, right = (validator.schemas["access_policy"] for validator in editions.values())
    if left != right:
        raise ValueError("Common access policy design differs between editions")
    results = {name: verify_cases(validator, name) for name, validator in editions.items()}
    return {"common_policy_contract": True, "synthetic_checks": sum(map(len, results.values())),
            "checks": results, "real_access_or_training_permissions_granted": 0}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
