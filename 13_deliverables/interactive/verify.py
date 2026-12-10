import argparse
from functools import partial
from hashlib import sha256
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
from threading import Thread


ROOT = Path(__file__).resolve().parents[2]
BASELINE = 'bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649'
PORTAL = '13_deliverables/interactive/index.html'
TREE = '10_prototype/taxonomy_explorer/index.html'
CATALOG = '10_prototype/dataset_catalog'
SOURCES = (TREE, *(f'{CATALOG}/{name}' for name in (
    'index.html', 'catalog.css', 'catalog.mjs', 'catalog-core.mjs', 'catalog.fixture.json',
)))
LINKS = {
    TREE, f'{CATALOG}/index.html', '13_deliverables/interactive/README.md',
    'PROJECT_STATUS.md', '11_validation/audit_reports/taxonomy_topology_audit_next/README.md',
    '11_validation/audit_reports/dataset_catalog_prototype_next/README.md',
}


class PageLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.destinations = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.destinations.append(dict(attrs)['href'])


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, _format, *_args):
        pass


def verify_static():
    portal = ROOT / PORTAL
    destinations = [
        (portal.parent / href).resolve().relative_to(ROOT).as_posix()
        for href in PageLinks(portal.read_text(encoding='utf-8')).destinations
    ]
    assert len(destinations) == len(LINKS) and set(destinations) == LINKS
    assert all((ROOT / path).is_file() for path in destinations)

    input_hashes = {}
    for source in SOURCES:
        original = subprocess.check_output(['git', 'show', f'{BASELINE}:{source}'], cwd=ROOT)
        assert (ROOT / source).read_bytes() == original, source
        input_hashes[source] = sha256(original).hexdigest()
    return {
        'baseline': BASELINE,
        'entry': PORTAL,
        'entry_sha256': sha256(portal.read_bytes()).hexdigest(),
        'resolved_links': destinations,
        'unchanged_input_sha256': input_hashes,
    }


def verify_browser(chromium):
    from playwright.sync_api import expect, sync_playwright

    handler = partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}/'
        errors, external = [], []

        def allow_local(route):
            if route.request.url.startswith(base):
                route.continue_()
                return
            external.append(route.request.url)
            route.abort()

        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=chromium)
                page = browser.new_page(viewport={'width': 390, 'height': 844})
                page.route('**/*', allow_local)
                page.on('pageerror', lambda error: errors.append(str(error)))
                response = page.goto(base + PORTAL)
                assert response.ok
                expect(page.get_by_role('heading', name='交互研究成果')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
                page.keyboard.press('Tab')
                tree_link = page.get_by_role('link', name='打开双轨分类树')
                expect(tree_link).to_be_focused()
                page.keyboard.press('Enter')
                expect(page.locator('#treeTitle')).to_have_text('方案 A')
                expect(page.locator('#summary')).to_have_text('310 个节点')
                page.locator('[data-track="E"]').click()
                expect(page.locator('#summary')).to_have_text('332 个节点')
                page.locator('#search').fill('E05.03')
                page.locator('[data-focus-key="node-E05.03"]').click()
                expect(page.locator('#definition')).not_to_be_empty()
                page.locator('#search').fill('')
                page.locator('#expand').click()
                assert page.locator('button.node').count() == 332

                page.set_viewport_size({'width': 1280, 'height': 900})
                response = page.goto(base + PORTAL)
                assert response.ok
                page.get_by_role('link', name='打开科学数据目录').click()
                expect(page.get_by_text('研究原型 · 合成元数据')).to_be_visible()
                page.locator('input[value="metadata"]').check()
                expect(page.locator('#results > li')).to_have_count(7)
                page.locator('#query').fill('DEMO-WETLAND')
                expect(page.locator('#results > li')).to_have_count(2)
                expect(page.locator('#export-button')).to_be_enabled()
                version = browser.version
                browser.close()
        finally:
            server.shutdown()
            thread.join()
    assert not errors and not external, (errors, external)
    return {
        'chromium': version,
        'cases': ['mobile_layout_and_keyboard', 'historic_tree_switch_search_expand',
                  'desktop_catalog_load_mode_search'],
        'external_requests': len(external),
        'page_errors': len(errors),
        'real_assets_accessed': 0,
        'status': 'pass',
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--browser', action='store_true')
    parser.add_argument('--chromium')
    args = parser.parse_args()
    result = {'static': verify_static()}
    if args.browser:
        result['loopback_browser'] = verify_browser(args.chromium)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
