import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
import itertools,json,hashlib
RATE,LOCAL=.039,.55
KS=[0,.5,1,1.5,2,2.5,3,3.5,4,5,6,8,10];AR=list(itertools.product([0,.5,1,1.5,2,3],[0,1,2,3,5]))
def weights(b,m=1.):
    n=b.ns;wl=np.minimum(RATE*n*LOCAL*m,.9);wc=np.minimum(RATE*(1-LOCAL)*m,1-wl);return dict(N=1-wl-wc,L=wl,C=wc)
def expcost(b,cost=COST,m=1.,envs='NLC',**k):
    w=weights(b,m);return float(sum(w[e]*summ(b.run(e,mode=2,**k),cost)['cost'] for e in envs).mean())
def tune(b,cost=COST,m=1.,ks=KS,ar=AR,joint=True,**k):
    c={x:expcost(b,cost,m,B=x,**k) for x in ks};ks_=min(c,key=c.get);o=dict(k=ks_,curve=c)
    for nm,B in(('ar0',0.),('ar1',ks_)):
        g={x:expcost(b,cost,m,B=B,share=1,a=x[0],r=x[1],**k) for x in ar};o[nm]=min(g,key=g.get)
    if joint:
        g={(x,)+y:expcost(b,cost,m,B=x,share=1,a=y[0],r=y[1],**k) for x in ks if abs(ks.index(x)-ks.index(ks_))<=5 for y in ar};o['joint']=min(g,key=g.get)
    return o
if __name__=='__main__':
    b=Bench('tune');o=tune(b);print(o)
    o['curve']={str(k):v for k,v in o['curve'].items()};o['protocol_sha256']=hashlib.sha256(open(W+'/PROTOCOL.md','rb').read()).hexdigest();o['code_sha256']={f:hashlib.sha256(open(H+'/'+f,'rb').read()).hexdigest() for f in('sim.c','core.py','tune.py')}
    json.dump(o,open(W+'/out/frozen.json','w'),indent=1)
