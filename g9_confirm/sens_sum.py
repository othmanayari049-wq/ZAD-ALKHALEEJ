import json,numpy as np
from pathlib import Path
H=Path(__file__).parent;D=json.load(open(H/'sens.json'));out={};ids=np.random.default_rng(3).integers(0,120,(10000,120))
for v in dict.fromkeys(r['variant'] for r in D):
    R=[r for r in D if r['variant']==v];o={}
    for k in('cost','mean_daily_ebci','normalized_shortage_pct'):
        a=np.array([r['no_share'][k] for r in R]);b=np.array([r['guarded'][k] for r in R]);d=b-a;o[k]=[float(a.mean()),float(b.mean()),float(d.mean()),*[float(q) for q in np.quantile(d[ids].mean(1),[.025,.975])]]
    o['fallback']=sum(r['guarded']['fallback'] for r in R);out[v]=o;print(v,{k:np.round(x,2).tolist() if isinstance(x,list) else x for k,x in o.items()})
json.dump(out,open(H/'sens_summary.json','w'),indent=1)
