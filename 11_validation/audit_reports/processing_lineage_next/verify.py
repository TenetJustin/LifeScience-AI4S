"""Replay a small processing trace against a separately pinned source manifest."""

import csv
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
SHA256 = re.compile(r"[a-f0-9]{64}")


def digest(data):
    return sha256(data).hexdigest()


def trace(package, manifest):
    nodes = {node["id"]: node for node in package["entities"]}
    activities = {activity["id"]: activity for activity in package["activities"]}
    if len(nodes) != len(package["entities"]) or len(activities) != len(package["activities"]):
        raise ValueError("duplicate identifier")
    if not nodes or not activities or not manifest:
        raise ValueError("empty lineage scope")
    produced = {}
    for activity in activities.values():
        if not SHA256.fullmatch(activity.get("config_sha256", "")) or not all(
            activity.get(key) for key in ("agent", "code_version", "observed_at")
        ):
            raise ValueError("unbound activity context")
        if not activity["uses"] or not activity["generates"]:
            raise ValueError("activity missing input or output scope")
        for output in activity["generates"]:
            if output not in nodes or nodes[output]["kind"] != "derived" or output in produced:
                raise ValueError("invalid or ambiguous output producer")
            produced[output] = activity["id"]
        if any(source not in nodes for source in activity["uses"]):
            raise ValueError("unresolved input entity")

    visited = {}

    def origins(identifier, path):
        if identifier in path:
            raise ValueError("cyclic provenance")
        if identifier in visited:
            return visited[identifier]
        node = nodes[identifier]
        if not node["locator"] or not SHA256.fullmatch(node["sha256"]):
            raise ValueError("unresolved observation locator or artifact digest")
        if node["kind"] == "raw":
            reference = manifest.get(identifier)
            keys = ("asset", "release", "locator", "sha256")
            if not reference or not reference.get("evidence") or any(reference[k] != node[k] for k in keys):
                raise ValueError("source identity or digest not corroborated")
            result = {identifier}
        elif node["kind"] == "derived":
            activity = activities.get(produced.get(identifier))
            if not activity:
                raise ValueError("derived entity has no producer")
            result = set()
            for source in activity["uses"]:
                result.update(origins(source, path | {identifier}))
        else:
            raise ValueError("unknown lineage role")
        visited[identifier] = result
        return result

    for identifier in nodes:
        origins(identifier, set())
    return {item: sorted(visited[item]) for item in sorted(produced)}


def fixture():
    raw_text = b"station,day,temperature_kelvin\nfixture-1,day-1,283.15\nfixture-1,day-2,285.15\n"
    for_digests = [raw_text, raw_text]
    values = [
        str(Decimal(row["temperature_kelvin"]) - Decimal("273.15"))
        for row in csv.DictReader(StringIO(raw_text.decode()))
    ]
    means = str(sum(map(Decimal, values)) / len(values))
    for_digests.extend(item.encode() for item in (*values, means))
    artifacts = dict(zip(("raw-1", "raw-2", "normalized-1", "normalized-2", "summary"), for_digests))
    locators = ("row:2", "row:3", "/observations/0", "/observations/1", "/mean_celsius")
    facts = {}
    for (identifier, content), locator in zip(artifacts.items(), locators):
        facts[identifier] = {"id": identifier, "kind": "raw" if identifier.startswith("raw") else "derived",
                             "asset": "fixture-station-series", "release": "fixture-1",
                             "locator": locator, "sha256": digest(content)}

    def action(identifier, uses, generates, configuration):
        return {"id": identifier, "uses": uses, "generates": generates, "code_version": "fixture-1",
                "observed_at": "2026-12-11T00:00:00Z", "agent": "synthetic executor",
                "config_sha256": digest(configuration.encode())}

    package = {"entities": list(facts.values()), "activities": [
        action("normalizer-1", ["raw-1"], ["normalized-1"], "kelvin-to-celsius"),
        action("normalizer-2", ["raw-2"], ["normalized-2"], "kelvin-to-celsius"),
        action("aggregator", ["normalized-1", "normalized-2"], ["summary"], "decimal-arithmetic-mean"),
    ]}
    manifest = {key: {**facts[key], "evidence": "fixture independent source manifest"} for key in ("raw-1","raw-2")}
    return package, manifest, {"normalized_celsius": values, "mean_celsius": means}


def run_checks():
    package, manifest, transformed = fixture()
    actual = trace(package, manifest)
    if actual != {"normalized-1":["raw-1"], "normalized-2":["raw-2"], "summary":["raw-1","raw-2"]}:
        raise ValueError("lineage does not reach both pinned source observations")
    if transformed != {"normalized_celsius":["10.00","12.00"],"mean_celsius":"11.00"}:
        raise ValueError("deterministic transformation output mismatch")

    def entity(value, field):
        alter = deepcopy(package)
        alter["entities"][0][field] = value
        return alter

    def activity(index, field, value):
        alter = deepcopy(package)
        alter["activities"][index][field] = value
        return alter

    negatives = [
        ("same_bytes_wrong_release", entity("fixture-2", "release"), "source identity or digest not corroborated"),
        ("wrong_source_locator", entity("row:99", "locator"), "source identity or digest not corroborated"),
        ("wrong_source_digest", entity("b"*64, "sha256"), "source identity or digest not corroborated"),
        ("unbound_input", activity(0,"uses",["absent"]), "unresolved input entity"),
        ("cyclic_chain", activity(0,"uses",["summary"]), "cyclic provenance"),
        ("two_producers", activity(1,"generates",["normalized-1"]), "invalid or ambiguous output producer"),
        ("missing_configuration", activity(0,"config_sha256",""), "unbound activity context"),
        ("unpublished_derived_node", {**package,"activities":package["activities"][:-1]}, "derived entity has no producer"),
    ]
    outcomes = {}
    for name, item, expected in negatives:
        try:
            trace(item, manifest)
        except ValueError as error:
            if str(error) != expected:
                raise
            outcomes[name] = str(error)
        else:
            raise ValueError(f"{name}: invalid chain accepted")
    receipts = json.loads((HERE/"source_receipts.json").read_text(encoding="utf-8"))
    if sum(r["http_status"] == 200 for r in receipts) != 4:
        raise ValueError("required primary standards are missing")
    return {"fixture_derived_values":transformed,"raw_observations_for_derived":actual,
            "rejected_cases":outcomes,"real_science_assets_read":0,"real_uses_or_admissions_approved":0}


if __name__ == "__main__":
    print(json.dumps(run_checks(), ensure_ascii=False, indent=2))
