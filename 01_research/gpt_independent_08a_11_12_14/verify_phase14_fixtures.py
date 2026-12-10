"""Verify the synthetic arithmetic examples in the Phase 14 research protocol."""

from collections import Counter
from itertools import permutations
import json
from math import ceil, isclose, log2, sqrt
from pathlib import Path
from statistics import NormalDist, median


def ranking_metrics(fixture):
    qrels = fixture["qrels"]
    ranking = fixture["ranking"]
    cutoff = fixture["k"]
    if len(set(ranking)) != len(ranking):
        raise ValueError("duplicate_rank_key")
    if any(key not in qrels for key in ranking[:cutoff]):
        raise ValueError("missing_judgment")

    def discounted_sum(grades):
        return sum(grade / log2(rank + 1) for rank, grade in enumerate(grades, 1))

    grades = [qrels[key] for key in ranking[:cutoff]]
    ideal = discounted_sum(sorted(qrels.values(), reverse=True)[:cutoff])
    relevant_count = sum(grade >= 2 for grade in qrels.values())
    return {
        "ndcg": discounted_sum(grades) / ideal if ideal else None,
        "recall_pool": sum(grade >= 2 for grade in grades) / relevant_count if relevant_count else None,
    }


def agreement_alpha(fixture):
    coincidences = Counter()
    for unit in fixture["units"]:
        judgments = [grade for grade in unit if grade is not None]
        if len(judgments) < 2:
            continue
        weight = 1 / (len(judgments) - 1)
        for first, second in permutations(judgments, 2):
            coincidences[first, second] += weight

    margins = Counter()
    for (first, _), count in coincidences.items():
        margins[first] += count
    total = sum(margins.values())
    if total < 2:
        return None

    def squared_distance(first, second):
        if first == second:
            return 0
        if fixture["metric"] == "nominal_alpha":
            return 1
        low, high = sorted((first, second))
        between = sum(count for grade, count in margins.items() if low < grade < high)
        return (between + (margins[low] + margins[high]) / 2) ** 2

    observed = sum(count * squared_distance(*pair) for pair, count in coincidences.items()) / total
    expected = sum(
        margins[first] * margins[second] * squared_distance(first, second)
        for first, second in permutations(margins, 2)
    ) / (total * (total - 1))
    return 1 - observed / expected if expected else None


def wilson_95(fixture):
    trials = fixture["trials"]
    rate = fixture["successes"] / trials
    z_score = NormalDist().inv_cdf(0.975)
    scale = 1 + z_score ** 2 / trials
    center = (rate + z_score ** 2 / (2 * trials)) / scale
    radius = z_score * sqrt(rate * (1 - rate) / trials + z_score ** 2 / (4 * trials ** 2)) / scale
    return {"lower": center - radius, "upper": center + radius}


def zero_failure_upper_95(fixture):
    return 1 - 0.05 ** (1 / fixture["trials"])


def maintenance_metrics(fixture):
    events = fixture["events"]
    minutes = sorted(event["minutes"] for event in events)
    impacted = {key for event in events for key in event["impacted_version_keys"]}
    return {
        "median_minutes": median(minutes),
        "p90_minutes": minutes[ceil(0.9 * len(minutes)) - 1],
        "hours_per_100_impacted_versions": 100 * sum(minutes) / (60 * len(impacted)),
    }


def matches_result(actual, expected):
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(matches_result(actual[key], value) for key, value in expected.items())
    if expected is None:
        return actual is None
    return actual is not None and isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)


def main():
    protocol_path = Path(__file__).with_name("evaluation-protocol.json")
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    calculators = {
        "ranking": ranking_metrics,
        "nominal_alpha": agreement_alpha,
        "ordinal_alpha": agreement_alpha,
        "wilson_95": wilson_95,
        "zero_failure_upper_95": zero_failure_upper_95,
        "maintenance": maintenance_metrics,
    }
    fixtures = protocol["arithmetic_fixtures"]
    if not fixtures or len({fixture["id"] for fixture in fixtures}) != len(fixtures):
        raise ValueError("Expected nonempty fixture set with unique IDs")

    results = []
    for fixture in fixtures:
        row = {"id": fixture["id"]}
        try:
            actual = calculators[fixture["metric"]](fixture)
        except ValueError as error:
            row["error"] = str(error)
            row["passed"] = row["error"] == fixture.get("expected_error")
        else:
            row["actual"] = actual
            row["passed"] = "expected" in fixture and matches_result(actual, fixture["expected"])
        results.append(row)

    passed = sum(row["passed"] for row in results)
    print(json.dumps({"scope": "synthetic_arithmetic_only", "passed": passed, "total": len(results), "results": results}, indent=2))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
