import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from concurrent.futures import ProcessPoolExecutor
import json
sys.path.insert(0,H)
import importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,H+'/'+n+'.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def ten(minmean=2,maxzero=14):
    S=np.load(R+'m5_foods.npy');I=pd.read_csv(R+'m5_foods_ids.csv');g=[]
    for it,x in I.groupby('item_id'):
        X=S[x.sort_values('store_id').index]
        if (X[:,365:].mean(1)>=minmean).all() and all(lz(r[309:])<=maxzero for r in X):g.append(dict(item=it,state='ALL',X=X.astype(float)))
    return g
def pairs():return [dict(g,X=g['X'][:2]) for g in groups()]
def dept():
    S=np.load(R+'m5_foods.npy');I=pd.read_csv(R+'m5_foods_ids.csv');g=[]
    for (d,st),x in I.groupby(['dept_id','state_id']):g.append(dict(item=d,state=st,X=np.stack([S[y.index].sum(0) for _,y in x.groupby('store_id')]).astype(float)))
    return g
SET=[('Base case',{},{},None)]
SET+=[(f'Lead time {L} days',dict(L=L),{},None) for L in(3,14,28)]
SET+=[(f'Supplier limit {k}',dict(kap=k),{},None) for k in(1.15,1.25,2.)]
SET+=[(f'Lost-sale cost {v}',{},dict(b=v),None) for v in(.25,1.,2.)]
SET+=[(f'Holding cost {int(100*v)}% a year',{},dict(h=v/365),None) for v in(.15,.6,2.)]
SET+=[(f'Transfer cost {v}',{},dict(tau=v),None) for v in(.02,.1,.2)]
SET+=[(f'Transfer time {v} days',dict(Lt=v),{},None) for v in(2,3)]
SET+=[('Groups of two',{},{},pairs),('All ten stores',{},{},ten),('No sales gap over 3 days',{},{},lambda:groups(2,3)),('At least 5 units a day',{},{},lambda:groups(5,14)),('Looser filter: 1 unit, 28-day gaps',{},{},lambda:groups(1,28)),('Whole product departments',{},{},dept),('Emergency supplier, premium 0.42',dict(em=1),{},None),('Emergency supplier, premium 0.20',dict(em=1),dict(e=.2),None),('Emergency supplier, premium 0.05',dict(em=1),dict(e=.05),None)]
def one(i):
    T=load('tune');M=load('test_main');nm,sim,c,G=SET[i];cost={**COST,**c};G=G() if G else groups();L=sim.get('L',7);q={k:v for k,v in sim.items() if k!='L'};q['L']=L
    bt=Bench('tune',L=L,G=G);b=Bench('test',L=L,G=G)
    if q.get('em'):          # trigger of the emergency order tuned first, at the base safety stock
        tr=min((0.,.5,1.,2.,3.,4.,6.,8.,10.),key=lambda x:T.expcost(bt,cost,B=3.5,ph=x-2,**q));q['ph']=tr-2
    t=T.tune(bt,cost,joint=False,**q);o=dict(name=nm,groups=len(G),k=t['k'],ar=t['ar1'],ar0=t['ar0'],trigger=(q['ph']+2 if q.get('em') else None),env={})
    for e in 'NLC':
        run=lambda **k:summ(b.run(e,mode=2,**{**q,**k}),cost)
        p,ps,x,y=run(B=0.),run(B=0.,share=1,a=t['ar0'][0],r=t['ar0'][1]),run(B=t['k']),run(B=t['k'],share=1,a=t['ar1'][0],r=t['ar1'][1])
        d=100*np.c_[x['cost']-p['cost'],ps['cost']-p['cost'],y['cost']-x['cost'],y['lost']-x['lost']];m,lo,hi,_=M.boot(b,d,B=4000)
        o['env'][e]=dict(plan=100*p['cost'].mean(),buffer=100*x['cost'].mean(),share=100*y['cost'].mean(),lost0=100*x['lost'].mean(),lost1=100*y['lost'].mean(),stock=x['stock'].mean(),emerg=100*x['em'].mean(),order=[m[0],lo[0],hi[0]],s0=[m[1],lo[1],hi[1]],s1=[m[2],lo[2],hi[2]],dlost=[m[3],lo[3],hi[3]],rel=100*d[:,2].mean()/(100*x['cost'].mean()))
    return json.loads(json.dumps(o,default=float))
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:I=[i for i in range(len(SET)) if len(sys.argv)<2 or sys.argv[1] in SET[i][0]];res=list(ex.map(one,I))
    old=json.load(open(W+'/out/sens.json')) if len(sys.argv)>1 else [];nw={r['name'] for r in res};json.dump([r for r in old if r['name'] not in nw and r['name']!='Emergency supplier']+res,open(W+'/out/sens.json','w'),indent=1)
    for r in res:print(r['name'].ljust(28),r['groups'],'k',r['k'],r['ar'],r['trigger'],' | '.join('%s base %.2f share %+.2f [%+.2f,%+.2f] %.0f%%, at k0 %+.2f'%(e,v['buffer'],*v['s1'],v['rel'],v['s0'][0]) for e,v in r['env'].items()))
