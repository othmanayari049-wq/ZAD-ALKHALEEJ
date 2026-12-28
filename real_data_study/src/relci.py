import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json
from test_main import POL
b=Bench('test');x,y=[100*summ(b.run('L',mode=2,**POL[k]))['cost'] for k in('buffer','buffer+share')]
it=pd.factorize(np.array([b.G[g]['item'] for g in b.meta.g]))[0];co=pd.factorize(np.array([b.E[e]['id'][:3] for e in b.meta.e]))[0];I,C=it.max()+1,co.max()+1;S=np.zeros((I,C,2));np.add.at(S,(it,co),np.c_[x,y]);g=np.random.default_rng(5);r=[]
for _ in range(10000):
    q=np.einsum('i,c,icm->m',np.bincount(g.integers(I,size=I),minlength=I),np.bincount(g.integers(C,size=C),minlength=C),S);r.append(100*(1-q[1]/q[0]))
json.dump(np.percentile(r,[2.5,97.5]).tolist(),open(W+'/out/relci.json','w'));print(np.percentile(r,[2.5,97.5]))
