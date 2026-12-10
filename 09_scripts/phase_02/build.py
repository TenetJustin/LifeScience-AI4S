"""Build the independent Phase 02 review and reconcile the visible GPT checks."""
from collections import Counter
import argparse
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import re
import gzip
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "02_taxonomy/phase_02"
RESEARCH = ROOT / "12_logs/gpt_research/phase_02_chat_export.md"
LOG = ROOT / "12_logs/codex_execution/phase_02"
EVIDENCE = ROOT / "07_evidence/phase_02"
AUDIT = ROOT / "11_validation/audit_reports/phase_02_integrity.json"
SCHEMES = "ABCDE"
SPECIAL = {"A00", "B00", "B07", "C00", "C09", "D00", "E00"}
RELATIONS = {
    "equivalent": "双方在声明共同轴和适用范围后外延一致",
    "contains": "左侧候选主题覆盖右侧标准主题，并有其他经说明的成员范围",
    "contained_by": "左侧候选主题是右侧标准主题的一部分",
    "overlaps": "有可说明的共有主题，且双方各有独立范围",
    "related": "存在主题关系，成员判据或分类实体不同，不推导外延关系",
}
PRIMARY_RESEARCH = "GPT-PHASE02"


def load(path):
    return json.loads(path.read_text())


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def tsv(name):
    with (BASE / name).open(newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", strict=True))
    require(not any(None in row or None in row.values() for row in rows), f"Invalid TSV: {name}")
    return rows


def require(condition, message):
    if not condition:
        raise ValueError(message)


def candidates(research):
    exclusions = dict(line.split("\t") for line in (BASE / "category_exclusions.tsv").read_text().splitlines())
    bounds_e = {code: (include, exclude) for code, include, exclude in re.findall(
        r"^\| (E(?:0[0-6])) \| ([^|]+?) \| ([^|]+?) \|$", research.split("## 10.2")[1], re.M)}
    schemes = {}
    for scheme, title, block in re.findall(
        r"^## 方案 ([A-E])｜([^\n]+)\n(.*?)(?=^---$)", research, re.M | re.S
    ):
        basis = re.search(r"分类依据.*?：(?:\\\*\\\*)?\s*(.+)", block)[1]
        categories = []
        for code, label, scope in re.findall(r"^\| ([A-E]\d{2}) \| ([^|]+?) \| ([^|]+?) \|$", block, re.M):
            include, exclude = bounds_e[code] if scheme == "E" else (scope, exclusions[code])
            categories.append({
                "candidate_id": code, "label": label, "definition": scope, "includes": include,
                "excludes": exclude, "special_cataloguing": code in SPECIAL,
                "boundary_source": PRIMARY_RESEARCH if scheme == "E" else "GPT 研究收录范围 / Codex 分界补充",
                "source_locator": f"方案 {scheme} 候选表" + (" / §10.2" if scheme == "E" else ""),
            })
        schemes[scheme] = {"scheme": scheme, "name": title, "basis": basis,
                           "research_evidence_id": PRIMARY_RESEARCH, "categories": categories}
    require({k: len(v["categories"]) for k, v in schemes.items()} ==
            dict(zip(SCHEMES, (11, 8, 10, 7, 7))), "Unexpected candidate taxonomy")
    require(all(v["basis"] for v in schemes.values()), "Missing taxonomy basis")
    return schemes


def assets():
    attempts = {}
    for path in sorted(LOG.glob("capture-*.json")):
        for attempt in load(path)["attempts"]:
            attempts[attempt["id"]] = attempt
    rows = {}
    for row in tsv("asset_input.tsv"):
        aid = row["asset_id"]
        require(aid not in rows, f"Duplicate asset: {aid}")
        ids = ["P02-SRC-" + value for value in row["evidence_ids"].split(",")]
        require(all(attempts[eid]["status"] == "saved" for eid in ids), f"Missing source for asset {aid}")
        row.update(evidence_ids=ids, primary_source_url=attempts[ids[0]]["request_url"],
                   retrieved_at=attempts[ids[0]]["finished_at"],
                   published_on=row["published_on"] or None, version=row["version"] or None,
                   cohort="baseline" if int(aid) <= 24 else "supplement")
        require(all(row[k] for k in ("locator", "identifier", "limitation", "boundary", "content")),
                f"Incomplete asset review: {aid}")
        rows[aid] = row
    require(set(rows) == {f"{i:02d}" for i in range(1, 31)}, "Missing baseline or supplement assets")
    return rows


def assignments(registered, categories, evaluation):
    rows = []
    seen = set()
    for item in tsv("review_input.tsv"):
        aid = item["asset_id"]
        require(aid not in seen, f"Duplicate classification row: {aid}")
        seen.add(aid)
        asset = registered[aid]
        for scheme in SCHEMES:
            codes, rationale = item[scheme].split("|", 1)
            special = codes.startswith("*")
            first, *alternatives = codes.removeprefix("*").split(",")
            require(all(code in categories and code.startswith(scheme) for code in [first, *alternatives]),
                    f"Unknown assignment code for {aid}: {codes}")
            require(bool(rationale) and len(set([first, *alternatives])) == len(alternatives) + 1,
                    f"Missing rationale or duplicate alternative: {aid}/{scheme}")
            require(special == (first in SPECIAL) and (not special or not alternatives),
                    f"Invalid special case: {aid}/{scheme}")
            pending_identity = aid == "24"
            gpt = evaluation["reported_visible_cases_E"].get(aid) if scheme == "E" else None
            rows.append({
                "asset_id": aid, "cohort": asset["cohort"], "scheme": scheme,
                "situation": "special" if special else "competing" if alternatives else "direct",
                "primary_candidate": None if pending_identity else first,
                "trial_candidate": first, "competing_candidates": alternatives, "rationale": rationale,
                "confidence_status": "pending_source_identity" if pending_identity else asset["status"],
                "evidence_ids": asset["evidence_ids"],
                "gpt_visible_candidate": gpt["category"] if gpt else None,
                "gpt_locator": gpt["section"] if gpt else None,
                "case_comparison": ("agrees_on_candidate" if gpt["category"] == first else "candidate_disagreement")
                    if gpt else "original_row_unavailable",
            })
    require(seen == set(registered), "The asset/assignment sets differ")
    require(Counter(r["cohort"] for r in rows) == {"baseline": 120, "supplement": 30},
            "Unexpected matrix coverage")
    return rows


def mappings(categories):
    raw = ROOT / "01_research/classification_standards/normalized/nodes.jsonl"
    official = {row["id"]: row for row in map(json.loads, raw.read_text().splitlines())}
    rows = []
    for item in tsv("mapping_input.tsv"):
        node = official[item["external_id"]]
        relation = item["relation"]
        require(item["candidate"] in categories and relation in RELATIONS and item["scope"],
                f"Invalid mapping {item}")
        rows.append({
            **item, "external_system": node["system"], "external_code": node["source_code"],
            "external_version": node["version"], "external_label": node["label"],
            "external_definition": node.get("definition"), "external_locator": node["locator"],
            "evidence_ids": [PRIMARY_RESEARCH, node["evidence_id"]],
            "status": "candidate_semantic_mapping_pending_scientific_review",
        })
    require(len({(r["candidate"], r["external_id"]) for r in rows}) == len(rows), "Duplicate mapping pair")
    require({r["external_system"] for r in rows} ==
            {"ANZSRC-FOR", "GB-T-13745", "NSFC", "OECD-FORD"}, "Missing required source system")
    expected = {(code, system) for code in categories if code.startswith("E") and code != "E00"
                for system in ("ANZSRC-FOR", "GB-T-13745", "NSFC", "OECD-FORD")}
    expected.remove(("E05", "GB-T-13745"))
    require(expected <= {(r["candidate"], r["external_system"]) for r in rows}, "E mapping coverage changed")
    return rows


def tally(rows, cohort, scheme, omit_pending=False):
    selected = [r for r in rows if r["cohort"] == cohort and r["scheme"] == scheme
                and (not omit_pending or r["primary_candidate"] is not None)]
    counts = Counter(r["situation"] for r in selected)
    return {**{s: counts[s] for s in ("direct", "competing", "special")},
            "n": len(selected), "direct_percent": round(counts["direct"] * 100 / len(selected), 1),
            "pending_identity_trials": sum(r["primary_candidate"] is None for r in selected)}


def verify_reported_aggregates(research, cfg):
    stress = research.split("## 5.3 ", 1)[1].split("# 六、", 1)[0]
    for label, field in (("直接归属", "direct"), ("竞争归属", "competing"),
                         ("特殊编目", "special"), ("直接归属率", "rate_pct")):
        cells = re.search(rf"^\| {label} \| (.+) \|$", stress, re.M)[1].split(" | ")
        reported = [float(cell.replace("*", "").replace("%", "")) for cell in cells]
        require(reported == [cfg["reported_aggregate"][s][field] for s in SCHEMES],
                f"GPT research transcription differs: {label}")
    base = research.split("## 9.3 ", 1)[1].split("## 9.4 ", 1)[0]
    scores = {scheme: int(score) for scheme, score in
              re.findall(r"^\| ([A-E]) [^|]+ \| \**(\d+)\** \|", base, re.M)}
    require(scores == {s: cfg["reported_aggregate"][s]["score"] for s in SCHEMES},
            "GPT published composite score transcription differs")
    criteria = research.split("## 9.1 ", 1)[1].split("## 9.2 ", 1)[0]
    default_weights = list(map(int, re.findall(r"\| (\d+)% \|", criteria)))
    require(default_weights == cfg["scenarios"]["base"], "GPT default weight transcription differs")


def weighting(values):
    require(len(values) == 8 and all(x >= 0 for x in values) and sum(values) > 0, "Invalid weights")
    return [Fraction(x, sum(values)) for x in values]


def score(scores, weights):
    return sum(20 * x * w for x, w in zip(scores, weights, strict=True))


def scenario(matrix, values):
    weights = weighting(values)
    result = {s: score(scores, weights) for s, scores in matrix.items()}
    return {"weights_pct": [round(float(100 * w), 4) for w in weights],
            "scores": {s: round(float(x), 4) for s, x in result.items()},
            "A_minus_E": round(float(result["A"] - result["E"]), 4),
            "highest": [s for s, value in result.items() if value == max(result.values())]}


def evaluation_result(rows, config):
    baseline = {s: tally(rows, "baseline", s) for s in SCHEMES}
    stricter = {s: tally(rows, "baseline", s, True) for s in SCHEMES}
    supplemental = {s: tally(rows, "supplement", s) for s in SCHEMES}
    measure = {}
    for s in SCHEMES:
        r = stricter[s]
        ratio = Fraction(r["direct"], r["n"])
        unique_score = 1 + sum(ratio >= cut for cut in map(Fraction, ["1/5", "7/20", "1/2", "13/20"]))
        measure[s] = dict(config["reviewed_ordinal_scores"][s])
        measure[s]["unique_assignment"] = [unique_score, f"已确认资产的直接归属比例 {r['direct']}/{r['n']} 按预置阈值折算。"]
    matrix = {s: [data[k][0] for k in config["criteria"]] for s, data in measure.items()}
    cases = {s: scenario(matrix, values) for s, values in config["scenarios"].items()}
    revised = {**matrix, "E": [matrix["E"][0], matrix["E"][1] - 1, *matrix["E"][2:]]}
    cases["E_hierarchy_minus_one"] = scenario(revised, config["scenarios"]["base"])
    for i, criterion in enumerate(config["criteria"]):
        weights = config["scenarios"]["base"].copy()
        weights[i] = 0
        cases[f"omit_{criterion}"] = scenario(matrix, weights)
    cross = []
    start, end = (config["scenarios"][name] for name in ("base", "search_standards_codex"))
    for pct in range(101):
        weights = [x * (100 - pct) + y * pct for x, y in zip(start, end)]
        cross.append({"percent_of_search_weights": pct, **scenario(matrix, weights)})
    compare = {}
    for s, original in config["reported_aggregate"].items():
        n = sum(original[key] for key in ("direct", "competing", "special"))
        require(n == 24 and round(original["direct"] / n * 100, 1) == original["rate_pct"],
                f"GPT aggregate arithmetic fails: {s}")
        compare[s] = {key: baseline[s][key] - original[key] for key in ("direct", "competing", "special")}
    # Count all compatible integer inputs. These are mathematical possibilities, never reconstructed source scores.
    base_weights = weighting(config["scenarios"]["base"])
    base_units = [int(w * 20) for w in base_weights]
    compatible = {}
    for s in ("A", "E"):
        reported = config["reported_sensitivity_A_E"]
        compatible[s] = sum(
            sum(row) == 32 and sum(w * x for w, x in zip(base_units, row)) == reported["base"][s]
            and (s == "A" or row[1] == 4) for row in product(range(1, 6), repeat=8)
        )
    delta = 20 * base_weights[1]
    require(83 - delta == 79, "GPT hierarchy sensitivity arithmetic fails")
    return {
        "baseline_including_trial": baseline, "baseline_excluding_unresolved_identity": stricter,
        "supplement": supplemental, "gpt_reported_aggregate": config["reported_aggregate"],
        "baseline_minus_gpt": compare, "gpt_reported_sensitivity": config["reported_sensitivity_A_E"],
        "gpt_reconciliation": {
            "row_level_grid": "unavailable",
            "raw_scores": "unavailable",
            "search_preset_weights": None,
            "aggregate_arithmetic": "verified",
            "hierarchy_delta_reproduced": float(delta),
            "compatible_integer_score_vectors_A_E": compatible,
            "integer_vector_assumption": "逐项整数1–5，报告分数为精确值，E 层级原分为4；只使用公开的默认/等权约束。",
        },
        "independent_scores": measure, "independent_scenarios": cases,
        "independent_weight_sweep": cross, "goals": config["goals"],
        "goal_order": ["科研专业检索", "生命科学 AI 研发与训练", "统一基础设施", "知识库与 Agent"],
        "score_meaning": "1–5 定性序数，20×归一化加权总分；独立评分的解释不是专家一致性或分类准确率。",
        "unique_score_cutoffs": [0.20, 0.35, 0.50, 0.65],
    }


def verify_identity_checkpoints():
    """Test a few exact accession and version claims against stored primary bytes."""
    snapshots = EVIDENCE / "snapshots"

    def original(code, extension):
        return gzip.decompress((snapshots / f"P02-SRC-{code}.{extension}.gz").read_bytes())

    refseq = json.loads(original("01", "json"))["reports"][0]
    require(refseq["accession"] == "GCF_009914755.1" and
            refseq["assembly_info"]["assembly_name"] == "T2T-CHM13v2.0",
            "T2T reference accession/version mismatch")
    require(b"Public on Apr 04 2020" in original("04B", "html"),
            "Missing GEO public release date")
    require(b"UP000005640_9606_HUMAN_v6.tar" in original("08G", "html"),
            "Missing version-specific AlphaFold archive")
    dataverse = json.loads(original("15", "json"))["data"]["latestVersion"]
    require((dataverse["versionNumber"], dataverse["versionMinorNumber"]) == (2, 1),
            "PrimeKG Dataverse version mismatch")
    heart = json.loads(original("24C", "json"))
    versions = json.loads(original("24D", "json"))["hits"]
    require(heart["metadata"].get("version") is None and heart["revision"] == 2 and
            versions["total"] == 1 and str(versions["hits"][0]["id"]) == "3890034",
            "Reassess heart cohort identity when source version history changes")


def verify_schema(**records):
    definitions = load(BASE / "schema.json")["$defs"]
    for kind, rows in records.items():
        schema = {"$defs": definitions, "$ref": f"#/$defs/{kind}"}
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for row in rows:
            validator.validate(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=int, nargs=8, help="evaluate only these eight nonnegative weights")
    args = parser.parse_args()
    if args.weights is not None:
        cfg = load(BASE / "evaluation_input.json")
        prior = load(BASE / "evaluation.json")["independent_scores"]
        print(json.dumps(scenario({s: [prior[s][k][0] for k in cfg["criteria"]] for s in SCHEMES},
                                  args.weights), ensure_ascii=False, indent=2))
        return
    research = RESEARCH.read_text()
    cfg = load(BASE / "evaluation_input.json")
    verify_reported_aggregates(research, cfg)
    schemes = candidates(research)
    codes = {r["candidate_id"]: r for scheme in schemes.values() for r in scheme["categories"]}
    assets_by_id = assets()
    assigned = assignments(assets_by_id, codes, cfg)
    mapped = mappings(codes)
    verify_schema(category=codes.values(), asset=assets_by_id.values(),
                  assignment=assigned, mapping=mapped)
    conflicts = load(BASE / "conflicts.json")
    require(all(set(row["asset_ids"]) <= set(assets_by_id) for row in conflicts), "Unknown conflict asset")
    for row in conflicts:
        row["evidence_ids"] = list(dict.fromkeys([PRIMARY_RESEARCH, *(
            eid for aid in row["asset_ids"] for eid in assets_by_id[aid]["evidence_ids"]
        )]))
    metrics = evaluation_result(assigned, cfg)
    dump(BASE / "candidates.json", {"schema_version": 1, "status": "candidate_only", "schemes": schemes})
    dump(BASE / "assets.json", {"schema_version": 1, "assets": list(assets_by_id.values())})
    dump(BASE / "assignments.json", {"schema_version": 1, "assignments": assigned})
    dump(BASE / "external_mappings.json", {"schema_version": 1, "direction": "candidate_to_external",
                                           "relations": RELATIONS, "mappings": mapped})
    dump(BASE / "evaluation.json", {"schema_version": 1, **metrics})
    dump(BASE / "conflict_register.json", {"schema_version": 1, "conflicts": conflicts})
    with (BASE / "assignments.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, assigned[0].keys())
        writer.writeheader()
        for r in assigned:
            writer.writerow({k: "|".join(v) if isinstance(v, list) else v for k, v in r.items()})
    tracker = load(ROOT / "TASK_TRACKER.json")
    require(tracker["gates"]["G1"] in {"open", "passed_dual_track"}, "Unexpected current G1 decision")
    # The independent Phase 02 matrix records the historical pre-G1 study design.
    # Rebuilding it after G1 must not rewrite the current project decision.
    registry = {row["id"] for row in load(ROOT / "07_evidence/evidence_registry.json")["evidence"]}
    require({eid for r in assigned + mapped + conflicts for eid in r["evidence_ids"]} <= registry,
            "Unregistered evidence linkage")
    verify_identity_checkpoints()
    dump(AUDIT, {
        "result": "pass_with_documented_source_limits", "G1": "open",
        "candidate_schemes": len(schemes), "candidate_categories": len(codes),
        "baseline_asset_groups": sum(r["cohort"] == "baseline" for r in assets_by_id.values()),
        "baseline_trial_rows": sum(r["cohort"] == "baseline" for r in assigned),
        "baseline_assigned_rows": sum(r["cohort"] == "baseline" and
                                      r["primary_candidate"] is not None for r in assigned),
        "supplement_asset_groups": sum(r["cohort"] == "supplement" for r in assets_by_id.values()),
        "supplement_trial_rows": sum(r["cohort"] == "supplement" for r in assigned),
        "conflicts": len(conflicts), "mapping_rows": len(mapped),
        "mapping_relations": dict(Counter(r["relation"] for r in mapped)),
        "gpt_comparable_case_rows": sum(bool(r["gpt_visible_candidate"]) for r in assigned),
        "primary_identity_checkpoints": ["T2T accession", "GEO release date", "AlphaFold v6",
                                         "PrimeKG Dataverse 2.1", "Zenodo version identity hold"],
        "effective_hold_fields": ["original GPT row-level matrix", "original GPT raw scores",
                                   "GPT search weighting preset", "asset 24 v2 identity"],
    })
    print(f"Phase 02 checks passed: {len(codes)} candidate nodes, {len(assigned)} trial rows, {len(mapped)} mappings.")


if __name__ == "__main__":
    main()
