"""Addendum B and C: supply recorded at real competing firms (environment R), and cost and supply values from public sources."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
import json,calendar
from concurrent.futures import ProcessPoolExecutor
from sens import load
import firms as FM
SRC=dict(b=159.235442/(896.973194-159.235442),kap=round(100/83.04,2),h=(.0653+12*19.37/((169334+796922)/(105694+629379)*1000)),tau=round((2*100*2.336/20+2*8.75)/1315,2))
CS={**COST,'b':SRC['b'],'h':SRC['h']/365,'tau':SRC['tau']}
Z=json.load(open(W+'/out/frozen.json'))
def paths():
    """for each main-set event: daily supply limits (x usual) of the hit firm and of the other regular importers, largest first; -1 = usual limit"""
    M=FM.load();cal=list(M.columns);E=pd.read_pickle(W+'/raw/co/events.pkl').reset_index(drop=True);A,_,_=FM.study(M,list(FM.NAME));o=[]
    dm=[calendar.monthrange(c//100,c%100)[1] for c in cal]
    for e in E.itertuples():
        X=M.loc[e.p].to_numpy();nm=list(M.loc[e.p].index);reg,u=FM.usual(X);t=e.ti;i=nm.index(e.f);R=[j for j in np.flatnonzero(reg[:,t]) if j!=i];R.sort(key=lambda j:-u[j,t]);P=[]
        for j in [i]+R[:9]:
            c=np.full(12,-1.)
            for a in A[(A.p==e.p)&(A.f==nm[j])].itertuples():
                end=a.ti+(12 if np.isnan(a.months) else int(a.months))
                for s in range(max(t,a.ti),min(t+12,end)):
                    x=X[j,s] if s<X.shape[1] else np.nan
                    if not np.isfinite(x):x=X[j,s-1] if np.isfinite(X[j,s-1]) else a.own*a.usual
                    c[s-t]=x/a.usual
            P.append(np.concatenate([np.full(dm[min(t+m,len(cal)-1)],c[m]) for m in range(12)]))
        o.append(dict(p=e.p,n=len(P),cap=P,others=e.others))
    return o
def rrun(args):
    gi,cost,kap,pol=args;g=GR[gi];EV=PATHS;rng=np.random.default_rng(9000+gi);X=g['X'];n=len(X);F,A,Zz,V=forecast(X,7);T=WARM+HZN;D=[[] for _ in range(6)];pr=[]
    for e in EV:
        if e['n']<n:continue
        t0=int(rng.integers(1250,1571));u=int(rng.integers(0,91));q=rng.permutation(n);sl=slice(t0-WARM,t0+HZN);c=np.full((n,T),-1.)
        for r in range(n):
            y=e['cap'][r][:HZN-u];c[q[r],WARM+u:WARM+u+len(y)]=np.where(y<0,-1,np.minimum(y,kap))
        for L,x in zip(D,(X,F,V,A,Zz)):L.append(x[:,sl].ravel())
        D[5].append(c.ravel());pr.append(e['p'])
    K=len(pr);D=[np.ascontiguousarray(np.concatenate(x)) for x in D];off=(np.arange(K)*n*T).astype(np.int32);ns=np.full(K,n,np.int32);out={}
    for nm,k in pol.items():
        pp={**BASE,'kap':kap,'mode':2,**k};p=P(n=0,T=T,warm=WARM,**{x:pp[x] for x in BASE});o=np.zeros((K,10,8));lib.many(K,C.byref(p),off,ns,*D,o);s=summ(o,cost);out[nm]=np.c_[s['cost'],s['lost'],s['stock'],s['moved']]
    return g['item'],pr,out
def boot2(it,pr,x,B=10000,seed=5):
    a=pd.factorize(np.array(it))[0];c=pd.factorize(np.array(pr))[0];x=np.atleast_2d(x.T).T;S=np.zeros((a.max()+1,c.max()+1,x.shape[1]));N=np.zeros(S.shape[:2]);np.add.at(S,(a,c),x);np.add.at(N,(a,c),1);g=np.random.default_rng(seed);R=np.empty((B,x.shape[1]))
    for q in range(B):
        w=np.bincount(g.integers(S.shape[0],size=S.shape[0]),minlength=S.shape[0]);v=np.bincount(g.integers(S.shape[1],size=S.shape[1]),minlength=S.shape[1]);R[q]=np.einsum('i,c,icm->m',w,v,S)/(w@N@v)
    return x.mean(0),*np.percentile(R,[2.5,97.5],axis=0)
def pack(b,a,boot):
    d=100*(b-a);m,lo,hi=boot(d[:,:2])[:3];return dict(base=100*a[:,0].mean(),share=100*b[:,0].mean(),lost0=100*a[:,1].mean(),lost1=100*b[:,1].mean(),stock0=a[:,2].mean(),stock1=b[:,2].mean(),moved=100*b[:,3].mean(),d=[m[0],lo[0],hi[0]],dl=[m[1],lo[1],hi[1]],rel=100*d[:,0].mean()/(100*a[:,0].mean()),better=float((d[:,0]<-1e-9).mean()))
def case(nm,cost,kap,k,ar):
    pol=dict(own=dict(B=k),shr=dict(B=k,share=1,a=ar[0],r=ar[1]));T=load('test_main');b=Bench('test');o=dict(k=k,ar=list(ar),env={})
    for e in 'NLC':
        r={}
        for x,q in pol.items():s=summ(b.run(e,mode=2,kap=kap,**q),cost);r[x]=np.c_[s['cost'],s['lost'],s['stock'],s['moved']]
        o['env'][e]=pack(r['shr'],r['own'],lambda d:T.boot(b,d))
    with ProcessPoolExecutor(2) as ex:Q=list(ex.map(rrun,[(g,cost,kap,pol) for g in range(len(GR))]))
    it=[q[0] for q in Q for _ in q[1]];pr=[x for q in Q for x in q[1]];r={x:np.concatenate([q[2][x] for q in Q]) for x in pol};o['env']['R']=pack(r['shr'],r['own'],lambda d:boot2(it,pr,d));o['runsR']=len(pr)
    print(nm,'k',k,'ar',ar);[print('  ',e,'%.2f -> %.2f (%.0f%%) %+.2f [%+.2f,%+.2f] lost %.2f -> %.2f stock %.1f better %.2f'%(v['base'],v['share'],v['rel'],*v['d'],v['lost0'],v['lost1'],v['stock0'],v['better'])) for e,v in o['env'].items()];sys.stdout.flush();return o
PATHS=GR=None
if __name__=='__main__':
    PATHS=paths();GR=groups();json.dump(dict(events=len(PATHS),with4=sum(e['n']>=4 for e in PATHS),partner_cut=float(np.mean([any((c>=0).any() for c in e['cap'][1:4]) for e in PATHS]))),open(W+'/out/paths_info.json','w'))
    print(SRC);T=load('tune');bt=Bench('tune');out=dict(values=SRC);out['base']=case('base values',COST,1.5,Z['k'],Z['ar1'])
    t=T.tune(bt,CS,joint=False,kap=SRC['kap']);print('tuned',t['k'],t['ar1'],t['ar0']);out['sourced']=case('sourced values',CS,SRC['kap'],t['k'],t['ar1'])
    # safety stock that gives 27 days of cover without disruption
    b=Bench('test');lo,hi=0.,40.
    for _ in range(18):
        m=(lo+hi)/2;s=summ(b.run('N',mode=2,kap=SRC['kap'],B=m),CS)['stock'].mean();lo,hi=(m,hi) if s<27 else (lo,m)
    k27=round((lo+hi)/2,2);g={x:T.expcost(bt,CS,B=k27,share=1,a=x[0],r=x[1],kap=SRC['kap']) for x in T.AR};out['stock27']=case('27 days of stock',CS,SRC['kap'],k27,min(g,key=g.get))
    json.dump(json.loads(json.dumps(out,default=float)),open(W+'/out/sourced.json','w'),indent=1)
