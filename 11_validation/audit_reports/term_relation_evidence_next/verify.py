"""Recheck public terminology decisions and, optionally, the original local HTTP captures."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import re
import subprocess
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '6a01d284fbcc287932370aaa5b96f341f60da774'
TREE = '02_taxonomy/m1/candidate_nodes.json'
MAPPING = '02_taxonomy/m1/crosswalk.json'


def extract_git(path):
    return subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=ROOT)


def sha(data):
    return sha256(data).hexdigest()


def norm_space(value):
    normalized = ' '.join(unicodedata.normalize('NFKC', value).split())
    return re.sub(r' +([.,;:!?])', r'\1', normalized)


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.blocks.append(data)


def checked_receipts():
    document = json.loads((HERE / 'source_receipts.json').read_text())
    assert document['fixed_project_commit'] == BASELINE
    rows = document['responses']
    assert len({row['id'] for row in rows}) == len(rows)
    fragments = {}
    for row in rows:
        assert urlsplit(row['requested_url']).scheme == urlsplit(row['effective_url']).scheme == 'https'
        assert datetime.fromisoformat(row['observed_at_utc']).utcoffset().total_seconds() == 0
        excerpts = row['quoted_evidence']
        if row['http_status'] == 200:
            assert row['bytes'] > 0 and re.fullmatch('[a-f0-9]{64}', row['sha256'])
        else:
            assert not excerpts and row['error']
        for excerpt in excerpts:
            assert excerpt['id'] not in fragments and excerpt['text_locator'] and excerpt['short_excerpt']
            assert row['evidentiary_role'] == 'term_definitions'
            assert sha(excerpt['short_excerpt'].encode()) == excerpt['excerpt_sha256']
            is_pdf = row['content_type'] == 'application/pdf'
            assert (isinstance(excerpt['pdf_page'], int) and excerpt['pdf_page'] > 0) if is_pdf else excerpt['pdf_page'] is None
            fragments[excerpt['id']] = (row['id'], excerpt)
    return rows, fragments


def check_original_captures(directory, rows):
    result = []
    for row in rows:
        if row['http_status'] != 200:
            continue
        source = directory / f"{row['id']}.body"
        contents = source.read_bytes()
        assert len(contents) == row['bytes'] and sha(contents) == row['sha256'], source
        webpage = PageText()
        if row['content_type'] == 'text/html':
            webpage.feed(contents.decode('utf-8', errors='replace'))
        matches = []
        for excerpt in row['quoted_evidence']:
            if (page := excerpt['pdf_page']) is not None:
                page_text = subprocess.check_output(['pdftotext', '-f', str(page), '-l', str(page), '-layout', str(source), '-']).decode()
            else:
                page_text = ' '.join(webpage.blocks)
            assert norm_space(excerpt['short_excerpt']) in norm_space(page_text), excerpt['id']
            matches.append(excerpt['id'])
        result.append({'id': row['id'], 'sha256': row['sha256'], 'matched_excerpt_ids': matches})
    return result


def check_term_relations(fragments):
    terms = json.loads((HERE / 'term_relations.json').read_text())
    assert terms['fixed_project_commit'] == BASELINE and terms['formal_synonym_relations_added_to_AE'] == 0
    nodes = {row['node_id']: row for row in json.loads(extract_git(TREE))['nodes']}
    spanning = {(row['a_node_id'], row['e_node_id']): row for row in json.loads(extract_git(MAPPING))['mappings']}
    assert nodes['A06.04.04']['name_en'] == nodes['E02.03.01.04']['name_en'] == 'Landscape and spatial ecology'
    same_label = spanning['A06.04.04', 'E02.03.01.04']
    assert same_label['m1_disposition'] == 'phase03_conditional_carried'
    assert same_label['a_to_e'] == 'equivalent'
    summary = []
    for term in terms['terms']:
        assert len(term['candidate_ids']) == 2
        assert {nodes[node]['scheme'] for node in term['candidate_ids']} == {'A', 'E'}
        assert all(link in fragments for link in term['evidence'])
        if (relative := term.get('local_scope_record')):
            assert extract_git(relative)
        if term['source_relation'] == 'authoritative_multilingual_forms_of_same_concept':
            for lang in ('en', 'zh'):
                source_id, excerpt = fragments[f"TERM_{term['id'].replace('BIOLOGICAL_DIVERSITY', 'BIODIVERSITY')}_{lang.upper()}"]
                assert source_id == f'CBD_{lang.upper()}' and term['labels'][lang].casefold() in excerpt['short_excerpt'].casefold()
            assert set(term['evidence']) >= {'LANG_AUTHENTIC_EN', 'LANG_AUTHENTIC_ZH'}
            assert term['candidate_relation'] == 'topic_context_not_whole_node_synonym'
        if term['id'] == 'FOSSIL_OCCURRENCE':
            assert {fragments[key][0] for key in term['evidence']} == {'PBDB_OCCURRENCES', 'SMITHSONIAN_PALEOBIOLOGY'}
            assert term['source_relation'] == 'related_record_and_discipline_non_synonymous'
        summary.append({'id': term['id'], 'source_relation': term['source_relation'],
                        'candidate_relation': term['candidate_relation'],
                        'candidate_preferred_names': {node: [nodes[node]['name_zh'], nodes[node]['name_en']] for node in term['candidate_ids']}})
    assert len(summary) == 4
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture-dir', type=Path, help='optionally validate the original .body response captures and exact source excerpts')
    args = parser.parse_args()
    rows, fragments = checked_receipts()
    terms = check_term_relations(fragments)
    receipt = {'task': '03.08', 'fixed_project_commit': BASELINE, 'recommendation': 'partial', 'g2': 'open',
               'attempted_public_metadata_lookups': len(rows), 'response_counts': dict(sorted(Counter(str(row['http_status']) for row in rows).items())),
               'successful_sources_used_for_terminology': sum(bool(row['quoted_evidence']) for row in rows),
               'registered_evidence_excerpts': len(fragments), 'samples': terms, 'formal_synonym_relations_added_to_AE': 0,
               'offline_scope': 'fingerprints of receipt excerpts, scope links and fixed-version candidate label comparisons'}
    if args.capture_dir:
        receipt['checked_original_capture_bytes_and_locators'] = check_original_captures(args.capture_dir, rows)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
