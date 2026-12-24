"""B0: order-up-to rule with emergency trigger. Uses only current observations; executed by the same State engine."""
from common import *
import itertools
SMALL=1e-7
def act(S,d,th,ph,useX,tau):
    t=S.t;orders={};booked={(i,k):S.stock(i,k)+sum(p['q'] for p in S.pending if (p['i'],p['k'])==(i,k)) for i,k in d.it}
    slots={i:sum(booked[i,k]/num(d.p[k],'slot') for k in d.ks) for i in d.f};cash={i:S.budget(i)-S.cash[i] for i in d.f};active=set(S.active)
    def buy(i,s,k,q):
        _,price,lead=S.quotes[s,k]
        if t+lead>H:return 0.
        fee=num(d.suppliers[s],'activation') if s!='R' and (i,s) not in active else 0.
        q=min(q,S.limits[i,s,k],num(d.it[i,k],'storage_capacity_native')-booked[i,k],(d.wh[i]-slots[i])*num(d.p[k],'slot'),(cash[i]-fee)/price)-SMALL
        if q<=1:return 0.
        orders[i,s,k]=orders.get((i,s,k),0)+q;booked[i,k]+=q;slots[i]+=q/num(d.p[k],'slot');cash[i]-=fee+price*q
        if s!='R':active.add((i,s))
        return q
    for i,k in d.it:   # emergency first: protects near-term service
        D=sum(S.ds[i,k]);lead=S.quotes['E',k][2]
        near=S.stock(i,k)+sum(p['q'] for p in S.pending if (p['i'],p['k'])==(i,k) and p['due']<=t+lead and p['due']>t)
        want=min(lead+ph,H-t)*D-near
        if ph>0 and want>0:buy(i,'E',k,want)
    for i,k in d.it:
        D=sum(S.ds[i,k]);goal=min(th*D,(H-t)*D+tau*num(d.it[i,k],'terminal_stock_target_native'))
        gap=goal-booked[i,k]
        if gap>0:gap-=buy(i,'R',k,gap)
        if gap>1 and useX:buy(i,'X',k,gap)
    return dict(orders=orders,transfers={})
def go(a):
    path,prm=a;d=Data(ROOT/'data/g1');P=Planner(d);S=State(d,path['meta'].get('overrides'))
    for row in path['days']:S.observe(row);S.execute(act(S,d,*prm),P)
    r=report(S);return dict(id=path['meta']['id'],family=path['meta']['family'],decomp=decomp(d,S),**{k:r[k] for k in('cost','cash','mean_daily_ebci','normalized_shortage_pct','worst_daily_ebci','firm_cost')})
if __name__=='__main__':
    d=Data(ROOT/'data/g1');pl=d.paths('planning');w=[p['meta']['probability'] for p in pl]
    grid=list(itertools.product([6,8,10,12,14,18],[0,1,2,3,4],[0,1],[0,1]))
    with ProcessPoolExecutor(2) as e:
        res=list(e.map(go,[(p,g) for g in grid for p in pl],chunksize=24));n=len(pl)
        tab=[dict(theta=g[0],phi=g[1],alt=g[2],tau=g[3],cost=sum(a*r['cost'] for a,r in zip(w,res[j*n:(j+1)*n])),ebci=sum(a*r['mean_daily_ebci'] for a,r in zip(w,res[j*n:(j+1)*n]))) for j,g in enumerate(grid)]
        best=min(range(len(grid)),key=lambda j:tab[j]['cost']);print('selected',tab[best]);print(*sorted(tab,key=lambda r:r['cost'])[:5],sep='\n')
        out=dict(selected=tab[best],grid=tab)
        out['original']=list(e.map(go,[(p,grid[best]) for p in ev.load()],chunksize=10));out['confirm']=list(e.map(go,[(p,grid[best]) for p in sample(1000,20261224,'C')],chunksize=10))
    (HERE/'rule.json').write_text(json.dumps(out));print({s:sum(r['cost'] for r in out[s])/len(out[s]) for s in('original','confirm')},{s:sum(r['mean_daily_ebci'] for r in out[s])/len(out[s]) for s in('original','confirm')})
