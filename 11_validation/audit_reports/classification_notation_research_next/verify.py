import argparse
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '7a1759e7131953540e0ce4be7e1f23078ebbac43'
NORMALIZED = '01_research/classification_standards/normalized'
PAIRS = (
    ('CLC:Q1', 'CLC:Q'), ('CLC:Q94', 'CLC:Q'),
    ('LCC:QH', 'LCC:Q'), ('LCC:QK', 'LCC:Q'),
    ('NCBI-TAXONOMY:3702', 'NCBI-TAXONOMY:3701'),
    ('NCBI-TAXONOMY:9606', 'NCBI-TAXONOMY:9605'),
)


def compare_examples(fixed):
    selected = {node for pair in PAIRS for node in pair}
    nodes = {}
    for line in decompress(fixed(f'{NORMALIZED}/nodes.jsonl.gz')).splitlines():
        row = json.loads(line)
        if row['id'] in selected:
            assert row['id'] not in nodes
            nodes[row['id']] = row
    assert nodes.keys() == selected
    edges = {}
    for line in decompress(fixed(f'{NORMALIZED}/edges.jsonl.gz')).splitlines():
        row = json.loads(line)
        key = (row['child_id'], row['parent_id'])
        if key in PAIRS:
            assert key not in edges
            edges[key] = row
    assert set(edges) == set(PAIRS)
    report = []
    for key in PAIRS:
        child, parent = (nodes[node] for node in key)
        assert child['system'] == parent['system']
        assert child['evidence_id'] == edges[key]['evidence_id']
        report.append({'system': child['system'], 'child': child['source_code'], 'parent': parent['source_code'],
                       'has_literal_prefix': child['source_code'].startswith(parent['source_code']),
                       'evidence_id': edges[key]['evidence_id'], 'locator': edges[key]['locator']})
    assert all(item['has_literal_prefix'] == (item['system'] != 'NCBI-TAXONOMY') for item in report)
    assert nodes['CLC:Q']['source_code'] == nodes['LCC:Q']['source_code'] == 'Q'
    assert nodes['CLC:Q']['label'] != nodes['LCC:Q']['label']
    return report


def verify_document(source_id, path, source):
    data = path.read_bytes()
    assert (len(data), sha256(data).hexdigest()) == (source['bytes'], source['sha256'])
    if source_id == 'LOC-LCC-Q-OUTLINE':
        pages = subprocess.check_output(['pdftotext', '-layout', str(path), '-'], text=True).split('\f')
        for anchor in source['anchors']:
            page = int(anchor['locator'].removeprefix('PDF page '))
            assert anchor['text'] in ' '.join(pages[page-1].split())
        return
    contents = data.decode('utf-8')
    for anchor in source['anchors']:
        assert anchor['text'] in contents


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source-dir', type=Path)
    args = parser.parse_args()
    hashes = {}

    def fixed(path):
        data = subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)
        hashes[path] = sha256(data).hexdigest()
        return data

    project = json.loads(fixed('TASK_TRACKER.json'))
    assert project['gates']['G2'] == 'open'
    assert all(row['status'] == 'planned' for row in project['tasks'] if row['id'].startswith('06.'))
    phase06 = next(phase for phase in project['phases'] if phase['id'] == '06')
    assert phase06['depends_on_phases'] == ['03', '05']
    registry = json.loads(fixed('04_standards/m1/formal_classification_registry.json'))
    assert registry['publications'] == []
    evidence = {item['id']: item for item in json.loads(fixed('07_evidence/evidence_registry.json'))['evidence']}
    receipt = json.loads((HERE / 'source_receipts.json').read_text(encoding='utf-8'))
    assert receipt['baseline'] == BASELINE
    documents = receipt['sources']
    assert set(documents) == {'LOC-MARC-050', 'LOC-LCC-Q-OUTLINE', 'NCBI-TAXDUMP-FORMAT'}
    for source_id, source in documents.items():
        assert source['status'] == 200 and source['bytes'] > 0 and re.fullmatch('[a-f0-9]{64}', source['sha256'])
        if args.source_dir:
            verify_document(source_id, args.source_dir / source['filename'], source)
    existing_match = {
        key: documents[key]['sha256'] == evidence[eid]['source_sha256'] for key, eid in (
            ('LOC-LCC-Q-OUTLINE', 'LCC-OUTLINE-Q'), ('NCBI-TAXDUMP-FORMAT', 'NCBI-TAXDUMP-README'),
        )
    }
    examples = compare_examples(fixed)
    assert all(item['evidence_id'] in evidence for item in examples)
    result = {
        'baseline': BASELINE,
        'task': '06.01',
        'scope': 'preparatory_comparison_of_existing_classification_documentation_and_hierarchy_examples',
        'g2': 'open',
        'published_project_classification_codes': len(registry['publications']),
        'explicit_phased_design_dependency': {'phase_06': phase06['depends_on_phases'], 'release_gate': 'G2'},
        'source_documents_checked': len(documents),
        'recorded_source_locators': sum(len(source['anchors']) for source in documents.values()),
        'current_document_same_bytes_as_registered_copy': existing_match,
        'available_raw_sources_replayed': len(documents) if args.source_dir else 0,
        'fixed_normalized_parent_examples': examples,
        'counterexamples': ['cross_namespace_equal_Q_has_different_meaning',
                            'taxonomical_parent_id_not_recoverable_by_string_prefix'],
        'input_sha256': hashes,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
