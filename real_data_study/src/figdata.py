"""Numbers behind figures 7 to 12 and S1 to S3 that are not in the other result files."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
import json
from test_main import POL
import tune as T
O={};b=Bench('test');K=POL['buffer']['B'];SH=POL['buffer+share']
# firm level, one firm hit: change in cost at each premium
x,y=b.run('L',mode=2,B=K),b.run('L',mode=2,**SH);n=b.ns;msk=np.arange(10)[None]<n[:,None];hit=np.arange(10)[None]==b.meta.f.to_numpy()[:,None];oth=msk&~hit
firm=lambda o,pr:(COST['h']*o[...,2]+COST['b']*o[...,1]+COST['tau']*o[...,4]+pr*(o[...,4]-o[...,3]))/np.maximum(o[...,0],1e-9)
q=np.linspace(0,100,401);d=100*(firm(y,.05)-firm(x,.05));O['firm']=dict(q=q.tolist(),hit=np.percentile(d[hit],q).tolist(),partner=np.percentile(d[oth],q).tolist(),n_hit=int(hit.sum()),n_partner=int(oth.sum()))
pr=[0,.01,.02,.03,.04,.05,.075,.1,.15,.2,.25,.3,.35,.4,.45,.5];w=dict(pr=pr,hit=[],partner=[],hit_mean=[],partner_mean=[])
for p in pr:
    d=100*(firm(y,p)-firm(x,p));w['hit'].append(100*float((d[hit]>1e-6).mean()));w['partner'].append(100*float((d[oth]>1e-6).mean()));w['hit_mean'].append(float(d[hit].mean()));w['partner_mean'].append(float(d[oth].mean()))
O['premium']=w
# recorded disruptions: size of the cut, all 78
G=disruptions();cut=[np.maximum(1-e['path'],0) for e in G];S=np.linspace(0,1,101);O['cuts']=dict(S=S.tolist(),avg=[100*float(np.mean([c.mean()<=s+1e-9 for c in cut])) for s in S],worst=[100*float(np.mean([c.max()<=s+1e-9 for c in cut])) for s in S],units=[100*float(sum(np.minimum(c,s).sum() for c in cut)/sum(c.sum() for c in cut)) for s in S],n=len(G))
# tuning surface of the sharing rule (tuning data only)
bt=Bench('tune');A=[0,.5,1,1.5,2,3];Q=[0,1,2,3,5];O['tune']=dict(a=A,r=Q,cost=[[100*T.expcost(bt,B=K,share=1,a=a,r=r) for a in A] for r in Q],none=100*T.expcost(bt,B=K))
# variability of weekly volume, product by product
P=R+'SupplyGraph/Raw Dataset/Homogenoeus/Temporal Data/Weight/';o=pd.read_csv(P+'Sales Order .csv',index_col=0);z=(o==0).mean();keep=z[z<.35].index;cv=lambda x,k:(lambda y:float(y.std()/y.mean()))(np.asarray(x)[:len(x)//k*k].reshape(-1,k).sum(1))
X=np.concatenate([g['X'][:,365:] for g in b.G]);O['cv']={str(k):dict(orders=sorted(cv(o[c],k) for c in keep),stores=sorted(cv(v,k) for v in X)) for k in(1,7,14)}
json.dump(O,open(W+'/out/figdata.json','w'));print(O['tune'],O['firm']['n_hit'],O['firm']['n_partner'],len(X),[ (s,O['cuts']['avg'][i],O['cuts']['worst'][i],round(O['cuts']['units'][i],1)) for i,s in((15,.15),(25,.25),(50,.5),(75,.75),(100,1))]);print(w)
