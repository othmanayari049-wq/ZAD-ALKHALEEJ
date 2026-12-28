from core import *
import tune
from sourced import CS
from concurrent.futures import ProcessPoolExecutor
g=groups()
key=lambda x:set((i['item'],i['state']) for i in x)
end=1085
S=np.load(R+'m5_foods.npy');I=pd.read_csv(R+'m5_foods_ids.csv');I['row']=range(len(I))
J=I[S[:,365:end].mean(1)>=2].copy();J=J[[lz(S[r,309:end])<=14 for r in J.row]]
G=[dict(item=it,state=st,X=S[x.sort_values('store_id').row].astype(float)) for (it,st),x in J.groupby(['item_id','state_id']) if len(x)==dict(CA=4,TX=3,WI=3)[st]]
G=g+[x for x in G if (x['item'],x['state']) not in key(g)]
import json
from sourced import boot2
import firms as fm
def evaluate(G,cost,kap,k,a,r,closed=False):
 b=Bench('test',G=G)
 ids=set(pd.read_csv(W+'/data/disruptions_named.csv').query('open_at_end==0').apply(lambda x:x.port_id+x.start,axis=1))
 q=np.array([not closed or b.E[i]['id']+b.E[i]['start'] in ids for i in b.meta.e])
 it=[G[i]['item'] for i in b.meta.g[q]];co=[b.E[i]['id'][:3] for i in b.meta.e[q]]
 for e in 'NLC':
  x,y=[100*summ(b.run(e,mode=2,B=k,a=a,r=r,share=j,kap=kap),cost)['cost'][q] for j in (0,1)]
  I=pd.factorize(np.array(it))[0];C1=pd.factorize(np.array(co))[0]
  S=np.zeros((I.max()+1,C1.max()+1,2));np.add.at(S,(I,C1),np.c_[x,y])
  rng=np.random.default_rng(5);u,v=S.shape[:2]
  A=rng.multinomial(u,np.ones(u)/u,10000);B=rng.multinomial(v,np.ones(v)/v,10000)
  X,Y=np.einsum('bi,ijm,bj->bm',A,S,B,optimize=True).T
  result.append([len(G),closed,kap,k,a,r,e,len(x),x.mean(),y.mean(),100*(1-y.mean()/x.mean()),*np.percentile(100*(1-Y/X),[2.5,97.5])])
  print(result[-1],flush=True)
def customs():
 M=fm.load();P=list(fm.NAME);orig=fm.usual;rat=fm.ratio;out=[]
 def strict(X):
  reg,u=orig(X)
  for t in range(12,X.shape[1]):reg[:,t]&=(X[:,t-12:t]>0).sum(1)>=10
  return reg,u
 def full(X,u,t,win):
  y=rat(X,u,t,win);y[~np.isfinite(X[:,t:t+win]).all(1)]=np.nan;return y
 for i in range(3):
  if i==1:fm.usual=strict
  if i==2:fm.ratio=full
  E,N,_=fm.study(M,P);E=E.dropna(subset=['months']);out.append([len(E),E.f.nunique(),int((E.others>=.8).sum()),*fm.boot(E.others>=.8,E.p)])
 fm.usual=orig;fm.ratio=rat
 print(out,flush=True);json.dump(out,open(W+'/out/revision_customs.json','w'))
if __name__=='__main__':
 result=[];customs()
 for cap,c,k,a in [(1.5,COST,4,2),(1.2,CS,4,1.5),(1.18,CS,4,1.5)]:
  if '--retune' in sys.argv:
   t=Bench('tune',G=G);k=min(tune.KS,key=lambda j:tune.expcost(t,c,B=j,kap=cap))
   a,r=min(tune.AR,key=lambda v:tune.expcost(t,c,B=k,kap=cap,a=v[0],r=v[1],share=1))
  else:r=1
  evaluate(G,c,cap,k,a,r)
 evaluate(g,COST,1.5,3.5,1.5,1,True)
 evaluate(g,CS,1.18,3.5,1.5,1)
 pd.DataFrame(result,columns='groups closed_only capacity k a r scenario runs alone sharing saving lower upper'.split()).to_csv(W+'/out/revision.csv',index=False)
