#!/usr/bin/env python3
"""Replay representative interactions with a loopback-only Chromium profile."""

import argparse
from contextlib import contextmanager
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
APP = ROOT / "10_prototype" / "dataset_catalog"
ROUTE = "/10_prototype/dataset_catalog/"
BASELINE = "800850c73f32204cad938a9bfcb590c94337f0f1"
DESKTOP = {"width": 1280, "height": 900}
NARROW = {"width": 390, "height": 844}
expect.set_options(timeout=2500)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if not urlsplit(self.path).path.startswith(ROUTE):
            self.send_error(404)
            return
        super().do_GET()

    def do_HEAD(self):
        if not urlsplit(self.path).path.startswith(ROUTE):
            self.send_error(404)
            return
        super().do_HEAD()


@contextmanager
def local_server():
    handler = partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


class BrowserCases:
    def __init__(self, browser, origin):
        self.browser = browser
        self.origin = origin
        self.results = []
        self.local_files = set()
        self.external_destinations = set()

    def run(self, name, tasks, check, viewport=DESKTOP):
        session = self.browser.new_context(viewport=viewport, accept_downloads=True, service_workers="block")
        errors = []
        new_external_destinations = set()

        def intercept(route):
            target = urlsplit(route.request.url)
            if route.request.url.startswith(f"{self.origin}/"):
                location = target.path.removeprefix(ROUTE) or "index.html"
                if target.path.startswith(ROUTE) and (APP / location).is_file():
                    self.local_files.add(location)
                route.continue_()
            else:
                new_external_destinations.add(target.netloc or target.scheme)
                route.abort()

        session.route("**/*", intercept)
        page = session.new_page()
        page.set_default_timeout(2500)
        page.on("pageerror", lambda error: errors.append(str(error)))
        result = {"case": name, "tasks": tasks, "viewport": viewport}
        try:
            response = page.goto(f"{self.origin}{ROUTE}", wait_until="load")
            assert response and response.status == 200, "The catalogue landing page did not load"
            observations = check(page)
            if errors or new_external_destinations:
                raise AssertionError(f"Unexpected page exceptions {errors} or external destinations {sorted(new_external_destinations)}")
            result.update(passed=True, observations=observations)
        except Exception as error:
            result.update(passed=False, error=str(error).replace(self.origin, "<loopback>"))
        finally:
            self.external_destinations.update(new_external_destinations)
            session.close()
        self.results.append(result)

    def report(self):
        fingerprints = {path: hashlib.sha256((APP / path).read_bytes()).hexdigest() for path in sorted(self.local_files)}
        passed = sum(item["passed"] for item in self.results)
        return {"baseline": BASELINE, "browser": f"Chromium {self.browser.version}",
                "playwright": importlib.metadata.version("playwright"), "route": ROUTE,
                "scope": "synthetic catalogue, isolated headless browser, loopback only",
                "app_paths_sha256": fingerprints, "external_destinations_blocked": sorted(self.external_destinations),
                "actual_assets_accessed": 0, "granted_permissions": 0, "real_user_acceptance_sessions": 0,
                "gates": {"G2": "open", "G3": "open"}, "passed": passed, "total": len(self.results), "cases": self.results}


WET_NEW = "DEMO-WETLAND-2024"
WET_OLD = "DEMO-WETLAND-2023"
TIDAL = "DEMO-TIDAL-COVER"
PHENOLOGY = "DEMO-PHENOLOGY"
BIRDS = "DEMO-BIRD-VISITS"
BIBLIO = "DEMO-ECO-BIBLIO"
UNCLASSIFIED = "DEMO-INDEX-PENDING"
A_RECORDS = [WET_NEW, WET_OLD, PHENOLOGY, BIRDS, BIBLIO]
E_RECORDS = [*A_RECORDS, TIDAL]
ALL_RECORDS = [*E_RECORDS, UNCLASSIFIED]


def ready(page):
    expect(page.get_by_role("heading", name="科学数据目录")).to_be_visible()
    expect(page.get_by_role("searchbox", name="关键词或索书号")).to_be_enabled()
    expect(page.locator("#snapshot-name")).to_contain_text("catalog-demo-1")


