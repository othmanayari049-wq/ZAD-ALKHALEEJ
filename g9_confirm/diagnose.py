from common import *
from rule import act
import numpy as np
from collections import defaultdict
R=json.loads((HERE/'rule.json').read_text())['selected'];prm=(R['theta'],R['phi'],R['alt'],R['tau']);d=Data(ROOT/'data/g1')
paths={p['meta']['id']:p for p in ev.load()};acc=defaultdict(lambda:defaultdict(list))
pen={k:num(d.p[k],'shortage') for k in d.ks};slot={k:num(d.p[k],'slot') for k in d.ks}
def feed(name,p,log,r):
    fam=p['meta']['family'];g=[('all'),fam];sp=defaultdict(float);act_=set();stock10=0;o1=0
    for rec,row in zip(log,p['days']):
        _,q,_,_=d.obs(row)
        for kk,v in rec['orders'].items():
            i,s,k=kk.split('/');sp[s]+=v*q[s,k][1];sp['base']+=v*num(d.p[k],'baseCost')
            if rec['day']<=5:o1+=v/slot[k]
        if rec['day']==10:stock10=np.mean([rec['stock'][i+'_'+k]/num(d.it[i,k],'base_daily_demand') for i,k in d.it])
    sh=sum((r['demand'][i+'_'+k]-r['fulfilled'][i+'_'+k])*pen[k] for i,k in d.it) if 'demand' in r else None
    te=sum(max(0,num(it,'terminal_stock_target_native')-log[-1]['stock'][i+'_'+k])*num(it,'terminal_shortfall_penalty_qar_per_unit') for (i,k),it in d.it.items())
    hold=r['cost']-r['cash']-sh-te
    for x in g:
        for n,v in dict(R=sp['R'],X=sp['X'],E=sp['E'],premium=sp['R']+sp['X']+sp['E']-sp['base'],shortage=sh,terminal=te,holding=hold,cash=r['cash'],cost=r['cost'],cover10=stock10,early=o1).items():acc[name,x][n].append(v)
for sid,p in paths.items():
    v=json.load(gzip.open(ROOT/f'g5/results/{sid}.json.gz','rt'))
    for n in('no_share','guarded'):feed(n,p,v['logs'][n],v['summary']['policies'][n])
    P=Planner(d) if sid=='E001' else P;S=State(d,{})
    for row in p['days']:S.observe(row);S.execute(act(S,d,*prm),P)
    r=report(S);r['demand']={i+'_'+k:S.dem[i,k] for i,k in d.it};feed('rule',p,S.audit,r)
out={f'{a}|{b}':{k:float(np.mean(v)) for k,v in z.items()} for (a,b),z in acc.items()};(HERE/'diagnose.json').write_text(json.dumps(out,indent=1))
for f in ['all','normal','temporary','prolonged','demand_surge']:
    for n in('no_share','guarded','rule'):print(f,n,{k:round(v,1) for k,v in out[f'{n}|{f}'].items()})
