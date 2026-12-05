"""Integration test: run server first, then validate real HTTP and independently replay response."""
import json,sys,urllib.request,urllib.error
from pathlib import Path
from engine import ROOT,custom_path
sys.path.insert(0,str(ROOT/'g5'))
from independent_audit import audit
url='http://127.0.0.1:8765'
def post(cfg):
    return urllib.request.urlopen(urllib.request.Request(url+'/api/simulate',data=json.dumps(cfg).encode(),headers={'Content-Type':'application/json'},method='POST'),timeout=120)
assert json.load(urllib.request.urlopen(url+'/api/health'))['freeze']==22
assert b'ZAD ALKHALEEJ' in urllib.request.urlopen(url+'/').read()
with post({'onset':5,'duration':3,'regular':0,'transfer':0}) as r:x=json.load(r)
n=0
for name,p in x['policies'].items():
    n+=audit(custom_path(x['meta']['config']),p['days'],p['summary'],name)
    assert all(not d['transfers'] for d in p['days'][4:7])
assert n==90
try:post({'regular':101})
except urllib.error.HTTPError as e:assert e.code==400
else:raise AssertionError('invalid input accepted')
print('PASS real HTTP health, HTML, custom simulation, 90 independently audited network-days and invalid-request rejection')
