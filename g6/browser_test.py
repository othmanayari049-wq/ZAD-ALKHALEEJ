"""Browser smoke tests; optional Playwright and Chromium, local server required."""
import os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((HERE/'ZAD_Research_Demo.html').read_text());page.wait_for_selector('#inventory tbody tr');assert page.locator('#inventory tbody tr').count()==15
    assert page.locator('#run').is_disabled();page.screenshot(path=str(HERE/'operations_preview.png'))
    page.select_option('#firm','B');assert page.locator('#inventory tbody tr').count()==5
    page.select_option('#preset','S05');page.select_option('#policy','no_share');page.locator('#day').evaluate('(el)=>{el.value=30;el.dispatchEvent(new Event("input"))}');assert 'No new supply' in page.locator('#warning').inner_text();assert page.locator('#next').is_disabled();assert 'None' in page.locator('#transfers').inner_text()
    with page.expect_download() as dl:page.click('#export')
    assert dl.value.suggested_filename=='ZAD_S05_simulation.json'
    page.click('[data-tab=evidence]');assert '388/400' in page.locator('#evidenceMetrics').inner_text();assert page.locator('#commodity tbody tr').count()==5;page.screenshot(path=str(HERE/'evidence_preview.png'))
    page.click('[data-tab=method]');assert page.locator('#method').is_visible();assert not errors,errors
    mobile=browser.new_page(viewport={'width':390,'height':844});mobile.set_content((HERE/'ZAD_Research_Demo.html').read_text());mobile.wait_for_selector('#inventory tbody tr');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth+2');mobile.screenshot(path=str(HERE/'mobile_preview.png'));mobile.close()
    print('PASS offline view, day controls, policy/preset/company filters, export, evidence, method and mobile overflow')
    if '--direct' in sys.argv:
        page.goto('http://127.0.0.1:8765/');page.wait_for_function('!document.getElementById("run").disabled');page.locator('details summary').click();page.fill('#c_onset','5');page.fill('#c_duration','3');page.fill('#c_regular','0');page.fill('#c_transfer','0');page.click('#run');page.wait_for_function('document.getElementById("preset").value === "CUSTOM"',timeout=120000);assert 'Completed' in page.locator('#status').inner_text();assert page.locator('#inventory tbody tr').count()==15;assert not errors,errors
        print('PASS live custom request, solver response and browser rendering')
    browser.close()
