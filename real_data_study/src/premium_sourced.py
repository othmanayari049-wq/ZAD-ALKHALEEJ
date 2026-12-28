"""Who gains with the sourced cost and supply values? Same measure as the firm part of extra.py."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from sourced import CS,SRC
import json
S=json.load(open(W+'/out/sourced.json'))['sourced'];b=Bench('test');n=b.ns;hit=np.zeros((len(n),10),bool);hit[np.arange(len(n)),b.meta.f]=True;msk=np.arange(10)[None]<n[:,None];oth=msk&~hit
x=b.run('L',mode=2,kap=SRC['kap'],B=S['k']);y=b.run('L',mode=2,kap=SRC['kap'],B=S['k'],share=1,a=S['ar'][0],r=S['ar'][1])
def firm(o,pr):return (CS['h']*o[...,2]+CS['b']*o[...,1]+CS['tau']*o[...,4]+pr*(o[...,4]-o[...,3]))/np.maximum(o[...,0],1e-9)
R={}
for pr in(0,.02,.05,.1,.15,.2,.25):
    d=100*(firm(y,pr)-firm(x,pr));R[str(pr)]=dict(hit=float(d[hit].mean()),hit_worse=float((d[hit]>1e-6).mean()),oth=float(d[oth].mean()),oth_worse=float((d[oth]>1e-6).mean()));print(pr,R[str(pr)])
json.dump(R,open(W+'/out/premium_sourced.json','w'),indent=1)
