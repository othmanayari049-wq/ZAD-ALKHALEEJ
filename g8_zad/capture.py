"""Capture six real ZAD-ALKHALEEJ workspace images from a running local instance (no fixture)."""
import argparse, os
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8771/');p.add_argument('--out',default='ZAD_Dashboard_Photos');a=p.parse_args()
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
    exe=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None)
    browser=w.chromium.launch(executable_path=exe,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(a.url);page.wait_for_selector('#daytiles button');assert page.title().startswith('ZAD-ALKHALEEJ')
    page.wait_for_function("!document.getElementById('run').disabled",timeout=15000)
    def tab(k):
        page.click('[data-tab='+k+']');page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(350)
    def shot(name):
        page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(400);page.screenshot(path=str(out/name),animations='disabled');print(name,flush=True)
    page.select_option('#scenario','P04');page.select_option('#policy','guarded');page.click('#daytiles [data-day="8"]');shot('01_Control_Tower.png')
    page.click('#mzmapfocus');shot('02_Regional_Map.png');page.keyboard.press('Escape')
    tab('optimize');page.click('[data-stage="2"]');page.click('[data-optpair=B_rice]');shot('03_Optimization_Studio.png')
    tab('calculator');page.click('[data-calc=eligible]');shot('04_Calculation_Lab.png')
    tab('theatre');page.select_option('#simscenario','0');page.select_option('#simmetric','ebci');page.click('[data-simtile="12"]');shot('05_Simulation_Theatre.png')
    tab('science');shot('06_Scientific_Evidence.png')
    assert not errors,errors
    browser.close()
print('Captured six dashboard images from local solver-backed application; P04 is a computed preset replay, not a fresh solve.')
