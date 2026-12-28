import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json,itertools
from test_main import boot,POL
import tune as T
Z=json.load(open(W+'/out/frozen.json'));K=Z['k'];a1,r1=Z['ar1'];SH=dict(share=1,a=a1,r=r1);O={}
bt=Bench('tune');b=Bench('test')
# 1. value of sharing against safety stock
c=[]
for k in [0,.25,.5,.75,1,1.5,2,2.5,3,3.5,4,5,6,8,10,14,20,30,45,60]:
    row=dict(k=k)
    for e in 'NLC':
        x,y=summ(b.run(e,mode=2,B=k)),summ(b.run(e,mode=2,B=k,**SH));m,lo,hi,_=boot(b,100*np.c_[x['cost'],y['cost'],y['cost']-x['cost']],B=2000)
        row[e]=dict(stock=float(x['stock'].mean()),stock_s=float(y['stock'].mean()),lost=100*float(x['lost'].mean()),lost_s=100*float(y['lost'].mean()),cost=[m[0],lo[0],hi[0]],cost_s=[m[1],lo[1],hi[1]],d=[m[2],lo[2],hi[2]])
    c.append(row)
O['curve']=c
# stock equivalent: safety stock without sharing that gives the lost sales of sharing at k*
tab=[(q['k'],q['N']['stock'],q['L']['stock'],q['L']['lost'],q['N']['cost'][0]) for q in c];y=summ(b.run('L',mode=2,B=K,**SH));goal=100*y['lost'].mean()
ks=np.array([q[0] for q in tab]);ls=np.array([q[3] for q in tab]);sn=np.array([q[1] for q in tab]);cn=np.array([q[4] for q in tab]);keq=float(np.interp(-goal,-ls,ks));O['equiv']=dict(goal_lost=goal,reached=bool(ls.min()<=goal),k=keq,stock_normal=float(np.interp(keq,ks,sn)),cost_normal=float(np.interp(keq,ks,cn)),stock_at_k=float(np.interp(K,ks,sn)),cost_at_k=float(np.interp(K,ks,cn)));print(O['equiv'])
# 2. fluid rule: weekly gap that partners' spare supply can fill, min(1-phi,(n-1)(kap-1)), against simulated sales recovered
F=[]
for kap in(1.,1.1,1.15,1.25,1.5,2.):
    x,y=b.run('L',mode=2,B=K,kap=kap),b.run('L',mode=2,B=K,kap=kap,**SH)
    for i,(g,e,f,t0,u,n) in enumerate(b.meta.itertuples(index=False)):
        p=np.repeat(b.E[e]['path'],7)[:HZN-u];mu=b.A[b.off[i]+f*b.T+WARM+u];gap=np.maximum(1-p,0)
        F.append((kap,n,gap.sum(),np.minimum(gap,(n-1)*(kap-1)).sum(),(x[i,:,1].sum()-y[i,:,1].sum())/mu,x[i,f,1]/mu,i,e))
F=pd.DataFrame(F,columns=['kap','n','gap','fluid','rec','lost','run','e']);F.to_csv(W+'/out/fluid.csv',index=False)
q=F.groupby('kap')[['gap','fluid','rec','lost']].mean();q['corr']=[g[['fluid','rec']].corr().iloc[0,1] for _,g in F.groupby('kap')];print(q);O['fluid']=q.reset_index().to_dict('records')
# 3. disruption frequency: re-tuned stock, expected cost of a year
fr=[]
for m in(0,1,2,5,10):
    t=T.tune(bt,m=m,joint=False,ar=[(a1,r1)]);g={x:T.expcost(bt,m=m,B=x,**SH) for x in T.KS};ks_=min(g,key=g.get);w=T.weights(b,m)
    x=sum(w[e]*summ(b.run(e,mode=2,B=t['k']))['cost'] for e in 'NLC');y=sum(w[e]*summ(b.run(e,mode=2,B=ks_,**SH))['cost'] for e in 'NLC');me,lo,hi,_=boot(b,100*np.c_[x,y,y-x],B=2000)
    sx=float(summ(b.run('N',mode=2,B=t['k']))['stock'].mean());sy=float(summ(b.run('N',mode=2,B=ks_,**SH))['stock'].mean())
    fr.append(dict(m=m,pL=float(w['L'].mean()),pC=float(w['C'].mean()),k0=t['k'],k1=ks_,stock0=sx,stock1=sy,cost0=me[0],cost1=me[1],d=[me[2],lo[2],hi[2]]));print(fr[-1])
O['freq']=fr
# 4. firm level, tuned safety stock. The receiver pays purchase cost + transfer cost + premium
def firm(o,pr):return (COST['h']*o[...,2]+COST['b']*o[...,1]+COST['tau']*o[...,4]+pr*(o[...,4]-o[...,3]))/np.maximum(o[...,0],1e-9)
fl={}
for e in 'NLC':
    x,y=b.run(e,mode=2,B=K),b.run(e,mode=2,B=K,**SH);n=b.ns;msk=np.arange(10)[None]<n[:,None];hit=np.arange(10)[None]==b.meta.f.to_numpy()[:,None]
    oth=msk&~hit
    for pr in(0,.02,.05,.1,.2,.3):
        d=100*(firm(y,pr)-firm(x,pr));r=dict(all_mean=d[msk].mean(),all_worse=(d[msk]>1e-6).mean(),any_worse=((d>1e-6)&msk).any(1).mean())
        if e=='L':r.update(hit_mean=d[hit].mean(),hit_worse=(d[hit]>1e-6).mean(),oth_mean=d[oth].mean(),oth_worse=(d[oth]>1e-6).mean(),oth_p95=np.percentile(d[oth],95))
        fl[f'{e}|{pr}']={k:float(v) for k,v in r.items()}
    if e=='L':
        A=firm(y,0)-firm(x,0);S=(y[...,3]-y[...,4])/np.maximum(y[...,0],1e-9);be=A[oth].sum()/S[oth].sum();fl['breakeven_premium']=float(be);dl=100*(y[...,1]-x[...,1])/np.maximum(x[...,0],1e-9);fl['partner_dlost']=float(dl[oth].mean());fl['hit_lost']=[float(100*(x[...,1]/np.maximum(x[...,0],1e-9))[hit].mean()),float(100*(y[...,1]/np.maximum(y[...,0],1e-9))[hit].mean())]
for k_,v in fl.items():print(k_,v)
O['firm']=fl
# 5. partners that hold back more, and partial schemes
O['reserve']=[dict(r=r,**{e:[100*float(summ(b.run(e,mode=2,B=K,share=1,a=a1,r=float(r)))['cost'].mean()),100*float(summ(b.run(e,mode=2,B=K,share=1,a=a1,r=float(r)))['lost'].mean())] for e in 'NLC'}) for r in(0,1,2,3,5,7,10,14)];print(*O['reserve'],sep='\n')
# 6. Hamad Port 2026
i=[j for j,e in enumerate(b.E) if e['id']=='QAT_2026'][0];q=(b.meta.e==i).to_numpy();O['hamad']={e:{nm:dict(cost=100*float(s['cost'][q].mean()),lost=100*float(s['lost'][q].mean())) for nm in('buffer','buffer+share') for s in [summ(b.run(e,mode=2,**POL[nm]))]} for e in 'LC'};O['hamad']['path']=b.E[i]['path'].tolist();print(O['hamad'])
json.dump(O,open(W+'/out/extra.json','w'),indent=1,default=float)
