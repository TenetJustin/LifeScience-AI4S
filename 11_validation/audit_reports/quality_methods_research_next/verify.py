"""Calculate attributable review coverage without discarding unknown or adverse observations."""

from collections import Counter
import json
from pathlib import Path


STATES = {"pass", "fail", "unknown", "not_applicable"}


def summarize(units, inspected_rows):
    if len(units) != len(set(units)):
        raise ValueError("target denominator repeats an observation unit")
    target = set(units)
    dispositions = {}
    for row in inspected_rows:
        unit, verdict = row["unit"], row["verdict"]
        if unit not in target or unit in dispositions or verdict not in STATES:
            raise ValueError("unbound, repeated or invalid review result")
        if not row.get("evidence_locator") or verdict == "not_applicable" and not row.get("reason"):
            verdict = "unknown"
        dispositions[unit] = verdict

    summary = Counter(dispositions.get(unit, "unknown") for unit in units)
    applicable = len(units) - summary["not_applicable"]
    known = summary["pass"] + summary["fail"]
    if not applicable:
        status = "not_evaluable"
    elif summary["fail"]:
        status = "criterion_failed"
    elif summary["unknown"]:
        status = "criterion_evidence_pending"
    else:
        status = "criterion_supported_in_inspected_scope"
    return {
        "scope_count": len(units), "applicable_count": applicable,
        "dispositions": {key: summary[key] for key in sorted(STATES)},
        "known_fraction": {"numerator": known, "denominator": applicable} if applicable else None,
        "confirmed_pass_fraction": {"numerator": summary["pass"], "denominator": applicable} if applicable else None,
        "status": status,
    }


def run_checks():
    def row(unit, verdict, evidence="fixture/field", reason=None):
        return {"unit": unit, "verdict": verdict, "evidence_locator": evidence, "reason": reason}

    cases = [
        ("full_closed_scope", ["a", "b"], [row("a", "pass"), row("b", "pass")],
         ("criterion_supported_in_inspected_scope", 2, 0)),
        ("unknown_units_kept_in_denominator", ["a", "b"], [row("a", "pass")],
         ("criterion_evidence_pending", 2, 1)),
        ("explicit_unknown", ["a"], [row("a", "unknown")], ("criterion_evidence_pending", 1, 1)),
        ("invalid_exclusion_without_reason", ["a"], [row("a", "not_applicable")],
         ("criterion_evidence_pending", 1, 1)),
        ("no_exclusion_without_evidence", ["a"], [row("a", "not_applicable", None, "fixture")],
         ("criterion_evidence_pending", 1, 1)),
        ("verified_exclusion", ["a", "b"], [row("a", "pass"), row("b", "not_applicable", reason="fixture criterion scope")],
         ("criterion_supported_in_inspected_scope", 1, 0)),
        ("no_applicable_observations", ["a"], [row("a", "not_applicable", reason="fixture criterion scope")],
         ("not_evaluable", 0, 0)),
        ("fail_and_unknown_visible", ["a", "b", "c"], [row("a", "pass"), row("b", "fail")],
         ("criterion_failed", 3, 1)),
        ("undocumented_pass", ["a"], [row("a", "pass", None)], ("criterion_evidence_pending", 1, 1)),
    ]
    results = {}
    for key, population, rows, expected in cases:
        result = summarize(population, rows)
        actual = (result["status"], result["applicable_count"], result["dispositions"]["unknown"])
        if actual != expected:
            raise ValueError(f"{key}: {actual}")
        results[key] = result
    for name, units, rows in (
        ("duplicated_scope", ["a", "a"], []),
        ("duplicated_inspection", ["a"], [row("a", "pass"), row("a", "pass")]),
        ("unbound_observation", ["a"], [row("b", "pass")]),
    ):
        try:
            summarize(units, rows)
        except ValueError:
            results[name] = "rejected"
        else:
            raise ValueError(f"{name}: invalid scope accepted")
    sources = json.loads(Path(__file__).with_name("source_receipts.json").read_text(encoding="utf-8"))
    if sum(r["http_status"] == 200 for r in sources) != 6:
        raise ValueError("six source records required")
    return {"source_count": len(sources), "synthetic_checks": len(results), "cases": results,
            "real_assets_reviewed": 0, "aggregate_admission_decisions": 0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
