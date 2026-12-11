from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASELINE = '1810b2fb54ee49c1b11b1025b86486a59a20442c'
BASE = '02_taxonomy/science_review'
CASES = {
    23: ('NEON_COUNTS_RELEASE_2025',),
    25: ('SALISH_V1_STUDY_AND_RECOVERY',),
    26: ('SALISH_V1_OVERLAP',),
    27: ('UKBMS_COLL_INDEX_2024', 'UKBMS_SPECIES_TRENDS_2024', 'AUSTRALIA_LPI_COVERAGE_V20'),
    28: ('WCVP_FROZEN_CHECKLIST', 'GWDD_V22_REFERENCE_AND_MEASUREMENTS',
         'WCVP_STANDARDISED_GEOGRAPHIC_OCCURRENCE', 'RICHNESS_RASTER_IN_MIXED_V2_ARCHIVE'),
    29: ('NEOGENE_FOSSIL_OCCURRENCES_V1', 'PANGAEA_FOSSIL_POLLEN_COUNTS',
         'PANGAEA_FOSSIL_POLLEN_PERCENTAGES', 'PANGAEA_POLLEN_DATING',
         'NOAA_TEMPERATURE_12K_ARCHIVE', 'EXTANT_RELATIVES_OCCURRENCE_INPUT'),
}
ROLES = {
    'taxonomic_inventory_reference': (84,),
    'species_trait_reference_and_individual_observations': (84,),
    'age_referenced_fossil_occurrences': (85,),
    'harmonized_fossil_taxon_counts': (85,),
    'derived_fossil_relative_composition': (85,),
    'relative_population_index': (89,),
    'derived_population_trend': (89,),
    'fixed_observed_survey_release': (91,),
    'species_occurrence_archive': (91,),
    'modern_occurrence_proxy_for_paleo_models': (91,),
    'paired_environment_and_natural_recovery_package': (96, 100),
    'natural_recovery_and_environment_association': (96, 100),
    'monitoring_coverage_register': (),
    'aggregated_richness_model_component': (),
    'chronology_only_companion': (),
    'paleoclimate_proxy_research_output': (),
}
MIXED_TRAIT_ROLE = 'species_trait_reference_and_individual_observations'


def classify(role, identified_release, component_identified):
    if not identified_release:
        return 'hold_release_identity', ()
    rows = ROLES[role]
    if len(rows) > 1:
        return 'competing_primary_scopes', rows
    if not rows:
        return 'no_primary_in_reviewed_rows', rows
    if role == MIXED_TRAIT_ROLE and not component_identified:
        return 'trait_component_candidate_package_scope_pending', rows
    return 'single_reviewed_scope_candidate', rows


def negative_and_boundary_fixtures():
    cases = [
        ('unbound_source_cannot_claim_candidate', 'species_occurrence_archive', False, False,
         'hold_release_identity', ()),
        ('chronology_only_stays_separate', 'chronology_only_companion', True, False,
         'no_primary_in_reviewed_rows', ()),
        ('modern_occurrence_used_by_fossil_model', 'modern_occurrence_proxy_for_paleo_models', True, False,
         'single_reviewed_scope_candidate', (91,)),
        ('population_coverage_is_support', 'monitoring_coverage_register', True, False,
         'no_primary_in_reviewed_rows', ()),
        ('trait_component_in_mixed_release', MIXED_TRAIT_ROLE, True, False,
         'trait_component_candidate_package_scope_pending', (84,)),
        ('trait_component_individually_identified', MIXED_TRAIT_ROLE, True, True,
         'single_reviewed_scope_candidate', (84,)),
        ('paired_purpose_remains_competitive', 'natural_recovery_and_environment_association', True, False,
         'competing_primary_scopes', (96, 100)),
    ]
    verified = []
    for name, role, identity, component, disposition, rows in cases:
        assert classify(role, identity, component) == (disposition, rows), name
        verified.append(name)
    return verified


def main():
    sources = {}

    def fixed(path):
        raw = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        sources[path] = sha256(raw).hexdigest()
        return raw

    mappings = {
        row['row']: row for row in map(json.loads, fixed(f'{BASE}/mapping_proposals.jsonl').splitlines())
    }
    candidate_rows = sorted({index for indices in ROLES.values() for index in indices})
    assert all(not mappings[index]['usable_for_automatic_conversion'] for index in candidate_rows)
    outputs = []
    families = defaultdict(list)
    for batch, case_ids in CASES.items():
        directory = f'{BASE}/g2_batch{batch}'
        reviews = json.loads(fixed(f'{directory}/review.json'))['metadata_cases']
        receipts = json.loads(fixed(f'{directory}/source_receipts.json'))
        known_ids = {source['id'] for source in receipts['sources']}
        indexed = {sample['id']: sample for sample in reviews}
        for case_id in case_ids:
            sample = indexed[case_id]
            assert sample['source_ids'] and set(sample['source_ids']) <= known_ids
            role = sample.get('role', sample.get('output'))
            doi = sample.get('doi')
            assert isinstance(doi, str) and doi.startswith('10.')
            disposition, rows = classify(role, True, False)
            paths = {mappings[index][track] for index in rows for track in ('a', 'e')}
            recorded = {
                path for field in ('paths', 'candidate_paths', 'target_scope', 'competition', 'competes_with')
                for path in sample.get(field, [])
            }
            assert recorded == paths, (batch, case_id, recorded, paths)
            families[doi.lower()].append(case_id)
            outputs.append({'case': case_id, 'review_batch': batch, 'source_ids': sample['source_ids'],
                            'doi': doi, 'version': sample.get('version', sample.get('version_label')),
                            'repository_import_id': sample.get('repository_import_id'), 'role': role,
                            'scope_rows': rows, 'disposition': disposition})

    duplicated = {doi: ids for doi, ids in families.items() if len(ids) > 1}
    assert duplicated == {'10.5281/zenodo.14537845': ['SALISH_V1_STUDY_AND_RECOVERY', 'SALISH_V1_OVERLAP']}
    salish = [item for item in outputs if item['case'] in next(iter(duplicated.values()))]
    assert {item['version'] for item in salish} == {'v1'}

    intake = {item['case']: item for item in outputs}
    counts, proportions, dating = (intake[name] for name in ('PANGAEA_FOSSIL_POLLEN_COUNTS',
        'PANGAEA_FOSSIL_POLLEN_PERCENTAGES', 'PANGAEA_POLLEN_DATING'))
    assert counts['scope_rows'] == proportions['scope_rows'] == (85,)
    assert counts['role'] != proportions['role'] and not dating['scope_rows']
    assert len({entry['doi'] for entry in (counts, proportions, dating)}) == 3
    fixtures = negative_and_boundary_fixtures()
    tracker = json.loads(fixed('TASK_TRACKER.json'))
    assert tracker['gates']['G2'] == 'open'
    result = {
        'baseline': BASELINE,
        'scope': 'published_metadata_boundary_audit_for_selected_non_dual_use_ecology_cases',
        'g2': tracker['gates']['G2'],
        'formal_map_changes': 0,
        'candidate_rows': candidate_rows,
        'checked_case_observations': len(outputs),
        'distinct_recorded_dois': len(families),
        'multiple_reviews_same_doi': duplicated,
        'disposition_counts': dict(sorted(Counter(item['disposition'] for item in outputs).items())),
        'synthetic_fixtures_passed': fixtures,
        'inputs_sha256': sources,
        'case_results': outputs,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
