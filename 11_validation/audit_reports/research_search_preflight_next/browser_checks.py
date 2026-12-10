"""Exercise existing research search views in Chromium with an isolated loopback service."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[3]
TREE = '10_prototype/taxonomy_explorer/index.html'
CATALOGUE = '10_prototype/dataset_catalog/index.html'
TREE_BRANCHES = {'群落结构、物种互作及食物网': {'A': 'A06.03.02', 'E': 'E02.02.01.02'},
                 '生命起源与古生物学': {'A': 'A06.02.01', 'E': 'E02.01.02.01'},
                 '生物地理与物种分布': {'A': 'A06.03.03', 'E': 'E02.02.01.03'}}
REAL_DOI = '10.5281/zenodo.15222193'


def check_tree(page, base):
    page.goto(base + '/' + TREE, wait_until='load')
    expect(page.get_by_role('heading', level=1, name='生命科学双轨分类树')).to_be_visible()
    found = {}
    search = page.get_by_role('searchbox', name='检索节点')
    for label, tracks in TREE_BRANCHES.items():
        result = {}
        for track, key in tracks.items():
            page.locator(f'button[data-track="{track}"]').click()
            search.fill(label)
            expect(page.locator('#summary')).to_have_text('1 个匹配节点')
            page.locator(f'button[data-focus-key="node-{key}"]').click()
            expect(page.locator('#title')).to_have_text(f'{key} {label}')
            expect(page.locator('#path')).to_contain_text(label)
            result[track] = key
        found[label] = result
    for track in 'AE':
        page.locator(f'button[data-track="{track}"]').click()
        search.fill(REAL_DOI)
        expect(page.locator('#summary')).to_have_text('0 个匹配节点')
        expect(page.locator('#explorer')).to_contain_text('没有符合条件的节点。')
    return {'theme_queries': found, 'real_doi_absent_as_node': True, 'tree_scope': 'Phase 03 V1.0'}


def check_catalogue(page, base):
    page.goto(base + '/' + CATALOGUE, wait_until='networkidle')
    expect(page.get_by_role('heading', level=1, name='科学数据目录')).to_be_visible()
    expect(page.locator('#snapshot-name')).to_contain_text('catalog-demo-1')
    query = page.get_by_role('searchbox', name='关键词或索书号')
    output = page.locator('#results [data-record-id]')
    roles = ('A 轨', 'E 轨', '全部题录')
    empty = {}
    for mode in roles:
        page.get_by_role('radio', name=mode, exact=True).check()
        query.fill(REAL_DOI)
        expect(output).to_have_count(0)
        expect(page.get_by_text('可清除筛选或切换到全部题录。')).to_be_visible()
        empty[mode] = 0
    query.fill('河口 湿地')
    page.get_by_label('数据格式').select_option('GeoTIFF')
    page.get_by_label('发行版本').select_option('2024-demo.2')
    expect(output).to_have_count(1)
    exact = output.first.get_attribute('data-record-id')
    assert exact == 'DEMO-WETLAND-2024'
    output.first.click()
    detail = page.locator('#detail-content')
    expect(detail).to_contain_text('2024-demo.2')
    detail.get_by_text('合成前版号', exact=True).click()
    evidence = detail.locator('details[open]').filter(has_text='合成前版号')
    expect(evidence).to_contain_text('/records/1/release')
    expect(evidence).to_contain_text('2023-demo.1')
    return {'public_real_doi_matches_by_view': empty, 'synthetic_combined_filter_result': exact,
            'prior_synthetic_release_evidence': {'pointer': '/records/1/release', 'value': '2023-demo.1'}}


def run_browser():
    permitted = {str(Path(p).parent) for p in (TREE, CATALOGUE)}

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            relative = unquote(urlsplit(self.path).path).lstrip('/')
            if str(Path(relative).parent) not in permitted or not (ROOT / relative).is_file():
                self.send_error(404)
            else:
                super().do_GET()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=ROOT))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as framework:
            browser = framework.chromium.launch(executable_path='/usr/bin/chromium', headless=True,
                                                args=['--disable-background-networking', '--disable-sync'])
            context = browser.new_context(service_workers='block')
            external = []

            def local_only(route):
                if route.request.url.startswith(base + '/'):
                    route.continue_()
                else:
                    external.append(urlsplit(route.request.url).netloc)
                    route.abort()

            context.route('**/*', local_only)
            page = context.new_page()
            tree = check_tree(page, base)
            catalog = check_catalogue(page, base)
            assert not external
            result = {'mode': 'Chromium headless loopback', 'chromium': browser.version, 'tree': tree,
                      'catalogue': catalog, 'external_requests': len(external)}
            browser.close()
            return result
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
