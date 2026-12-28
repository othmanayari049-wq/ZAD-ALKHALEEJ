"""Main result on 60 random test runs with the second simulator (plain Python), against the fast one."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from checks import slow
from test_main import POL
b=Bench('test');T=b.T;mx=0;S={}
for k in np.random.default_rng(99).choice(len(b.off),60,False):
    n,o=b.ns[k],b.off[k];cut=lambda x:x[o:o+n*T].reshape(n,T)
    for e in 'NLC':
        for nm in('plan','plan+share','buffer','buffer+share','joint'):
            w={**BASE,**POL[nm],'mode':2};a=slow(cut(b.D),cut(b.F),cut(b.A),cut(b.Z),cut(b.cap[e]),w,V=cut(b.V));f=b.run(e,**w)[k][:n] if False else FAST[e,nm][k][:n] if 'FAST' in globals() else None
            if f is None:
                FAST={(x,y):b.run(x,mode=2,**POL[y]) for x in 'NLC' for y in POL};f=FAST[e,nm][k][:n]
            mx=max(mx,np.abs(a[:,[0,1,3,4]]-f[:,[0,1,3,4]]).max(),np.abs(a[:,2]+a[:,3]*0-f[:,2]).max() if w['share']==0 else 0)
            S.setdefault((e,nm),[]).append(a[:,1].sum()/a[:,0].sum()-f[:,1].sum()/f[:,0].sum())
print('largest gap in units over 900 comparisons:',mx,'| largest gap in lost-sales share:',max(np.abs(v).max() for v in S.values()))
