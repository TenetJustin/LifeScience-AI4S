"""Exercise the repository ABS validator against the working ledger and corruptions."""

from copy import deepcopy
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BASELINE = '99b40298684e2d1bf35ca74f30259591c37f5e72'
MODULE = spec_from_file_location('repository_validator', ROOT / '09_scripts/validators/verify.py')
validator = module_from_spec(MODULE)
MODULE.loader.exec_module(validator)


def reject(raw, replay, registry, endpoints, expected_message):
    try:
        validator.check_abs_field_ledger(raw, replay, registry, endpoints)
    except ValueError as exc:
        assert expected_message in str(exc), str(exc)
        return True
    raise AssertionError(f'Expected rejection containing: {expected_message}')


def run():
    raw = validator.ABS_FIELDS.read_bytes()
    source = json.loads(raw)
    replay = validator.read_json(validator.ABS_FIELD_REPLAY)
    registry = {row['id']: row for row in validator.read_json(ROOT / '07_evidence/evidence_registry.json')['evidence']}
    authority = {}
    with gzip.open(validator.OUT / 'nodes.jsonl.gz', 'rt', encoding='utf-8') as stream:
        for line in stream:
            if line.startswith(('{"id":"ANZSRC-FOR:', '{"id":"OECD-FORD:')):
                row = json.loads(line)
                authority[row['id']] = row
    good = validator.check_abs_field_ledger(raw, replay, registry, authority)
    assert good == {'explicit_inclusion': 139, 'explicit_exclusion': 28}

    def verify_change(ledger, reason):
        return reject(json.dumps(ledger).encode(), replay, registry, authority, reason)

    altered = deepcopy(source)
    altered['constraints'][0]['constraint'] = 'explicit_exclusion'
    swapped = verify_change(altered, 'ABS field column')
    altered = deepcopy(source)
    altered['constraints'].append(deepcopy(altered['constraints'][0]))
    duplicate = verify_change(altered, 'repeated ABS field')
    altered = deepcopy(source)
    altered['constraints'][0]['normalized_endpoints']['for']['version'] = 'ANZSRC 2020'
    used_old_version = verify_change(altered, 'ABS endpoint evidence drift')
    altered = deepcopy(source)
    historic = next(row for row in altered['constraints'] if row['for_code'] == '450126')
    historic['normalized_endpoints']['for'] = dict(status='label_matches', node_id='ANZSRC-FOR:450126')
    rewrote_missing = verify_change(altered, 'ABS endpoint evidence drift')
    altered = deepcopy(source)
    target = next(row for row in altered['constraints'] if row['normalized_endpoints']['ford']['status'] == 'label_differs')
    target['normalized_endpoints']['ford']['status'] = 'label_matches'
    rewrote_drift = verify_change(altered, 'ABS endpoint evidence drift')
    altered = deepcopy(source)
    altered['interpretation'] = 'exact_equivalence'
    equivalence = verify_change(altered, 'source-scope constraints')
    altered = deepcopy(source)
    altered['source']['sha256'] = '0' * 64
    corrupted_source_sha = verify_change(altered, 'registered workbook replay')
    altered = deepcopy(source)
    original = altered['constraints'].pop()
    altered['counts'][original['constraint']] -= 1
    pruned = verify_change(altered, 'full workbook replay')
    altered = deepcopy(source)
    altered['constraints'][0]['location']['ford_block'] = 'B1'
    relocated = verify_change(altered, 'full workbook replay')

    return dict(baseline=BASELINE, checked_ledger_counts=good, rejected={
        'inclusion_changed_to_exclusion_in_same_cell': swapped, 'duplicate_pair': duplicate,
        'unregistered_endpoint_version': used_old_version, 'guessed_missing_endpoint': rewrote_missing,
        'erased_official_target_label_difference': rewrote_drift, 'promotion_to_equivalence': equivalence,
        'mismatched_source_digest': corrupted_source_sha, 'dropped_constraint_and_updated_count': pruned,
        'invented_source_block': relocated,
    }, source_replay_required=True, formal_promotion_authorized=False, g2='open', passed=True)


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
