from pathlib import Path
from playwright.sync_api import sync_playwright
import json

root=Path(__file__).resolve().parents[2]
target='http://127.0.0.1:3000/'
errors=[]
checks=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(target)
    assert page.locator('#summary').inner_text()=='310 个节点'
    assert page.locator('button.node').count()==16
    page.get_by_role('button',name='展开全部').click()
    assert page.locator('button.node').count()==310
    page.get_by_role('button',name='收起全部').click()
    assert page.locator('button.node').count()==16
    checks.append('A roots, expand all, collapse all')
    query=page.get_by_role('searchbox')
    query.fill('参考基因组')
    assert '1 个匹配节点'==page.locator('#summary').inner_text()
    selected=page.locator('[data-focus-key="node-A01.01.01"]')
    selected.focus()
    selected.press('Enter')
    assert page.locator('#title').inner_text().startswith('A01.01.01')
    page.locator('#maps button').first.click()
    assert page.locator('#treeTitle').inner_text()=='方案 E'
    assert 'E01.01.01.01' in page.locator('#title').inner_text()
    assert page.locator('#summary').inner_text()=='332 个节点'
    assert 'A01.01.01' in page.locator('#maps button').first.inner_text()
    checks.append('search, selection, bilingual data, cross-track jump and inverse')
    query.fill('scientific agents')
    assert page.locator('#summary').inner_text()=='1 个匹配节点'
    query.fill('abcdef / no match')
    assert '没有符合条件' in page.locator('#explorer').inner_text()
    query.fill('')
    assert page.locator('#summary').inner_text()=='332 个节点'
    page.get_by_role('button',name='展开全部').click()
    assert page.locator('button.node').count()==332
    checks.append('English and empty results, E expand all')
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
    page.locator('[data-track="A"]').click()
    assert page.locator('#summary').inner_text()=='310 个节点'
    checks.append('mobile width and track switch')
    browser.close()
assert not errors,errors
out=root/'11_validation/audit_reports/phase_03_explorer_smoke.json'
out.write_text(json.dumps({'result':'pass','browser':'Chromium via Playwright','checks':checks,'browser_errors':errors},ensure_ascii=False,indent=2)+'\n')
print('Explorer smoke checks passed')
