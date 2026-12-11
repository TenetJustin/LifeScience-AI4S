"""Open the internal entry point and its linked prototypes on Chromium loopback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit
import hashlib
import json

from playwright.sync_api import expect, sync_playwright


DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
ENTRY_TITLE = '交互研究成果 · LifeScience-AI4S'
ENTRY_HEADING = '交互研究成果'
ENTRY_LINKS = {'taxonomy': '打开双轨分类树', 'catalogue': '打开科学数据目录'}
VIEWPORTS = {'desktop': {'width': 1280, 'height': 800}, 'mobile': {'width': 390, 'height': 844}}


def run_browser_checks(inventory):
    entry = inventory['entry_path']
    sites = inventory['browser_pages']
    permitted_directories = {str(Path(item).parent) for item in (entry, *(site['path'] for site in sites.values()))}
    served = set()

    class LocalHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            relative = unquote(urlsplit(self.path).path).lstrip('/')
            if str(Path(relative).parent) not in permitted_directories or not (ROOT / relative).is_file():
                self.send_error(404)
                return
            served.add(relative)
            super().do_GET()

        def log_message(self, *args):
            pass

    handler = partial(LocalHandler, directory=ROOT)
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f'http://127.0.0.1:{server.server_port}'
    chromium_path = '/usr/bin/chromium'
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=chromium_path, headless=True,
                                                args=['--disable-background-networking', '--disable-sync'])
            runs = {}
            for name, viewport in VIEWPORTS.items():
                context = browser.new_context(viewport=viewport, service_workers='block')
                attempted_external = []

                def local_only(route):
                    if route.request.url.startswith(origin + '/'):
                        route.continue_()
                    else:
                        attempted_external.append(urlsplit(route.request.url).netloc)
                        route.abort()

                context.route('**/*', local_only)
                page = context.new_page()
                response = page.goto(f'{origin}/{entry}', wait_until='networkidle')
                assert response and response.ok, entry
                expect(page).to_have_title(ENTRY_TITLE)
                expect(page.get_by_role('heading', level=1, name=ENTRY_HEADING, exact=True)).to_be_visible()
                sizes = page.evaluate('''() => ({viewport: innerWidth, content: document.documentElement.scrollWidth})''')
                assert sizes['content'] <= sizes['viewport'], sizes
                navigation = {}
                for key, link_name in ENTRY_LINKS.items():
                    site = sites[key]
                    if page.url != f'{origin}/{entry}':
                        page.goto(f'{origin}/{entry}', wait_until='networkidle')
                    link = page.get_by_role('link', name=link_name, exact=True)
                    expect(link).to_be_visible()
                    expect(link).to_be_enabled()
                    box = link.bounding_box()
                    assert box and box['x'] >= 0 and box['x'] + box['width'] <= sizes['viewport'], link_name
                    if link.get_attribute('target') == '_blank':
                        with page.expect_popup() as opened:
                            link.click()
                        next_page = opened.value
                    else:
                        link.click()
                        next_page = page
                    expect(next_page).to_have_url(f"{origin}/{site['path']}")
                    expect(next_page).to_have_title(site['title'])
                    expect(next_page.get_by_role('heading', level=1, name=site['heading'], exact=True)).to_be_visible()
                    controls = []
                    for role, accessible_name in site['controls']:
                        control = next_page.get_by_role(role, name=accessible_name, exact=True)
                        expect(control).to_be_visible()
                        expect(control).to_be_enabled()
                        controls.append({'role': role, 'name': accessible_name})
                    navigation[key] = {'entry_link': link_name, 'target': site['path'], 'title': site['title'],
                                       'heading': site['heading'], 'controls': controls}
                assert not attempted_external, attempted_external
                runs[name] = {'viewport': viewport, 'content_width': sizes['content'], 'navigation': navigation,
                              'external_requests': len(attempted_external)}
                context.close()
            result = {'engine': 'Chromium', 'version': browser.version,
                      'scope': 'loopback only, local entry navigation, headings and control visibility/enabled state',
                      'entry': {'path': entry, 'title': ENTRY_TITLE, 'heading': ENTRY_HEADING},
                      'runs': runs}
            browser.close()
        result['served_sha256'] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in sorted(served)}
        return result
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == '__main__':
    print(json.dumps(run_browser_checks(json.loads((DIRECTORY / 'inventory.json').read_text())),
                     ensure_ascii=False, indent=2))
