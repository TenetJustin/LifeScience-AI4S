"""Verify observation-review evidence gaps against fixed sources and trial receipts."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '259425eca2ebca0a92549eccad01e071161d861f'
SCIENCE = '02_taxonomy/science_review'
AUDIT = '11_validation/audit_reports'
PATHS = {
    'docket': f'{AUDIT}/g2_observation_review_docket_next/docket.json',
    'plant_release': f'{SCIENCE}/g2_batch63/review.json',
    'plant_review': f'{AUDIT}/phenology_dual_track_independent_next/review.json',
    'bird_release': f'{SCIENCE}/g2_batch62/review.json',
    'bird_review': f'{SCIENCE}/g2_batch65/review.json',
    'matrix': f'{SCIENCE}/g2_batch60/review.json',
}


def fixed():
    documents, fingerprints = {}, {}
    for key, path in PATHS.items():
        raw = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        documents[key] = json.loads(raw)
        fingerprints[path] = sha256(raw).hexdigest()
    return documents, fingerprints


def route(row, presented):
    """Select receipts to review; a candidate receipt cannot close a scientific condition."""
    if presented['requirement'] != row['id'] or presented['asserted_scope'] != row['required_scope']:
        return 'different_observation_scope'
    if presented['release'] != row['release']:
        return 'different_or_unbound_release'
    if presented['evidence_kind'] not in {'publisher_documentation', 'versioned_publication_statement'}:
        return 'supporting_context_only'
    if not presented['source_locator'] or not presented['identity_verified']:
        return 'publication_evidence_unresolved'
    return 'eligible_for_scientific_recheck'


def fixtures(rows):
    indexed = {item['id']: item for item in rows}
    default = dict(evidence_kind='publisher_documentation', source_locator='synthetic_table_anchor', identity_verified=True)
    cases = (
        ('actual_observation_documented', '0190-observation-day', {}, 'eligible_for_scientific_recheck'),
        ('derived_onset_as_observation_date', '0190-observation-day', {'asserted_scope': 'derived_onset'}, 'different_observation_scope'),
        ('lack_of_record_as_false', '0190-observed-absence-and-unknown', {'asserted_scope': 'absent_if_blank'}, 'different_observation_scope'),
        ('legacy_release_for_current_plant', '0190-observation-day', {'release': '10.48443/6e2g-9e81'}, 'different_or_unbound_release'),
        ('overall_topic_to_whole_plant', '0190-whole-and-plot', {'evidence_kind': 'bibliographic_topic'}, 'supporting_context_only'),
        ('generic_standard_count_rule', '0234-complete-event-and-unit', {'evidence_kind': 'generic_standard'}, 'supporting_context_only'),
        ('future_bird_edition', '0234-complete-event-and-unit', {'release': '10.48443/v6hs-mx57'}, 'different_or_unbound_release'),
        ('separate_taxon_rollup', '0234-dedup-and-aggregated-count', {'asserted_scope': 'count_rows_only'}, 'different_observation_scope'),
        ('matrix_parent_as_component', '0234-matrix-row-and-comparability', {'release': '10.5061/dryad.nc95n'}, 'different_or_unbound_release'),
        ('multiple_taxa_comment_without_locator', '0234-community-purpose-and-frame', {'source_locator': None}, 'publication_evidence_unresolved'),
        ('unconfirmed_scope_binding', '0234-community-purpose-and-frame', {'identity_verified': False}, 'publication_evidence_unresolved'),
        ('occurrence_scope_closes_matrix', '0234-matrix-row-and-comparability', {'requirement': '0234-complete-event-and-unit'}, 'different_observation_scope'),
    )
    output = {}
    for name, condition, changes, expected in cases:
        row = indexed[condition]
        receipt = dict(requirement=condition, release=row['release'], asserted_scope=row['required_scope'], **default)
        output[name] = route(row, receipt | changes)
        assert output[name] == expected, name
    return output


def verify():
    document = json.loads((HERE / 'requirements.json').read_text())
    original, fingerprints = fixed()
    assert document['baseline'] == BASELINE and document['gate'] == 'G2'
    assert document['gate_status'] == 'open' and document['formal_type_admissions'] == 0
    rows = document['requirements']
    assert all(row['state'] == 'open' and row['required_evidence'] and row['current_evidence_limit'] for row in rows)
    assert len(rows) == len({row['id'] for row in rows}) == 8
    total = Counter(row['applies_to'] for row in rows)
    assert total == {'direct_observation_type': 3, 'ae_path': 2, 'extended_scope': 3}
    assert Counter(row['demand_id'] for row in rows) == {'DREQ-0190': 3, 'DREQ-0234': 5}
    assert original['docket']['formal_type_admissions'] == 0 and original['docket']['gate_status'] == 'open'
    docket_releases = {
        case['demand_id']: {doi for role, values in case['evidence_roles'].items() if isinstance(values, list) for doi in values}
        for case in original['docket']['candidates']
    }
    for row in rows:
        assert row['release'] in docket_releases[row['demand_id']]
    plants = {row['applies_to']: row for row in rows if row['demand_id'] == 'DREQ-0190' and row['applies_to'] == 'ae_path'}
    for row in rows:
        if row['demand_id'] == 'DREQ-0190' and row['applies_to'] == 'direct_observation_type':
            observed = original['plant_release']
            for key in row['fixed_locator'].lstrip('/').split('/'):
                observed = observed[key]
            assert observed is False
    plot = next(item for item in original['plant_review']['independent_bounds'] if item['scope'] == plants['ae_path']['fixed_locator'])
    assert '完整个体层级' in plot['rule'] and not original['plant_review']['formal_approval']
    assert not original['bird_release']['official_release']['exact_schema_bound_to_release']
    assert not original['matrix']['axis_and_semantics']['comparison_denominator_verified']
    bird = {item['id']: item['verdict'] for item in original['bird_review']['findings']}
    for row in (item for item in rows if item['demand_id'] == 'DREQ-0234'):
        assert bird[row['fixed_locator']] == ('support' if row['applies_to'] == 'ae_path' else 'hold')
    return dict(baseline=BASELINE, open_requirements=dict(total), fixed_source_sha256=fingerprints,
                checked_candidate_receipts=fixtures(rows), formally_closed_requirements=0,
                formal_type_admissions=0, g2='open', passed=True)


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
