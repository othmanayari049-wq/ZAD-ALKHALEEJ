from common import *
from rule import act
import numpy as np
d=Data(ROOT/'data/g1');R=json.loads((HERE/'rule.json').read_text())['selected'];prm=(R['theta'],R['phi'],R['alt'],R['tau']);P=Planner(d)
ref={i+'_'+k:num(it,'base_daily_demand') for (i,k),it in d.it.items()};acc={n:[] for n in('mpc_no','mpc_guarded','rule_no')};eb={n:[] for n in acc}
for p in ev.load():
    v=json.load(gzip.open(ROOT/f"g5/results/{p['meta']['id']}.json.gz",'rt'))['logs'];S=State(d,{})
    for row in p['days']:S.observe(row);S.execute(act(S,d,*prm),P)
    for n,log in(('mpc_no',v['no_share']),('mpc_guarded',v['guarded']),('rule_no',S.audit)):
        acc[n].append([np.mean([x['stock'][z]/ref[z] for z in ref]) for x in log]);eb[n].append([x['ebci'] for x in log])
json.dump({n:dict(cover=np.mean(acc[n],0).tolist(),ebci=np.mean(eb[n],0).tolist()) for n in acc},open(HERE/'cover.json','w'))
print({n:np.round(np.mean(acc[n],0)[[0,4,9,14,19,24,29]],2) for n in acc})