def choose(page, view):
    page.get_by_role("radio", name=view, exact=True).check()


def query(page, value):
    page.get_by_role("searchbox", name="关键词或索书号").fill(value)


def record_ids(page, expected):
    buttons = page.locator("#results [data-record-id]")
    expect(buttons).to_have_count(len(expected))
    found = buttons.evaluate_all("elements => elements.map(element => element.dataset.recordId)")
    assert sorted(found) == sorted(expected), f"Visible record identities {found}, expected {expected}"
    return sorted(found)


def open_record(page, record_id):
    page.locator(f"#results [data-record-id='{record_id}']").click()
    expect(page.locator("#detail-content")).to_contain_text(record_id)
    return page.locator("#detail-content")


def all_modes(page):
    ready(page)
    observed = {"A": record_ids(page, A_RECORDS)}
    expect(page.locator("#track-information")).to_contain_text("A-demo.1")
    choose(page, "E 轨")
    observed["E"] = record_ids(page, E_RECORDS)
    expect(page.locator("#track-information")).to_contain_text("E-demo.1")
    choose(page, "全部题录")
    observed["metadata"] = record_ids(page, ALL_RECORDS)
    return observed


def unclassified_discovery(page):
    ready(page)
    query(page, "沉积物观测文献")
    record_ids(page, [])
    choose(page, "E 轨")
    record_ids(page, [])
    choose(page, "全部题录")
    found = record_ids(page, [UNCLASSIFIED])
    detail = open_record(page, UNCLASSIFIED)
    expect(detail.get_by_text("待分类", exact=True)).to_have_count(2)
    return {"metadata_query": found, "A_matches": 0, "E_matches": 0}


def tree_expand(page):
    ready(page)
    tree = page.get_by_role("navigation", name="分类树")
    fold = tree.get_by_role("button", name="折叠 生态主题", exact=True)
    branch = tree.get_by_role("button", name="生态系统观测 A-DEMO-01.01", exact=True)
    child = tree.get_by_role("button", name="湿地地表变化 A-DEMO-01.01.01", exact=True)
    if fold.is_visible():
        fold.click()
    expect(branch).not_to_be_visible()
    tree.get_by_role("button", name="展开 生态主题", exact=True).click()
    expect(branch).to_be_visible()
    expect(tree.get_by_role("button", name="折叠 生态主题", exact=True)).to_have_attribute("aria-expanded", "true")
    expect(child).not_to_be_visible()
    tree.get_by_role("button", name="展开 生态系统观测", exact=True).click()
    child.click()
    expect(child).to_have_attribute("aria-pressed", "true")
    found = record_ids(page, [WET_NEW, WET_OLD])
    return {"expanded_nodes": ["生态主题", "生态系统观测"], "selected_node": "湿地地表变化", "records": found}


def call_number_search(page):
    ready(page)
    query(page, "A-DEMO-01.01.01")
    a = record_ids(page, [WET_NEW, WET_OLD])
    choose(page, "E 轨")
    cross_track = record_ids(page, [])
    query(page, "E-DEMO-01.01.01")
    e = record_ids(page, [WET_NEW, WET_OLD, TIDAL])
    return {"A_code": a, "A_code_in_E": cross_track, "E_code": e}


def filters_and_exact_evidence(page):
    ready(page)
    query(page, "河口 湿地")
    page.get_by_label("数据格式").select_option("GeoTIFF")
    page.get_by_label("发行版本").select_option("2024-demo.2")
    found = record_ids(page, [WET_NEW])
    detail = open_record(page, WET_NEW)
    detail.get_by_text("合成前版号", exact=True).click()
    evidence = detail.locator("details[open]").filter(has_text="合成前版号")
    expect(evidence).to_contain_text("/records/1/release")
    expect(evidence).to_contain_text("2023-demo.1")
    detail.get_by_text("合成发行说明", exact=True).click()
    own_evidence = detail.locator("details[open]").filter(has_text="合成发行说明")
    expect(own_evidence).to_contain_text("/records/0/summary")
    expect(own_evidence).to_contain_text("记录模拟的表层水域、泥滩与湿地植被类别")
    return {"intersection": found, "source_paths": ["/records/1/release", "/records/0/summary"],
            "prior_release_value": "2023-demo.1"}


