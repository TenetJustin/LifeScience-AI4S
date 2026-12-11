"""Replay fixed historical name metadata and its offline explorer interactions."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import unicodedata

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[3]
BASELINE_HTML = '10_prototype/taxonomy_explorer/index.html'
HTML = '10_prototype/taxonomy_history_preview/index.html'
INDEX = '02_taxonomy/science_review/historical_name_index_next/index.json'
BASELINE = '8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4'


def payload(html):
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)[1])


def name_key(value):
    return ' '.join(unicodedata.normalize('NFKC', value).split()).casefold()


def verify_data(page_html):
    previous_html = subprocess.check_output(['git', 'show', f'{BASELINE}:{BASELINE_HTML}'], cwd=ROOT, text=True)
    assert previous_html == (ROOT / BASELINE_HTML).read_text(encoding='utf-8')
    data = payload(page_html)
    history = data.pop('history')
    assert data == payload(previous_html)
    index_bytes = (ROOT / INDEX).read_bytes()
    index = json.loads(index_bytes)
    assert history['commit'] == index['fixed_commit']
    assert (history['previous_version'], history['candidate_version']) == (
        index['historical_version'], index['candidate_version'])
    assert len(history['entries']) == len(index['entries']) == 37
    for row, entry in zip(history['entries'], index['entries']):
        assert (row['track'], row['node'], row['name_reference']) == (
            entry['track'], entry['historical_node_id'], entry['historical_name'])
        assert row['migration_reference'] == {key: entry['candidate_migration'][key] for key in ('path', 'pointer')}
        assert row['targets'] == entry['candidate_migration']['target_ids']
        assert sha256(name_key(row['label']).encode()).hexdigest() == entry['normalized_sha256']
    return history, {
        'baseline_html_sha256': sha256(previous_html.encode()).hexdigest(),
        'round_html_sha256': sha256(page_html.encode()).hexdigest(),
        'history_index_sha256': sha256(index_bytes).hexdigest(),
        'baseline_nodes': len(data['nodes']),
        'baseline_mapping_rows': sum(map(len, data['mappingIndex'].values())) // 2,
    }


def verify_browser(history, html):
    entries = history['entries']
    queries = {(row['track'], row['label']) for row in entries}
    annotations = set()
    external = []
    with sync_playwright() as framework:
        browser = framework.chromium.launch(executable_path='/usr/bin/chromium', headless=True,
                                            args=['--disable-background-networking', '--disable-sync'])
        context = browser.new_context(service_workers='block')
        page = context.new_page()

        def block_web(route):
            external.append(route.request.url)
            route.abort()

        context.route(re.compile(r'^https?://'), block_web)
        page.set_content(html, wait_until='load')
        search = page.get_by_role('searchbox', name='检索节点')
        for selected_track, label in sorted(queries):
            page.locator(f'button[data-track="{selected_track}"]').click()
            original_selection = page.locator('#title').inner_text()
            search.fill(f'　{label}　')
            expect(page.locator('#history')).to_be_visible()
            expect(page.locator('#history-status')).to_contain_text(history['candidate_version'])
            expected = [row for row in entries if row['track'] == selected_track and name_key(row['label']) == name_key(label)]
            matches = page.locator('#history-results li')
            expect(matches).to_have_count(len(expected))
            for idx, row in enumerate(expected):
                match = matches.nth(idx)
                expect(match).to_have_attribute('data-history-node', row['node'])
                expect(match).to_contain_text('候选去向 ' + '、'.join(row['targets']))
                name_ref = row['name_reference']
                migration_ref = row['migration_reference']
                for link, text, ref in ((0, '旧名原字段', name_ref), (1, '迁移原字段', migration_ref)):
                    expect(match.get_by_role('link').nth(link)).to_have_text(f'{text} {ref["pointer"]}')
                    tail = f'/blob/{history["commit"]}/{ref["path"]}'
                    assert match.get_by_role('link').nth(link).get_attribute('href').endswith(tail)
                annotations.add(name_ref['pointer'])
            expect(page.locator('#title')).to_have_text(original_selection)
        search.fill('10.5281/zenodo.15222193')
        expect(page.locator('#history')).to_be_hidden()
        expect(page.locator('#summary')).to_have_text('0 个匹配节点')
        english = next(row for row in entries if row['track'] == selected_track
                       and row['label'].isascii() and row['label'].replace(' ', '').isalpha())
        fullwidth = ''.join(chr(ord(char) + 65248) if char.isalpha() else '　' for char in english['label'])
        search.fill(fullwidth)
        expect(page.locator('#history')).to_be_visible()
        expect(page.locator(f'#history-results [data-history-node="{english["node"]}"]')).to_contain_text(english['label'])
        page.locator('button[data-track="A"]').click()
        expect(search).to_have_value('')
        expect(page.locator('#history')).to_be_hidden()
        browser_version = browser.version
        browser.close()
    assert not external and len(annotations) == len(entries)
    return {'browser': browser_version, 'exact_track_scoped_queries': len(queries),
            'historical_records_resolved': len(annotations),
            'multi_destination_historical_nodes': len({row['node'] for row in entries if len(row['targets']) > 1}),
            'external_requests': len(external), 'automatic_classification': False}


if __name__ == '__main__':
    html = (ROOT / HTML).read_text(encoding='utf-8')
    history, sources = verify_data(html)
    print(json.dumps({'baseline': BASELINE, 'sources': sources, 'browser_replay': verify_browser(history, html),
                      'formal_synonym_or_migration_approval': False, 'g2': 'open', 'passed': True}, indent=2))
