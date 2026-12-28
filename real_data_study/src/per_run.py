"""Save the outcome of every test run, so that the main table can be recomputed without the raw data."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from test_main import POL
b=Bench('test');m=b.meta;R=[]
for e in 'NLC':
    for nm in('plan','plan+share','buffer','buffer+share','joint'):
        s=summ(b.run(e,mode=2,**POL[nm]));R.append(pd.DataFrame(dict(environment=e,policy=nm,group=m.g,item=[b.G[g]['item'] for g in m.g],state=[b.G[g]['state'] for g in m.g],disruption=[b.E[i]['id']+'@'+b.E[i]['start'] for i in m.e],country=[b.E[i]['id'][:3] for i in m.e],cost=100*s['cost'],lost=100*s['lost'],stock_days=s['stock'],moved=100*s['moved'])))
pd.concat(R).to_csv(W+'/out/per_run.csv.gz',index=False,float_format='%.10g',compression=dict(method='gzip',mtime=0))