def relation_and_history(page):
    ready(page)
    detail = open_record(page, WET_NEW)
    expect(detail).to_contain_text("2024-demo.2")
    expect(detail).to_contain_text("2023-demo.1")
    detail.get_by_role("button", name="查看 2023-demo.1", exact=True).click()
    expect(detail).to_contain_text(WET_OLD)
    expect(detail).to_contain_text("2023-demo.1")
    open_record(page, WET_NEW)
    detail.get_by_role("button", name="替代旧版 · 合成示例 · 河口湿地地表覆盖格网 2023", exact=True).click()
    expect(detail).to_contain_text(WET_OLD)
    open_record(page, WET_NEW)
    detail.get_by_role("button", name="派生自 · 合成示例 · 潮滩岸线覆盖格网", exact=True).click()
    expect(detail).to_contain_text(TIDAL)
    expect(detail).to_contain_text("2024-demo.1")
    return {"starting_release": "2024-demo.2", "older_exact_record": WET_OLD, "derivation_target": TIDAL}


def export_snapshot(page):
    with page.expect_download() as completed:
        page.get_by_role("button", name="导出目录", exact=True).click()
    download = completed.value
    path = download.path()
    assert path is not None and download.suggested_filename.endswith(".json"), "Catalogue export was not a JSON download"
    return json.loads(path.read_text(encoding="utf-8"))


def import_snapshot(page, snapshot):
    with page.expect_file_chooser() as uploading:
        page.get_by_role("button", name="导入目录", exact=True).click()
    uploading.value.set_files({"name": "catalogue-fixture.json", "mimeType": "application/json",
                               "buffer": json.dumps(snapshot, ensure_ascii=False).encode("utf-8")})


def import_export_roundtrip(page):
    ready(page)
    choose(page, "全部题录")
    original = export_snapshot(page)
    assert original["snapshot"] == "catalog-demo-1" and original["synthetic"] is True
    assert sorted(row["id"] for row in original["records"]) == sorted(ALL_RECORDS)
    modified = json.loads(json.dumps(original))
    modified["snapshot"] = "catalog-review-fixture-2"
    modified["label"] = "合成目录回转复验"
    pending = next(record for record in modified["records"] if record["id"] == UNCLASSIFIED)
    pending["title"] = "合成示例 · 独立导入回转锚点"
    import_snapshot(page, modified)
    expect(page.locator("#snapshot-name")).to_contain_text("catalog-review-fixture-2")
    choose(page, "全部题录")
    query(page, "独立导入回转锚点")
    assert record_ids(page, [UNCLASSIFIED]) == [UNCLASSIFIED]
    query(page, "")
    observed = export_snapshot(page)
    assert observed == modified, "JSON round-trip changed at least one field in the imported fixed snapshot"
    return {"original_records": len(original["records"]), "roundtrip_records": len(observed["records"]),
            "snapshot": observed["snapshot"], "schema_version": observed["schema_version"],
            "tracks": {name: item["version"] for name, item in observed["tracks"].items()}}


def unresolved_links(page):
    ready(page)
    modified = export_snapshot(page)
    modified["snapshot"] = "catalog-review-unresolved"
    item = next(record for record in modified["records"] if record["id"] == WET_NEW)
    item["evidence"][0]["locator"] = "/records/0/absent_fixture_value"
    item["relations"].append({"kind": "references", "target": "DEMO-NOT-IN-SNAPSHOT"})
    import_snapshot(page, modified)
    expect(page.locator("#snapshot-name")).to_contain_text("catalog-review-unresolved")
    detail = open_record(page, WET_NEW)
    detail.get_by_text("合成发行说明", exact=True).click()
    evidence = detail.locator("details[open]").filter(has_text="合成发行说明")
    expect(evidence).to_contain_text("/records/0/absent_fixture_value")
    expect(evidence).to_contain_text("本快照无可定位的对应字段。")
    expect(detail.get_by_text("参见 · DEMO-NOT-IN-SNAPSHOT", exact=True)).to_be_visible()
    expect(detail.get_by_role("button", name="参见 · DEMO-NOT-IN-SNAPSHOT", exact=True)).to_have_count(0)
    return {"unresolved_pointer_has_explicit_message": True, "unknown_relation_target_has_no_navigation": True}


