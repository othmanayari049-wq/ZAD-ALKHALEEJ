"""Real competing food importers (Argentina, customs records). Rules fixed in PROTOCOL.md, addendum A.
Input raw/co/arca/food_YYYYMM.parquet (chapters 02-22 of the public monthly files; see src/get_firms.py)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,glob,json
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=W+'/raw/co/arca/'
NAME={'0203.29.00':'Frozen pork','0302.14.00':'Fresh salmon','0701.90.00':'Potatoes','0803.10.00':'Plantains','0803.90.00':'Bananas','0804.30.00':'Pineapples','0804.40.00':'Avocados','0807.20.00':'Papayas','0810.50.00':'Kiwifruit','0901.11.10':'Green coffee','0901.21.00':'Roasted coffee','0910.11.00':'Ginger','1604.14.10':'Tuna, whole or pieces','1604.20.10':'Tuna, other preparations','1803.10.00':'Cocoa paste','1804.00.00':'Cocoa butter','1805.00.00':'Cocoa powder','1905.32.00':'Wafers','2005.80.00':'Sweet corn','2008.91.00':'Palm hearts','2106.10.00':'Protein concentrates'}
def load(measure='value'):
    d=pd.concat([pd.read_parquet(f,columns=['periodo','ncm','importador','valor_item_usd','unidad_nombre','cantidad']) for f in sorted(glob.glob(D+'food_*.parquet'))]);d['periodo']=d.periodo.astype(int);d=d[d.periodo>=201810]
    d['p']=d.ncm.str[:10];d['f']=d.importador.str.upper().str.replace(r'[^A-Z0-9 ]','',regex=True).str.replace(r'\s+',' ',regex=True).str.strip()
    d['x']=d.valor_item_usd if measure=='value' else np.where(d.unidad_nombre=='TONELADA',d.cantidad*1000,np.where(d.unidad_nombre=='KILOGRAMO',d.cantidad,0))
    d=d[d.x>0];cal=[int(m) for m in pd.period_range('2018-10','2026-08',freq='M').strftime('%Y%m')];have=set(d.periodo)
    m=d.groupby(['p','f','periodo']).x.sum().unstack().reindex(columns=cal).fillna(0.);m.loc[:,[c for c in cal if c not in have]]=np.nan
    return m
def usual(X):
    """regular flag and usual monthly receipts from the 12 calendar months before t (missing months skipped; needs 10 active, or all but two of those recorded)"""
    F,T=X.shape;reg=np.zeros((F,T),bool);u=np.full((F,T),np.nan)
    for t in range(12,T):
        w=X[:,t-12:t];n=np.isfinite(w).sum(1);a=np.nansum(w>0,1);u[:,t]=np.nansum(w,1)/n;reg[:,t]=a>=n-2
    return reg,u
def ratio(X,u,t,win):
    w=X[:,t:t+win];n=np.isfinite(w).sum(1)
    with np.errstate(all='ignore'):return np.where(n>0,np.nansum(w,1)/(n*u),np.nan)
def study(M,prods,thr=.5,win=2,rec=.75,maxrec=12,minfirm=3,last=202508):
    cal=list(M.columns);ev=[];norm=[];cens=0;fm=0
    for p in prods:
        if p not in M.index.get_level_values(0):continue
        X=M.loc[p].to_numpy();names=list(M.loc[p].index);reg,u=usual(X);F,T=X.shape;lim=cal.index(last)+1;busy=np.zeros(F,int)
        for t in range(12,lim):
            R=np.flatnonzero(reg[:,t])
            if len(R)<minfirm:continue
            for i in R:
                q=ratio(X[i:i+1],u[i:i+1,t],t,win)[0]
                if not np.isfinite(q) or t<busy[i]:continue
                fm+=1;o=R[R!=i];ro=ratio(X[o],u[o,t],t,win);uo=u[o,t];ok=np.isfinite(ro);tog=(ro[ok]*uo[ok]).sum()/uo[ok].sum()
                e=dict(p=p,f=names[i],t=cal[t],ti=t,own=q,n=len(R),others=tog,any=float((ro[ok]>=.8).any()),each=float((ro[ok]>=.8).mean()),need=(1-q)*u[i,t]/uo[ok].sum(),share=u[i,t]/u[R,t].sum(),usual=u[i,t],best=float(np.nanmax(ro)))
                if q<thr:
                    z=None
                    for s in range(t+1,min(t+maxrec,T-win)+1):
                        r=ratio(X[i:i+1],u[i:i+1,t],s,win)[0]
                        if np.isfinite(r) and r>=rec:z=s;break
                    e['months']=None if z is None else z-t;busy[i]=T if z is None else z;ev.append(e)
                    if z is None:cens+=1
                else:norm.append(e)
    return pd.DataFrame(ev),pd.DataFrame(norm),fm
def boot(x,g,B=10000,seed=3,f=np.mean):
    x=np.asarray(x,float);c=pd.factorize(g)[0];n=c.max()+1;I=[np.flatnonzero(c==k) for k in range(n)];r=np.random.default_rng(seed)
    s=np.array([x[i].sum() for i in I]);k=np.array([len(i) for i in I]);w=np.stack([np.bincount(r.integers(n,size=n),minlength=n) for _ in range(B)])
    return [float(x.mean()),*map(float,np.percentile((w@s)/(w@k),[2.5,97.5]))]
def out(M,prods,main=True,**k):
    E,N,fm=study(M,prods,**k);A=E;E=E[E.months.notna()] if main else E
    r=dict(products=int(E.p.nunique()),firms=int(E.f.nunique()),pairs=int(E.groupby(['p','f']).ngroups),events=len(E),all_events=len(A),firm_months=int(fm),per_year=12*len(E)/fm,months=float(E.months.median()),
      others_med=float(E.others.median()),others80=boot(E.others>=.8,E.p),others80_norm=boot(N.others>=.8,N.p),others100=boot(E.others>=1,E.p),any80=boot(E['any'],E.p),any80_norm=boot(N['any'],N.p),each80=boot(E.each,E.p),each80_norm=boot(N.each,N.p),othersmed_norm=float(N.others.median()),
      need_med=float(E.need.median()),need20=boot(E.need<=.2,E.p),need50=boot(E.need<=.5,E.p),share_med=float(E.share.median()),n_med=float(E.n.median()),own_med=float(E.own.median()))
    return r,E,N
if __name__=='__main__':
    M=load();P=list(NAME);R={}
    R['main'],E,N=out(M,P);E.drop(columns='f').to_csv(W+'/out/firm_events.csv',index=False);N[['p','t','others','any','each','own']].to_csv(W+'/out/firm_normal.csv.gz',index=False);E.to_pickle(W+'/raw/co/events.pkl')
    R['by_product']={p:dict(name=NAME[p],events=int((E.p==p).sum()),others80=float((E[E.p==p].others>=.8).mean()),others=float(E[E.p==p].others.median()),normal=float(N[N.p==p].others.median()),usd=float(np.nansum(M.loc[p].to_numpy())/1e6)) for p in P if (E.p==p).any()}
    ed=[p for p in M.index.get_level_values(0).unique() if p[:2] in('02','03','04','07','08','09','10','11','15','16','17','18','19','20','21','22')]
    R['below 25%']=out(M,P,thr=.25)[0];R['three-month window']=out(M,P,win=3)[0];R['all events']=out(M,P,main=False)[0];R['all edible codes']=out(M,ed)[0];K=load('kg');R['weight']=out(K,P)[0]
    R['usd_total']=float(sum(v['usd'] for v in R['by_product'].values()));json.dump(R,open(W+'/out/firms.json','w'),indent=1)
    for k,v in R.items():print(k,json.dumps(v)[:1500])
