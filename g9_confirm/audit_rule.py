from common import *
from rule import act
import independent_audit as ia, numpy as np
R=json.loads((HERE/'rule.json').read_text());s=R['selected'];prm=(s['theta'],s['phi'],s['alt'],s['tau'])
O={r['id']:r for r in json.loads((HERE/'oracle.json').read_text())};n=0;viol=[];gap=[]
for p in ev.load():
    d=Data(ROOT/'data/g1');P=Planner(d);S=State(d,p['meta'].get('overrides'))
    for row in p['days']:S.observe(row);S.execute(act(S,d,*prm),P)
    r=report(S);n+=ia.audit(p,json.loads(json.dumps(S.audit)),r,'no_share');o=O[p['meta']['id']]
    gap.append(r['cost']-o['cost']);
    if r['cost']<o['lb']-1:viol.append((p['meta']['id'],r['cost'],o['lb']))
print('independent ledger network-days passed',n,'below perfect-info bound:',viol[:5],len(viol));print('mean gap to PI',np.mean(gap))