def failed_import_preserves_snapshot(page):
    ready(page)
    choose(page, "全部题录")
    valid = export_snapshot(page)
    unsupported = {**valid, "schema_version": "catalog-fixture-upcoming"}
    import_snapshot(page, unsupported)
    expect(page.get_by_role("status")).to_contain_text("导入未完成，原目录已保留。")
    assert record_ids(page, ALL_RECORDS) == sorted(ALL_RECORDS)
    observed = export_snapshot(page)
    assert observed == valid, "An unsupported import changed the active fixture"
    return {"active_snapshot": observed["snapshot"], "visible_records": len(observed["records"]),
            "unsupported_schema_rejected": unsupported["schema_version"]}


def empty_and_recover(page):
    ready(page)
    query(page, "合成测试无匹配条目-137")
    found = record_ids(page, [])
    expect(page.get_by_text("未找到符合条件的题录", exact=True)).to_be_visible()
    page.get_by_role("button", name="清除筛选", exact=True).click()
    expect(page.get_by_text("未找到符合条件的题录", exact=True)).not_to_be_visible()
    recovered = record_ids(page, A_RECORDS)
    return {"empty_matches": found, "restored_records": recovered}


def narrow_interaction(page):
    ready(page)
    dimensions = page.evaluate("""() => ({width: innerWidth, layout: document.documentElement.scrollWidth})""")
    assert dimensions["width"] == NARROW["width"] and dimensions["layout"] <= dimensions["width"], dimensions
    choose(page, "全部题录")
    query(page, "湖滨鸟类")
    found = record_ids(page, [BIRDS])
    detail = open_record(page, BIRDS)
    expect(detail.get_by_text("合成内容说明", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="导入目录", exact=True)).to_be_enabled()
    after = page.evaluate("""() => document.documentElement.scrollWidth""")
    assert after <= dimensions["width"], "Opening the record overflows the narrow viewport"
    return {"viewport_width": dimensions["width"], "max_page_width": max(dimensions["layout"], after), "interactive_record": found}


def registered_cases(suite):
    suite.run("switch_a_e_and_metadata", ["13.10", "13.11"], all_modes)
    suite.run("unclassified_discovery_only_in_metadata_view", ["13.10", "13.11"], unclassified_discovery)
    suite.run("expand_two_hierarchy_levels_and_select_child", ["13.11"], tree_expand)
    suite.run("call_number_remains_track_specific", ["13.11"], call_number_search)
    suite.run("combined_filters_with_exact_fixture_evidence", ["13.12"], filters_and_exact_evidence)
    suite.run("navigate_history_and_derived_target", ["13.13", "13.14"], relation_and_history)
    suite.run("import_and_export_a_distinct_fixture_snapshot", ["13.14"], import_export_roundtrip)
    suite.run("unresolved_evidence_and_relation_stay_unresolved", ["13.12", "13.13"], unresolved_links)
    suite.run("unsupported_import_preserves_previous_snapshot", ["13.14"], failed_import_preserves_snapshot)
    suite.run("display_empty_state_and_clear_filters", ["13.10", "13.12"], empty_and_recover)
    suite.run("basic_narrow_mode_search_and_details", ["13.10"], narrow_interaction, NARROW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", default=os.environ.get("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
                        help="Path to the local Chromium executable")
    options = parser.parse_args()
    if not options.chromium:
        parser.error("A local Chromium executable is required")
    if not (APP / "index.html").is_file():
        parser.error("The prototype is not present at 10_prototype/dataset_catalog/index.html")
    with local_server() as origin, sync_playwright() as toolkit:
        browser = toolkit.chromium.launch(executable_path=options.chromium, headless=True,
                                         args=["--disable-background-networking", "--disable-sync", "--no-first-run"])
        try:
            suite = BrowserCases(browser, origin)
            registered_cases(suite)
            result = suite.report()
        finally:
            browser.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["total"] and result["passed"] == result["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
