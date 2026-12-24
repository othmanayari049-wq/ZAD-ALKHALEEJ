from common import *
class HP(Planner):
    def __init__(s,d,look):super().__init__(d);s.look=look
    def solve(s,S,options=OPTIONS,look=14,reference=None):return super().solve(S,options,s.look,reference)
V=[('base',14,{}),('look7',7,{}),('look21',21,{}),('reserve_half',14,{'reserve':.5}),('reserve_double',14,{'reserve':2}),('penalty_half',14,{'pen':.5}),('penalty_double',14,{'pen':2}),('transfer_cost_double',14,{'tc':2})]
def go(a):
    (name,look,m),path=a;d=Data(ROOT/'data/g1')
    for it in d.it.values():
        it['donor_reserve_native']=num(it,'donor_reserve_native')*m.get('reserve',1);it['terminal_shortfall_penalty_qar_per_unit']=num(it,'terminal_shortfall_penalty_qar_per_unit')*m.get('pen',1)
    for p in d.p.values():p['shortage']=num(p,'shortage')*m.get('pen',1)
    P=HP(d,look)
    for r in P.right.values():r['transfer_cash_qar_per_unit']=num(r,'transfer_cash_qar_per_unit')*m.get('tc',1)
    o=dict(variant=name,id=path['meta']['id'],family=path['meta']['family'])
    for n,(opts,g) in ev.POLICIES.items():
        if n=='cooperative':continue
        _,_,r=run(d,P,path,opts,g);o[n]={k:r[k] for k in('cost','cash','mean_daily_ebci','normalized_shortage_pct','fallback')}
    return o
if __name__=='__main__':
    P=sample(120,20261226,'S')
    with ProcessPoolExecutor(2) as e:res=list(e.map(go,[(v,p) for v in V for p in P],chunksize=6))
    (HERE/'sens.json').write_text(json.dumps(res));print(len(res))
