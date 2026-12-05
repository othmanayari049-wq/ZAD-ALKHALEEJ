"""Local G8.8 browser smoke test. Run with server active on 8771."""
import csv, json, os, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
summary=json.loads((HERE.parent/'g5/results/summary.json').read_text(encoding='utf-8'))
expected=f"{summary['paired']['guarded']['mean_daily_ebci']['n_positive']}/{summary['complete_paired']}"
url='http://127.0.0.1:8771/'
with sync_playwright() as w:
    browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1600,'height':1000},accept_downloads=True);errors=[]
    page.on('pageerror',lambda x:errors.append(str(x)))
    page.goto(url);page.wait_for_selector('#daytiles button')
    assert page.locator('#daytiles button').count()==30
    assert page.locator('#atlascatalog tbody tr').count()==53
    page.select_option('#atlasmode','air');assert page.locator('#atlascatalog tbody tr').count()==14
    page.select_option('#atlasmode','land');assert page.locator('#atlascatalog tbody tr').count()==9
    page.select_option('#atlasmode','all');page.fill('#atlassearch','Mumbai');assert page.locator('#atlascatalog tbody tr').count()==1
    page.click('#atlascatalog button');assert 'Mumbai' in page.locator('#atlasdetail').inner_text()
    page.click('#atlasclose');assert page.locator('#lab').is_visible();assert page.locator('#c_regular').input_value()=='0'
    page.click('[data-tab=ops]');page.click('#atlasreset');page.select_option('#atlasview','gcc');assert page.locator('#atlasSvg').get_attribute('viewBox')!='0 0 1100 594'
    page.click('#atlasplus');page.click('#atlasreset')
    with page.expect_download() as dl:page.click('#atlasexport')
    assert dl.value.suggested_filename=='ZAD_Atlas_corridors.csv'
    print('PASS Atlas geography, mode filters, search, corridor inspector, class shock mapping, zoom and CSV export',flush=True)
    assert page.locator('#heatmap button').count()==15
    page.click('#network [data-firm=B]');assert page.locator('#twin').is_visible();assert page.locator('#inspectorTitle').inner_text()=='Distributor B'
    page.click('#zoomin');assert page.locator('#twinNetwork svg').get_attribute('viewBox')!='0 0 800 380'
    page.click('[data-tab=ops]');page.click('#daytiles [data-day="12"]');assert page.locator('#daylabel').inner_text()=='12'
    page.select_option('#chartmode','cost');page.select_option('#speed','300');page.click('#play');page.wait_for_function("Number(document.getElementById('day').value)>12");page.click('#play')
    page.click('[data-tab=ledger]');assert page.locator('#inventory tbody tr').count()==5
    page.select_option('#firm','all');assert page.locator('#inventory tbody tr').count()==15
    page.click('[data-tab=analytics]');assert page.locator('#policycards .metric').count()==3
    page.click('[data-tab=lab]');page.click('[data-profile=closed]');assert page.locator('#c_transfer').input_value()=='0';assert page.locator('#shockpreview .shock').count()==12
    page.click('[data-tab=science]');assert expected in page.locator('#evidenceMetrics').inner_text();assert page.locator('#stress tbody tr').count()==21
    page.click('[data-tab=method]');assert page.locator('#method').is_visible()
    page.click('[data-tab=optimize]');assert page.locator('#optsteps button').count()==6;assert page.locator('#optmatrix button').count()==15
    page.click('[data-stage="2"]');assert 'Purchase commitments' in page.locator('#optstage').inner_text()
    page.click('[data-optpair=B_rice]');assert page.locator('#optpairtitle').inner_text()=='Distributor B · Rice'
    page.click('[data-matrix=coverage]');page.click('[data-stage="5"]');assert 'EBCI' in page.locator('#optstage').inner_text()
    page.click('#optplay');page.wait_for_function("document.querySelectorAll('#optsteps button')[1].classList.contains('active')");page.click('#optplay')
    page.click('[data-tab=calculator]')
    for key,expected_cost in [('eligible','6.50'),('reserve','33.50'),('same_day','60.50'),('short_life','65.50'),('zero','60.50'),('disabled','60.50')]:
        page.click('[data-calc='+key+']');assert expected_cost+' QAR' in page.locator('#calceq').inner_text()
    page.click('#calcreset');page.click('#calcplay');page.wait_for_function("document.getElementById('calcplay').textContent.includes('Sweep feasible solutions')");assert '6.00 units' in page.locator('#calctriallabel').inner_text()
    page.click('[data-tab=theatre]');assert page.locator('#simscenario option').count()==9
    page.select_option('#simscenario','0');page.select_option('#simmetric','cost');assert 'did not record' in page.locator('#simplot').inner_text()
    page.select_option('#simmetric','stock');page.select_option('#simscenario','2');page.click('[data-simtile="12"]');assert page.locator('#simdaylabel').inner_text()=='Day 12'
    page.select_option('#simspeed','225');page.click('#simplay');page.wait_for_function("+document.getElementById('simday').value>12");page.click('#simplay')
    with page.expect_download() as dl:page.click('#simexport')
    assert dl.value.suggested_filename=='ZAD_MATLAB_experiment.csv'
    page.keyboard.press('Control+k');assert page.locator('#cmdmodal').is_visible();page.fill('#cmdsearch','optimization');page.click('[data-command=optimize]');assert page.locator('#optimize').is_visible()
    page.click('[data-tab=ops]');page.click('#mzmapfocus');assert page.locator('body').evaluate("e=>e.classList.contains('mz-focusmap')");page.keyboard.press('Escape');assert not page.locator('body').evaluate("e=>e.classList.contains('mz-focusmap')")
    print('PASS decision replay, calculation laboratory, six verified LP cases, MATLAB theatre, command search and map focus',flush=True)
    with page.expect_download() as dl:page.click('#csvexport')
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'daily.csv';dl.value.save_as(path)
        with path.open(newline='',encoding='utf-8') as f:assert len(list(csv.reader(f)))==1351
    with page.expect_download() as dl:page.click('#export')
    assert dl.value.suggested_filename=='ZAD_P04_simulation.json';page.click('#theme');assert not page.locator('body').evaluate("e=>e.classList.contains('dark')")
    mobile=browser.new_page(viewport={'width':390,'height':844});mobile.goto(url);mobile.wait_for_selector('#daytiles button');assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth+2');
    for workspace in ['optimize','calculator','theatre']:
        mobile.click('[data-tab='+workspace+']');assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    mobile.close()
    assert not errors,errors
    print('PASS ZAD-ALKHALEEJ: workspaces, timeline, network zoom, heatmap, analytics, scenario presets, evidence, exports, theme and mobile layout',flush=True)
    if '--live' in sys.argv:
        page.click('[data-tab=lab]');page.wait_for_function("!document.getElementById('run').disabled");page.fill('#c_duration','3');page.fill('#c_regular','0');page.fill('#c_transfer','0');page.click('#run');page.wait_for_function("document.getElementById('scenario').value==='CUSTOM'",timeout=240000)
        assert page.locator('#ops').is_visible();assert page.locator('#daytiles button').count()==30;assert not errors,errors
        page.click('[data-tab=optimize]');page.click('[data-stage="5"]');assert 'CUSTOM' in page.locator('#optcontext').inner_text();assert not errors,errors
        print('PASS new 90-network-day solver run, ZAD-ALKHALEEJ rendering and decision replay',flush=True)
    browser.close()
