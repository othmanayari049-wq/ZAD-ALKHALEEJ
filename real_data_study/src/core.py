"""Data preparation and simulation wrappers. Units: product units. Money: multiples of unit purchase cost."""
import numpy as np,pandas as pd,ctypes as C,os,sys
H=os.path.dirname(os.path.abspath(__file__));W=os.path.dirname(H);R=W+'/raw/'
class P(C.Structure):_fields_=[(k,C.c_int) for k in('n','T','warm','L','Lt','mode','share','em')]+[(k,C.c_double) for k in('B','kap','a','r','ph','ecap')]
lib=C.CDLL(H+'/sim.so');dp=np.ctypeslib.ndpointer(np.float64,flags='C');ip=np.ctypeslib.ndpointer(np.int32,flags='C')
lib.many.argtypes=[C.c_int,C.POINTER(P),ip,ip,dp,dp,dp,dp,dp,dp,dp];lib.many.restype=None
lib.sim.argtypes=[C.POINTER(P),dp,dp,dp,dp,dp,dp,dp,dp];lib.sim.restype=None
COST=dict(h=.30/365,b=.5,tau=.05,e=.42)           # holding per unit-day, lost sale, transfer, emergency premium
BASE=dict(L=7,Lt=1,kap=1.5,mode=0,share=0,em=0,B=0.,a=1.,r=2.,ph=2.,ecap=.5)
WARM,HZN=100,365
def lz(x):
    b=m=0
    for v in x:
        b=b+1 if v==0 else 0;m=max(m,b)
    return m
def groups(minmean=2,maxzero=14):
    S=np.load(R+'m5_foods.npy');I=pd.read_csv(R+'m5_foods_ids.csv');I['row']=range(len(I))
    J=I[S[:,365:].mean(1)>=minmean].copy();J=J[[lz(S[r,309:])<=maxzero for r in J.row]]
    g=[]
    for (it,st),x in J.groupby(['item_id','state_id']):
        if len(x)==dict(CA=4,TX=3,WI=3)[st]:g.append(dict(item=it,state=st,X=S[x.sort_values('store_id').row].astype(float)))
    return g
def forecast(X,L):
    """Same-weekday average of the last 8 weeks. F: demand over days t+1..t+L (an order placed at the end of day t arrives at the start of day t+L; the next one a day later). A: mean of last 56 days. G: sd of F's errors over the last 26 weeks."""
    n,T=X.shape;cs=np.concatenate([np.zeros((n,1)),X.cumsum(1)],1)
    A=np.full((n,T),np.nan);A[:,55:]=(cs[:,56:]-cs[:,:-56])/56
    dw=np.full((n,T),np.nan)                      # average of X at t,t-7,...,t-49
    s=sum(np.pad(X,((0,0),(7*k,0)))[:,:T] for k in range(8))/8;dw[:,49:]=s[:,49:]
    F=np.full((n,T),0.)
    for k in range(1,L+1):                        # day t+k uses weekday average ending at t+k-7*ceil(k/7)
        b=7*int(np.ceil(k/7))-k;y=np.full((n,T),np.nan);y[:,b:]=dw[:,:T-b] if b else dw;F=F+y
    act=np.full((n,T),np.nan);act[:,:T-L]=cs[:,L+1:]-cs[:,1:T-L+1]
    E=act-F;G=np.full((n,T),np.nan)
    ok=pd.DataFrame(E.T).shift(L).rolling(182,min_periods=90).std().to_numpy().T;G[:]=ok
    return F,A,G,np.nan_to_num(dw)
def disruptions():
    """78 real disruptions with their weekly supply paths; the split is the one fixed in the companion study."""
    p=[l.strip().split(',') for l in open(W+'/data/episodes_ports_clean.csv')]
    p={(a[0],int(a[1])):np.array([float(v) for v in a[4].split()])/100 for a in p}
    d=pd.read_csv(W+'/data/disruptions_named.csv');o=[]
    for r in d.itertuples():
        w=(pd.Timestamp(r.start)-pd.Timestamp('2019-01-01')).days//7;o.append(dict(id=r.port_id,start=r.start,sample=r.sample,path=p[r.port_id,w],weeks=r.weeks))
    return o
class Bench:
    """Fixed set of runs: one per (group, disruption) and environment N (none), L (one firm), C (all firms)."""
    def __init__(s,split,L=7,G=None,seed=None,reps=1):
        G=G or groups();s.G=G;lo,hi,nm=(400,720,'training') if split=='tune' else (1250,1570,'test');E=[e for e in disruptions() if e['sample']==nm];s.E=E
        rng=np.random.default_rng(seed if seed is not None else (11 if split=='tune' else 2027));T=WARM+HZN;s.T=T
        D,FF,AA,GG,VV,off,ns,meta=[],[],[],[],[],[],[],[];caps={'N':[],'L':[],'C':[]};o=0
        for gi,g in enumerate(G):
            F,A,Z,V=forecast(g['X'],L);n=len(F)
            for ei,e in enumerate(E):
              for _ in range(reps):
                t0=int(rng.integers(lo,hi+1));u=int(rng.integers(0,91));f=int(rng.integers(n));sl=slice(t0-WARM,t0+HZN)
                D.append(g['X'][:,sl].ravel());FF.append(F[:,sl].ravel());AA.append(A[:,sl].ravel());GG.append(Z[:,sl].ravel());VV.append(V[:,sl].ravel());off.append(o);ns.append(n);o+=n*T
                day=np.repeat(e['path'],7)[:HZN-u];c=np.full((n,T),-1.);caps['N'].append(c.ravel().copy());a=c.copy();a[f,WARM+u:WARM+u+len(day)]=day;caps['L'].append(a.ravel());a=c.copy();a[:,WARM+u:WARM+u+len(day)]=day;caps['C'].append(a.ravel())
                meta.append((gi,ei,f,t0,u,n))
        cat=lambda x:np.ascontiguousarray(np.concatenate(x));s.D,s.F,s.A,s.Z,s.V=map(cat,(D,FF,AA,GG,VV));s.cap={k:cat(v) for k,v in caps.items()};s.off=np.array(off,np.int32);s.ns=np.array(ns,np.int32);s.meta=pd.DataFrame(meta,columns=['g','e','f','t0','u','n'])
        assert np.isfinite(s.F).all() and np.isfinite(s.Z).all()
    def run(s,env,**k):
        q={**BASE,**k};p=P(n=0,T=s.T,warm=WARM,**{x:q[x] for x in BASE});o=np.zeros((len(s.off),10,8));lib.many(len(s.off),C.byref(p),s.off,s.ns,s.D,s.F,s.V,s.A,s.Z,s.cap[env],o);return o
def summ(o,cost=COST):
    """Per run: controllable cost, lost sales, mean cover, transferred share, coverable share of lost sales. All per unit of demand except cover."""
    d=o[...,0].sum(1);g=lambda k:o[...,k].sum(1)
    return dict(cost=(cost['h']*g(2)+cost['b']*g(1)+cost['tau']*g(4)+cost['e']*g(5))/d,lost=g(1)/d,stock=g(2)/d,moved=g(4)/d,em=g(5)/d,hold=cost['h']*g(2)/d)
