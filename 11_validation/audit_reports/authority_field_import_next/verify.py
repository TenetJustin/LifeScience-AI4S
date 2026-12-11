"""Replay the separate ABS field-constraint import, preserving the group crosswalk."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from openpyxl import Workbook


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '0bc80a715e31709b5e26daa6e50b83fb62ab3d00'
NORMALIZER = ROOT / '09_scripts/normalizers/official_crosswalk.py'
sys.path.insert(0, str(NORMALIZER.parent))
from official_crosswalk import FIELD_HEADERS, FIELD_REPORT, TARGET, REPORT, build_field_report, field_constraints


def worksheet(rows):
    book = Workbook()
    sheet = book.active
    for cell, value in zip(('B8', 'E8', 'F8'), FIELD_HEADERS):
        sheet[cell] = value
    for index, row in enumerate(rows, 9):
        for cell, value in row.items():
            sheet[f'{cell}{index}'] = value
    return sheet


def check_invalid(rows, expected):
    try:
        field_constraints(worksheet(rows), {})
    except ValueError as exc:
        assert expected in str(exc), exc
        return True
    raise AssertionError(f'{expected} not detected')


def examples():
    header = {'A': '1 Natural Sciences', 'B': '1.5 Earth and related environmental sciences'}
    first = {'E': ' 410401 Conservation and biodiversity '}
    other = {'D': '3101 Biochemistry and cell biology (p)', 'F': '450901 Example field'}
    found = field_constraints(worksheet([header, first | other, {'B': '1.6 Biological sciences'} | first]), {})
    checks = {
        'independent_columns_and_scope_not_row_group': (
            [(row['for_code'], row['ford_code'], row['location']['field_cell']) for row in found] ==
            [('410401', '1.5', 'E10'), ('450901', '1.5', 'F10'), ('410401', '1.6', 'E11')]),
        'blank_group_is_allowed': len(field_constraints(worksheet([header, first]), {})) == 1,
        'bad_code_raises': check_invalid([header, {'E': '4104 Wrong granularity'}], 'E10'),
        'division_heading_resets_ford_context': check_invalid([header, {'A': '2 Engineering'} | first], 'E10'),
        'footer_resets_ford_context': check_invalid([header, {'B': 'copyright'} | first], 'E10'),
        'contradiction_raises': check_invalid([header, first, {'F': first['E']}], 'Repeated field and FORD pair'),
        'duplicate_raises': check_invalid([header, first, first], 'Repeated field and FORD pair'),
    }
    wrong_header = worksheet([header])
    wrong_header['E8'], wrong_header['F8'] = FIELD_HEADERS[2], FIELD_HEADERS[1]
    try:
        field_constraints(wrong_header, {})
    except ValueError as exc:
        checks['header_column_swap_raises'] = 'headers' in str(exc)
    with TemporaryDirectory() as scratch:
        corrupt_workbook = Path(scratch) / 'corrupt.xlsx'
        corrupt_workbook.write_bytes(b'not the registered workbook')
        try:
            build_field_report(corrupt_workbook)
        except ValueError as exc:
            checks['incorrect_workbook_digest_raises'] = 'SHA-256' in str(exc)
    assert len(checks) == 9 and all(checks.values()), checks
    return checks


def field_replay():
    report = json.loads(FIELD_REPORT.read_text())
    entries = report['constraints']
    assert len(entries) == len({(row['for_code'], row['ford_code']) for row in entries}) == 167
    assert report['counts'] == Counter(row['constraint'] for row in entries) == {
        'explicit_inclusion': 139, 'explicit_exclusion': 28}
    register = json.loads((ROOT / '07_evidence/evidence_registry.json').read_text())
    registry = {row['id']: row for row in register['evidence']}
    source = registry[report['source']['evidence_id']]
    assert report['source']['sha256'] == source['source_sha256']
    receipts = json.loads((HERE / 'source_receipts.json').read_text())
    assert set(receipts) == {'ANZSRC-FORD-XLSX', 'ANZSRC-FOR-XLSX'}
    for key, receipt in receipts.items():
        assert receipt['sha256'] == registry[key]['source_sha256'] and receipt['status'] == 200
        assert receipt['registry_path'] == registry[key]['path'] and receipt['bytes'] > 0
    assert report['source']['release_label'] == 'Released at 11.30am (Canberra time) 30 June 2020'
    assert report['direction'] == 'ANZSRC-FOR-2020_to_OECD-FORD-2015'
    assert report['interpretation'] == 'explicit_source_scope_constraint'
    for row in entries:
        assert row['location']['field_cell'][0] == {'explicit_inclusion': 'E', 'explicit_exclusion': 'F'}[row['constraint']]
    rules = json.loads((HERE.parent / 'authority_mapping_constraints_next/rules.json').read_text())['rules']
    matches = {(row['for_code'], row['ford_code']): row for row in entries}
    for rule in rules:
        row = matches[(rule['source'], rule['target'])]
        assert row['constraint'] == rule['decision'].replace('official_field_', 'explicit_')
        assert ','.join(row['location'][key] for key in ('ford_block', 'field_cell')) == rule['field_locator']
    statuses = Counter(tuple(row['normalized_endpoints'][side]['status'] for side in ('for', 'ford')) for row in entries)
    assert statuses == {('label_matches', 'label_matches'): 148, ('label_differs', 'label_matches'): 11,
                        ('label_matches', 'label_differs'): 7, ('missing_current_endpoint', 'label_matches'): 1}
    old_hashes = {}
    for file in (TARGET, REPORT):
        relative = str(file.relative_to(ROOT))
        previous = subprocess.check_output(['git', 'show', f'{BASELINE}:{relative}'], cwd=ROOT)
        assert previous == file.read_bytes()
        old_hashes[relative] = sha256(previous).hexdigest()
    return {
        'baseline': BASELINE, 'source': report['source'], 'rows': report['counts'],
        'matches_on_both_endpoint_labels': 148, 'source_label_differs': 11,
        'source_endpoint_absent': 1, 'target_label_differs': 7,
        'prior_rule_cells_matched': len(rules), 'legacy_content_checksums': old_hashes,
        'ledger_sha256': sha256(FIELD_REPORT.read_bytes()).hexdigest(), 'fixtures': examples(),
        'authorizes_current_version_merge': False, 'g2': 'open', 'passed': True,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path)
    args = parser.parse_args()
    result = field_replay()
    if args.workbook:
        command = [sys.executable, '-B', str(NORMALIZER), '--workbook', str(args.workbook), '--check']
        fields = subprocess.check_output(command + ['--field-constraints'], cwd=ROOT)
        groups = subprocess.check_output(command, cwd=ROOT)
        assert json.loads(fields) == result['rows']
        assert json.loads(groups) == dict(official=283, candidates=8, unmaterialized_rows=3)
        result['full_workbook_replay'] = {'field_check': json.loads(fields), 'group_check': json.loads(groups)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
