"""G6 adapter. Frozen G4 solver is not modified; all inputs and actions are simulated."""
import copy, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'g4'))
from controller import Data, Planner, State, OPTIONS, step, report, num, H, TOL
from development import compare

POLICIES = {'no_share': (OPTIONS[:2], False), 'cooperative': (OPTIONS, False), 'guarded': (OPTIONS, True)}
PRESETS = {'P01': 'Normal operations', 'P04': 'Localized disruption at B', 'P12': 'Market-wide disruption', 'S05': 'No new supply'}
UNITS = {'rice':'kg','sugar':'kg','oil':'L','flour':'kg','milk':'L'}

def verify_freeze():
    f = json.loads((ROOT/'g4/POLICY_FREEZE.json').read_text())
    hashes = f['sha256'] | f['data_sha256']
    for p,h in hashes.items():
        if hashlib.sha256((ROOT/p).read_bytes()).hexdigest() != h:
            raise ValueError('Frozen input/source mismatch: '+p)
    return len(hashes)

def load_presets(d):
    return {p['meta']['id']:p for p in d.paths('planning')+d.paths('stress') if p['meta']['id'] in PRESETS}

def custom_path(config):
    # Only scenario inputs change; G4 forecast, budgets and objective remain frozen.
    fields={'onset':(1,30,5),'duration':(1,30,12),'regular':(0,100,45),'alternate':(0,100,85),'emergency':(0,100,100),'demand':(75,170,120),'local_demand':(75,160,125),'local_access':(0,100,40),'price':(100,160,115),'delay':(0,8,3),'transfer':(0,100,100)}
    vals={}
    if not isinstance(config,dict) or set(config)-set(fields):raise ValueError('Unknown configuration field')
    for k,(lo,hi,default) in fields.items():
        v=config.get(k,default)
        if type(v) is not int or not lo<=v<=hi:raise ValueError(f'{k} must be an integer from {lo} to {hi}')
        vals[k]=v
    rows=[]
    for t in range(1,H+1):
        r=[t,1000,1000,1000,1000,1000,0,0,0,1000,1000,1000,1000,1000,1000,1000,1000,'observed']
        if vals['onset']<=t<vals['onset']+vals['duration']:
            for idx,k in [(1,'demand'),(2,'regular'),(3,'alternate'),(4,'emergency'),(5,'price'),(9,'local_demand'),(10,'local_access'),(11,'transfer')]:r[idx]=10*vals[k]
            r[6]=vals['delay']
        rows.append(r)
    return {'meta':{'id':'CUSTOM','family':'user_defined','probability':None,'overrides':{},'config':vals},'days':rows}

def simulate(path):
    d=Data(ROOT/'data/g1');P=Planner(d);outputs={}
    for name,(opts,guard) in POLICIES.items():
        s=State(d,path['meta'].get('overrides'));logs=[]
        for row in path['days']:
            s,a=step(s,P,row,opts,guard)
            rec=copy.deepcopy(s.audit[-1]);rec['cost']=dict(s.cost);rec['lots']=[dict(company=i,sku=k,id=b[0],expiry=b[1],qty=b[2]) for i,k in d.it for b in s.lots[i,k]]
            rec['order_details']=[dict(company=i,supplier=z,sku=k,qty=q,price=s.quotes[z,k][1],due=s.t+s.quotes[z,k][2]) for (i,z,k),q in a['orders'].items()]
            rec['transfer_details']=[dict(donor=i,recipient=j,sku=k,qty=q,due=s.t+int(P.arc[i,j]['lead_days']),reserve=num(d.it[i,k],'donor_reserve_native'),closing=s.stock(i,k),min_life=num(P.right[i,j,k],'minimum_remaining_life_on_receipt')) for (i,j,k),q in a['transfers'].items()]
            rec['reason']=a.get('reason');rec['observed']={'demand':row[1]/10,'regular':row[2]/10,'alternate':row[3]/10,'emergency':row[4]/10,'local_access':row[10]/10,'delay':row[6],'price':row[5]/10,'transfer':row[11]/10,'local_demand':row[9]/10}
            # Replay same day's accepted actions in State.execute happened in step; no future info to solver.
            logs.append(rec)
        result=report(s);result['demand']={i+'_'+k:s.dem[i,k] for i,k in d.it};outputs[name]={'summary':result,'days':logs}
    for n in ('cooperative','guarded'):
        outputs[n]['summary']['comparison']=compare(outputs['no_share']['summary'],outputs[n]['summary'],d,path['meta'].get('overrides',{}))
    return {'id':path['meta']['id'],'name':PRESETS.get(path['meta']['id'],'Custom disruption'),'kind':'synthetic development simulation' if path['meta']['id']!='CUSTOM' else 'new synthetic what-if simulation','meta':path['meta'],'policies':outputs,'units':UNITS,'reserves':{i+'_'+k:num(v,'donor_reserve_native') for (i,k),v in d.it.items()},'budgets':{i:0 if path['meta'].get('overrides',{}).get('zero_cash') else num(v,'cash') for i,v in d.f.items()}}

def evidence():
    r=ROOT/'g5/results';s=json.loads((r/'summary.json').read_text());a=json.loads((r/'independent_audit.json').read_text());u=json.loads((r/'supplement.json').read_text())
    if s['complete_paired']!=400 or s['incomplete'] or a['status']!='PASS' or a['verified_policy_runs']!=1200 or u['settlement_errors']:raise ValueError('G5 evidence incomplete or audit failed')
    return {'summary':s,'audit':a,'supplement':u,'source':'G5 result files; commit ef758065d0f665298b80b6689d494d93eb4d3032','freeze':verify_freeze()}

def build_bundle():
    d=Data(ROOT/'data/g1');result={'evidence':evidence(),'scenarios':{}}
    for sid,p in load_presets(d).items():
        result['scenarios'][sid]=simulate(p);print('Computed preset',sid,flush=True)
    return result
