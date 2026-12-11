"""Check exact public release evidence and delimit the individual-sample candidate."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from collect import OLDER_CATALOGUE_ANCHORS, SOURCES


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = 'cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e'


def fixed(path):
    return subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT).decode()


def disposition(row):
    if not row['release_bound'] or not row['quantity_basis_known']:
        return 'hold_scope_unbound'
    if row['role'] == 'reference_compilation':
        return 'reference_value_with_separate_provenance'
    if row['role'] == 'derived_estimate':
        return 'derived_estimate_with_separate_provenance'
    if row['role'] == 'composite_sample':
        return 'observation_applies_to_composite_only'
    if row['role'] != 'direct_observation' or not row['individual_sample_linked']:
        return 'hold_observation_unit_unverified'
    if row['value_state'] in {'trace', 'under_quantification_limit', 'amount_unknown'}:
        return 'retain_nonexact_value_state'
    if row['value_state'] != 'quantified':
        return 'hold_value_state_unverified'
    return 'within_narrow_scope_for_review'


def fixture_checks():
    direct = dict(role='direct_observation', release_bound=True, quantity_basis_known=True,
                  individual_sample_linked=True, value_state='quantified')
    fixtures = {
        'sample_level_quantified': ({}, 'within_narrow_scope_for_review'),
        'catalogue_label_without_release': ({'release_bound': False}, 'hold_scope_unbound'),
        'mass_or_volume_basis_unknown': ({'quantity_basis_known': False}, 'hold_scope_unbound'),
        'individual_sample_key_unbound': ({'individual_sample_linked': False}, 'hold_observation_unit_unverified'),
        'cofid_food_code_compilation': ({'role': 'reference_compilation'}, 'reference_value_with_separate_provenance'),
        'measured_pooled_specimen': ({'role': 'composite_sample'}, 'observation_applies_to_composite_only'),
        'recipe_derived_value': ({'role': 'derived_estimate'}, 'derived_estimate_with_separate_provenance'),
        'cofid_trace': ({'value_state': 'trace'}, 'retain_nonexact_value_state'),
        'cofid_amount_unknown': ({'value_state': 'amount_unknown'}, 'retain_nonexact_value_state'),
        'below_quantification_limit': ({'value_state': 'under_quantification_limit'}, 'retain_nonexact_value_state'),
        'unknown_numeric_zero_origin': ({'value_state': 'unknown'}, 'hold_value_state_unverified'),
    }
    results = {}
    for key, (change, expected) in fixtures.items():
        results[key] = disposition(direct | change)
        assert results[key] == expected, key
    return results


def verify(source_cache=None):
    review = json.loads((HERE / 'review.json').read_text())
    sources = json.loads((HERE / 'source_receipts.json').read_text())
    assert set(sources) == set(SOURCES) and review['baseline'] == BASELINE
    for key, (method, url, anchors) in SOURCES.items():
        receipt = sources[key]
        assert (receipt['method'], receipt['url'], receipt['status']) == (method, url, 200)
        if method == 'GET':
            assert receipt['anchors'] == list(anchors) and receipt['bytes'] > 0
            assert re.fullmatch(r'[a-f0-9]{64}', receipt['metadata_sha256'])
            if source_cache is not None:
                body = (source_cache / key).read_bytes()
                assert len(body) == receipt['bytes'] and sha256(body).hexdigest() == receipt['metadata_sha256'], key
    prior = json.loads(fixed('11_validation/audit_reports/g2_type_intake_next/source_receipts.json'))
    previous_head = next(row['observed'] for row in prior if row['id'] == 'FDC-HEAD')
    head = sources['USDA-CSV']
    for key in ('declared_content_length', 'http_last_modified', 'etag'):
        assert head[key] == previous_head[key]
    assert head['body_read'] is False and head['payload_sha256'] is None
    usda, uk = review['recorded_releases']
    catalogue = sources['USDA-RELEASE']
    variance = json.loads((HERE / 'catalogue_variance.json').read_text())
    assert usda['documented_corrected_format_label'] in catalogue['anchors']
    assert variance['url'] == catalogue['url'] and variance['observed_recheck_statuses'] == [200] * 3
    assert variance['older_anchors'] == list(OLDER_CATALOGUE_ANCHORS)
    assert variance['corrected_label_response_sha256'] == catalogue['metadata_sha256']
    assert all(variance['corrected_response_recheck'][key] == catalogue[key] for key in ('status', 'bytes', 'metadata_sha256'))
    assert re.fullmatch(r'[a-f0-9]{64}', variance['older_response_sha256'])
    assert variance['older_response_sha256'] != catalogue['metadata_sha256']
    assert variance['older_foundation_csv_label'] == usda['alternate_public_catalogue_label']
    assert not variance['older_correction_note_present'] and variance['recheck_included_no_cache_request_header']
    if source_cache is not None:
        older = (source_cache / 'USDA-RELEASE-OLDER').read_bytes()
        assert len(older) == variance['older_response_bytes'] and sha256(older).hexdigest() == variance['older_response_sha256']
    assert usda['issue_corrected_date'] == '2026-11-19' and head['http_last_modified'].startswith('Thu, 19 Nov 2026')
    assert usda['separate_platform_release'] == ['16.0', '16.1'] and not usda['original_uncorrected_filename_or_content_hash_verified']
    assert uk['publication_page_update'] == '2021-03-19' and uk['edition'] == '2021'
    assert not usda['actual_rows_checked'] and not uk['actual_rows_checked']
    assert review['formal_admissions'] == 0 and review['g2'] == 'open'

    rows = csv.DictReader(fixed('01_research/phase_05/specialist_batch21/adjudications.psv').splitlines(), delimiter='|')
    demand = next(row for row in rows if row['demand_id'] == review['demand_id'])
    assert demand['type_disposition'] == review['inherited_candidate_disposition']
    taxonomy = json.loads(fixed('02_taxonomy/m1/candidate_nodes.json'))
    nodes = {node['node_id']: node for node in taxonomy['nodes']}
    topics = [nodes[node] for node in review['candidate_paths']]
    neighbors = [nodes[node] for node in review['neighbor_paths']]
    assert [node['name_zh'] for node in topics] == ['食品成分及营养组成'] * 2
    assert all('食品条目' in node['candidate_inclusion'] and '营养素' in node['candidate_inclusion'] for node in topics)
    assert all('质构' in node['candidate_inclusion'] for node in neighbors)
    assert [node['scheme'] for node in topics] == ['A', 'E']
    return dict(baseline=BASELINE, demand_id=review['demand_id'], status=review['status'],
                docs_replayed=sum(receipt['method'] == 'GET' for receipt in sources.values()),
                public_catalogue_variant_count=2, transport_headers_match_prior=True, payload_identity_verified=False,
                broader_topics_include_food_entries=True, sample_cases=fixture_checks(),
                formal_admissions=0, g2='open', passed=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-cache', type=Path)
    print(json.dumps(verify(parser.parse_args().source_cache), ensure_ascii=False, indent=2))
