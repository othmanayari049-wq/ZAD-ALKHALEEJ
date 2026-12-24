from common import *
from rule import act
from rule_share import transfers
import numpy as np
V=[('base',{}),('reserve_half',{'reserve':.5}),('reserve_double',{'reserve':2}),('penalty_half',{'pen':.5}),('penalty_double',{'pen':2}),('transfer_cost_double',{'tc':2})]
RS=json.loads((HERE/'rule_share.json').read_text())['selected'];R=json.loads((HERE/'rule.json').read_text())['selected'];prm=(R['theta'],R['phi'],R['alt'],R['tau']);ab=(RS['a'],RS['b'])
paths=sample(120,20261226,'S');ids=np.random.default_rng(3).integers(0,120,(10000,120));out={}
for name,m in V:
    d=Data(ROOT/'data/g1')
    for it in d.it.values():
        it['donor_reserve_native']=num(it,'donor_reserve_native')*m.get('reserve',1);it['terminal_shortfall_penalty_qar_per_unit']=num(it,'terminal_shortfall_penalty_qar_per_unit')*m.get('pen',1)
    for p in d.p.values():p['shortage']=num(p,'shortage')*m.get('pen',1)
    P=Planner(d)
    for r in P.right.values():r['transfer_cash_qar_per_unit']=num(r,'transfer_cash_qar_per_unit')*m.get('tc',1)
    res=[]
    for p in paths:
        z=[]
        for sh in(False,True):
            S=State(d,{})
            for row in p['days']:
                S.observe(row);x=act(S,d,*prm)
                if sh:x['transfers']=transfers(S,d,P,*ab,x['orders'])
                S.execute(x,P)
            z.append(report(S))
        res.append(z)
    o={}
    for k in('cost','mean_daily_ebci','normalized_shortage_pct'):
        a=np.array([z[0][k] for z in res]);b=np.array([z[1][k] for z in res]);dd=b-a;o[k]=[float(a.mean()),float(b.mean()),float(dd.mean()),*[float(q) for q in np.quantile(dd[ids].mean(1),[.025,.975])]]
    out[name]=o;print(name,{k:np.round(v,2).tolist() for k,v in o.items()},flush=True)
json.dump(out,open(HERE/'sens_rule.json','w'),indent=1)
g=json.loads((HERE/'rule_share.json').read_text())['grid'];print('grid pairs cheaper than no sharing',sum(x['cost']<R['cost'] for x in g),len(g),'ebci higher',sum(x['ebci']>R['ebci'] for x in g))
