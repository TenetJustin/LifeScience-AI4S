from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = '9a815858aaa8d81b9b147bb6d9b4c5402e891561'
AUDIT = '11_validation/audit_reports'
TAXONOMY = '02_taxonomy/science_review'
SPECIALIST = '01_research/phase_05'


def can_reuse_for_record_level_claim(same_release, compatible_observation_unit, fixed_record_join):
    return same_release and compatible_observation_unit and fixed_record_join


def main():
    inputs = {}

    def fixed(path):
        data = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        inputs[path] = sha256(data).hexdigest()
        return json.loads(data)

    def source(doc, source_id):
        item = next(item for item in doc['sources'] if item['id'] == source_id)
        assert item['status'] == 200, source_id
        return item['observed']

    edges = []

    def edge(subject, relation, target, path, locator):
        edges.append({'from': subject, 'relation': relation, 'to': target,
                      'evidence_path': path, 'source_locator': locator})

    salish_doi = '10.5281/zenodo.14537845'
    salish_reads = ((25, 'SALISH_V1_STUDY_AND_RECOVERY'), (26, 'SALISH_V1_OVERLAP'))
    for batch, case_id in salish_reads:
        report = f'{TAXONOMY}/g2_batch{batch}/review.json'
        case = next(item for item in fixed(report)['metadata_cases'] if item['id'] == case_id)
        assert (case['doi'], case['version']) == (salish_doi, 'v1')
        edge(case_id, 'reviews_release', salish_doi, report, case_id)

    directory = f'{AUDIT}/g2_asset_identity_batch26'
    pangaea = fixed(f'{directory}/review.json')['pangaea']
    receipt_path = f'{directory}/source_receipts.json'
    receipts = fixed(receipt_path)
    collection = pangaea['collection_doi']
    collection_source = source(receipts, 'PANGAEA_COLLECTION')
    assert collection_source['doi'] == collection and pangaea['collection_type_in_registry'] == 'Collection'
    assert any(rel['relationType'] == 'IsSupplementTo' and rel['relatedIdentifier'] == pangaea['article_doi']
               for rel in collection_source['doi_relationships'])
    edge(collection, 'IsSupplementTo', pangaea['article_doi'], receipt_path, 'PANGAEA_COLLECTION')
    for member in pangaea['dataset_members']:
        source_id = member['key'] + '_DOI'
        data = source(receipts, source_id)
        assert data['doi'] == member['doi']
        assert any(rel['relationType'] == 'IsPartOf' and rel['relatedIdentifier'] == collection
                   for rel in data['doi_relationships'])
        edge(member['doi'], 'IsPartOf', collection, receipt_path, source_id)
    assert len({member['doi'] for member in pangaea['dataset_members']}) == 3
    assert not pangaea['membership_proves_matching_sample_records']
    assert not pangaea['relative_composition_recoverable_as_counts']

    directory = f'{AUDIT}/g2_asset_identity_batch28'
    usgs = fixed(f'{directory}/review.json')['usgs']
    receipt_path = f'{directory}/source_receipts.json'
    receipts = fixed(receipt_path)
    usgs_data, usgs_paper = usgs['data_doi'], usgs['article_doi']
    registered = source(receipts, 'USGS_DOI')
    recorded_article = source(receipts, 'USGS_ARTICLE_CROSSREF')
    assert registered['doi'].lower() == usgs_data and recorded_article['DOI'].lower() == usgs_paper
    assert any(r['relationType'] == 'IsCitedBy' and r['relatedIdentifier'].lower() == usgs_paper
               for r in registered['relatedIdentifiers'])
    assert any(r['id'].lower() == usgs_data for r in recorded_article['relation']['references'])
    assert not usgs['record_groups_are_exact_download_file_manifest'] and usgs['registered_license_assertion'] is None
    edge(usgs_data, 'IsCitedBy', usgs_paper, receipt_path, 'USGS_DOI')
    edge(usgs_paper, 'References', usgs_data, receipt_path, 'USGS_ARTICLE_CROSSREF')

    path = f'{SPECIALIST}/specialist_batch48/evidence_receipts.json'
    field = next(item for item in fixed(path)['asset_manifests'] if item['demand_id'] == 'DREQ-0409')
    assert field['doi'] != field['related_article_doi'] and field['version'] == '1' and not field['content_retrieved']
    edge(field['doi'], 'publisher_supporting_file_for', field['related_article_doi'], path, field['source_id'])
    edge(field['doi'], 'supports_candidate_scope', field['demand_id'], path, 'asset_manifests')

    path = f'{SPECIALIST}/specialist_batch58/evidence_receipts.json'
    bird = next(item for item in fixed(path)['identified_releases'] if item['demand_id'] == 'DREQ-0019')
    assert bird['numbered_version'] == 3 and not bird['payload_retrieved'] and bird['member_id']
    edge(bird['doi'], 'supports_candidate_scope', bird['demand_id'], path, 'identified_releases/version 3')

    controls = (
        ('same_paper_or_collection_with_no_record_join', True, True, False, False),
        ('same_labels_from_incompatible_observation_units', True, False, True, False),
        ('same_unit_but_different_release', False, True, True, False),
        ('synthetic_same_release_unit_and_verified_record_join', True, True, True, True),
    )
    for name, same_release, compatible_unit, record_join, expected in controls:
        assert can_reuse_for_record_level_claim(same_release, compatible_unit, record_join) is expected, name

    tracker = fixed('TASK_TRACKER.json')
    assert tracker['gates']['G2'] == 'open' and tracker['phase05_specialist']['formal_admissions'] == 0
    result = {
        'baseline': BASELINE,
        'task': '05.10',
        'scope': 'five_existing_safe_evidence_groups_from_publisher_metadata_and_review_receipts',
        'g2': tracker['gates']['G2'],
        'formal_admissions': tracker['phase05_specialist']['formal_admissions'],
        'evidence_groups': 5,
        'verified_typed_relations': len(edges),
        'case_reviews_of_same_salish_release': [case_id for _, case_id in salish_reads],
        'real_record_level_joins_verified_this_review': 0,
        'candidate_dreq_scope_relations': sorted({row['to'] for row in edges if row['relation'] == 'supports_candidate_scope'}),
        'synthetic_controls_passed': [row[0] for row in controls],
        'source_inputs_sha256': inputs,
        'relations': edges,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
