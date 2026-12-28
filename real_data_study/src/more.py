import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json
from test_main import POL,boot
b=Bench('test');o={}
for e in 'NLC':
    for nm in('plan','buffer','buffer+share'):
        s=summ(b.run(e,mode=2,**POL[nm]))['lost'];q=np.sort(s)[::-1];o[f'tail|{e}|{nm}']=100*float(q[:len(q)//10].mean())
E=b.E;o['test_weeks']=[float(np.percentile([e['weeks'] for e in E],q)) for q in(25,50,75)];o['test_supply']=[float(np.mean([100*e['path'].mean() for e in E])),float(np.median([100*e['path'].mean() for e in E]))];o['countries']=len({e['id'][:3] for e in E})
g=b.G;o['groups']={s:sum(x['state']==s for x in g) for s in('CA','TX','WI')};o['items']=len({x['item'] for x in g});m=np.array([x['X'][:,365:].mean() for x in g]);o['mean_units']=[float(np.percentile(m,q)) for q in(0,25,50,75,100)]
# excluding events: Gulf ports 2026, Russia/Ukraine
s0,s1=summ(b.run('L',mode=2,**POL['buffer']))['cost'],summ(b.run('L',mode=2,**POL['buffer+share']))['cost'];cc=np.array([E[e]['id'][:3] for e in b.meta.e])
for nm,x in(('no_gulf',('QAT','ARE','SAU','KWT','BHR','IRQ','OMN','IRN')),('no_rusukr',('RUS','UKR'))):
    k=~np.isin(cc,x);o[nm]=dict(n=len(set(b.meta.e[k])),base=100*float(s0[k].mean()),share=100*float(s1[k].mean()))
n=b.ns
for z in(3,4):k=n==z;o[f'n{z}']=[100*float(s0[k].mean()),100*float(s1[k].mean())]
w=np.array([E[e]['weeks'] for e in b.meta.e])
for nm,k in(('short',w<=4),('mid',(w>4)&(w<=13)),('long',w>13)):o['dur_'+nm]=[int(len(set(b.meta.e[k]))),100*float(s0[k].mean()),100*float(s1[k].mean())]
d=pd.read_csv(W+'/data/disruptions_named.csv');p=pd.read_csv(W+'/data/ports_location.csv');nn=p.groupby(p.port_id.str[:3]).size();d['s']=pd.to_datetime(d.start);d['e']=d.s+pd.to_timedelta(7*d.weeks,'D');r=[]
for q in d.itertuples():
    k=nn[q.code]-1
    if k:r.append((q.code,d[(d.code==q.code)&(d.port_id!=q.port_id)&(d.s<q.e)&(d.e>q.s)].port_id.nunique()/k))
c=np.array([x[0] for x in r]);v=np.array([x[1] for x in r]);u=np.unique(c);rng=np.random.default_rng(1);bs=[]
for _ in range(10000):
    s=rng.choice(u,len(u));a=np.concatenate([v[c==x] for x in s]);bs.append(((a==0).mean(),a.mean()))
o['local']=dict(n=len(v),alone=int((v==0).sum()),share=float((v==0).mean()),ci=np.percentile([x[0] for x in bs],[2.5,97.5]).tolist(),mean_others=float(v.mean()),ci2=np.percentile([x[1] for x in bs],[2.5,97.5]).tolist(),half=float((v>=.5).mean()))
json.dump(o,open(W+'/out/more.json','w'),indent=1);print(json.dumps(o,indent=1))
