"""Join M1 stress and boundary determinations to immutable Phase 03 rows."""

import json

from taxonomy import BASE, OUT, VERSION, by_key, read, tsv, write


def build():
    nodes = by_key(read(OUT / "candidate_nodes.json")["nodes"], "node_id")
    review = by_key(tsv(OUT / "stress_decisions.tsv"), "case_id")
    old = by_key(read(BASE / "stress_cases.json")["cases"], "case_id")
    if review.keys() != old.keys():
        raise ValueError("Incomplete stress case review")
    rows = []
    for key, record in old.items():
        row = review[key]
        evidence = (row.get("additional_evidence_ids") or "").split("|")
        for field in ("primary_a", "primary_e"):
            if row[field] and row[field] not in nodes:
                raise ValueError(f"{key}: unknown node at {field}")
            if (row[field] or None) != record[field]:
                raise ValueError(f"{key}: new classification needs explicit revision history")
        rows.append({"case_id": key, "phase03": record, "m1": {
            **row, "primary_a": row["primary_a"] or None, "primary_e": row["primary_e"] or None,
            "additional_evidence_ids": [item for item in evidence if item],
        }})
    prior_revisions = by_key(read(BASE / "boundary_revisions.json")["items"], "row")
    revisions = by_key(tsv(OUT / "boundary_decisions.tsv"), "row")
    conflicts = by_key(tsv(OUT / "conflict_decisions.tsv"), "issue_id")
    if revisions.keys() != prior_revisions.keys():
        raise ValueError("Incomplete inherited boundaries")
    if any(r["conflict_ref"] not in conflicts for r in revisions.values()):
        raise ValueError("Unknown conflict reference")
    write(OUT / "stress_review.json", dict(version=VERSION, cases=rows))
    write(OUT / "boundary_review.json", dict(version=VERSION, items=[
        dict(phase03=prior_revisions[key], m1=row) for key, row in revisions.items()
    ]))
    return dict(stress_cases=len(rows), inherited_boundary_cases=len(revisions),
                unchanged_assignments=True, version_hold=old["P03-24"]["review_status"])


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
