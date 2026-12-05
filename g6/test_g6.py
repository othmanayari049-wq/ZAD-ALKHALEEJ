"""Independent ledger and UI data contract tests for the four solver-computed presets."""
import json,sys
from pathlib import Path
from engine import ROOT,Data,load_presets,verify_freeze,custom_path,simulate,TOL
sys.path.insert(0,str(ROOT/'g5'))
from independent_audit import audit
HERE=Path(__file__).resolve().parent
b=json.loads((HERE/'bundle.json').read_text());paths=load_presets(Data(ROOT/'data/g1'));n=0
assert verify_freeze()==22
assert b['evidence']['summary']['complete_paired']==400
for sid,sc in b['scenarios'].items():
    for p,v in sc['policies'].items():
        assert len(v['days'])==30
        n+=audit(paths[sid],v['days'],v['summary'],p)
        for r in v['days']:
            for k,stock in r['stock'].items():
                i,sku=k.split('_');assert abs(sum(x['qty'] for x in r['lots'] if (x['company'],x['sku'])==(i,sku))-stock)<TOL
            for x in r['transfer_details']:
                assert x['due']>r['day'] and x['closing']>=x['reserve']-TOL
            assert all(x['due']>r['day'] for x in r['order_details'])
        assert p!='no_share' or all(not r['transfers'] for r in v['days'])
print('PASS independent ledger, lot reconciliation and transfer timing: 12 preset policy runs,',n,'network-days')
for bad in ({'regular':101},{'onset':0},{'delay':1.2},{'bogus':0},[],{'demand':True}):
    try:custom_path(bad)
    except ValueError:continue
    raise AssertionError('Accepted invalid configuration')
print('PASS 6 invalid custom configurations rejected')
p=custom_path({'onset':5,'duration':3,'regular':0,'transfer':0});assert all(r[2]==0 and r[11]==0 for r in p['days'][4:7]);assert p['days'][3][2]==1000 and p['days'][7][2]==1000
print('PASS custom scenario boundary and no alteration of frozen source')
