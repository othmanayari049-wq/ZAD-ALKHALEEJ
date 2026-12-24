"""B0 ordering (parameters fixed) plus a threshold transfer rule."""
from common import *
import itertools
from rule import act
from controller import TOL
from development import compare
def transfers(S,d,P,a,b,orders):
    t=S.t;out={};tot={};slots={}
    # Post-order booked stock and cash limits
    booked={(i,k):S.stock(i,k)+sum(p['q'] for p in S.pending if (p['i'],p['k'])==(i,k))+sum(q for (ii,s,kk),q in orders.items() if (ii,kk)==(i,k)) for i,k in d.it}
    wslots={i:sum(booked[i,k]/num(d.p[k],'slot') for k in d.ks) for i in d.f};cash={i:S.budget(i)-S.cash[i] for i in d.f};seen=set()
    for (i,s,k),q in orders.items():
        cash[i]-=q*S.quotes[s,k][1]
        if s!='R' and (i,s) not in S.active and (i,s) not in seen:cash[i]-=num(d.suppliers[s],'activation');seen.add((i,s))
    for k in d.ks:
        D={i:max(1,sum(S.ds[i,k])) for i in d.f}
        cov=lambda j,L:(S.stock(j,k)+sum(p['q'] for p in S.pending if (p['i'],p['k'])==(j,k) and t<p['due']<=t+L))/D[j]
        for j in sorted(d.f,key=lambda j:cov(j,1)):
            for i in sorted((x for x in d.f if x!=j),key=lambda x:-S.stock(x,k)/D[x]):
                r=P.right[i,j,k];L=int(P.arc[i,j]['lead_days'])
                if t+L>H or S.factor<=0 or S.today[i,k][0]-S.today[i,k][1]>TOL:continue
                need=min(a,H-t)*D[j]-cov(j,L)*D[j]-sum(q for (ii,jj,kk),q in out.items() if (jj,kk)==(j,k))
                elig=sum(l[2] for l in S.lots[i,k] if l[1]>H+1 and l[1]-(t+L)>=num(r,'minimum_remaining_life_on_receipt'))
                use=sum(l[2] for l in S.lots[i,k] if l[1]>t+1);done=tot.get((i,k),0)
                q=min(need,elig-done,use-done-max(num(d.it[i,k],'donor_reserve_native'),min(b,H-t)*D[i]),num(r,'max_dispatch_per_day'),num(r,'max_dispatch_horizon')-S.sent[i,j,k],num(d.it[i,k],'transfer_max_total_native')-sum(v for (ii,jj,kk),v in S.sent.items() if (ii,kk)==(i,k))-done,(num(P.arc[i,j],'shared_handling_slots_per_day')*S.factor-slots.get((i,j),0))*num(d.p[k],'slot'),num(d.it[j,k],'storage_capacity_native')-booked[j,k],(d.wh[j]-wslots[j])*num(d.p[k],'slot'),cash[i]/num(r,'transfer_cash_qar_per_unit'))-1e-7
                if q<=1:continue
                out[i,j,k]=q;tot[i,k]=done+q;slots[i,j]=slots.get((i,j),0)+q/num(d.p[k],'slot');cash[i]-=q*num(r,'transfer_cash_qar_per_unit')
                booked[j,k]+=q;booked[i,k]-=q;wslots[j]+=q/num(d.p[k],'slot');wslots[i]-=q/num(d.p[k],'slot')
    return out
def go(arg):
    path,prm,ab=arg;d=Data(ROOT/'data/g1');P=Planner(d);S=State(d,path['meta'].get('overrides'))
    for row in path['days']:
        S.observe(row);x=act(S,d,*prm);
        if ab:x['transfers']=transfers(S,d,P,*ab,x['orders'])
        S.execute(x,P)
    r=report(S);return dict(id=path['meta']['id'],family=path['meta']['family'],decomp=decomp(d,S),**{k:r[k] for k in('cost','cash','mean_daily_ebci','normalized_shortage_pct','worst_daily_ebci','firm_cost','fulfilled','transfer')}),(S.audit if ab else None),r
def pair(arg):
    path,prm,ab=arg;import independent_audit as ia
    a,_,ra=go((path,prm,None));b,log,rb=go((path,prm,ab));d=Data(ROOT/'data/g1');b['cmp']=compare(ra,rb,d,{})
    if path['meta']['split']=='evaluation' or path['meta']['id'].startswith('C'):b['ledger_days']=ia.audit(path,json.loads(json.dumps(log)),rb,'cooperative')
    return a,b
if __name__=='__main__':
    s=json.loads((HERE/'rule.json').read_text())['selected'];prm=(s['theta'],s['phi'],s['alt'],s['tau']);d=Data(ROOT/'data/g1');pl=d.paths('planning');w=[p['meta']['probability'] for p in pl];n=len(pl)
    grid=list(itertools.product([1,2,3,4,6,8],[0,2,4,6,8,10]))
    with ProcessPoolExecutor(2) as e:
        res=list(e.map(go,[(p,prm,g) for g in grid for p in pl],chunksize=12));tab=[dict(a=g[0],b=g[1],cost=sum(x*r[0]['cost'] for x,r in zip(w,res[j*n:(j+1)*n])),ebci=sum(x*r[0]['mean_daily_ebci'] for x,r in zip(w,res[j*n:(j+1)*n]))) for j,g in enumerate(grid)]
        best=min(tab,key=lambda r:r['cost']);print('selected',best,'no-share planning cost',s['cost'],s['ebci']);out=dict(selected=best,grid=tab)
        for nm,ps in [('original',ev.load()),('confirm',sample(1000,20261224,'C'))]:
            out[nm]=[dict(no=a,yes=b) for a,b in e.map(pair,[(p,prm,(best['a'],best['b'])) for p in ps],chunksize=10)]
    (HERE/'rule_share.json').write_text(json.dumps(out))
    import numpy as np
    for nm in('original','confirm'):
        print(nm,{k:(np.mean([x['no'][k] for x in out[nm]]).round(3),np.mean([x['yes'][k] for x in out[nm]]).round(3)) for k in('cost','cash','mean_daily_ebci','normalized_shortage_pct')},'ledger days',sum(x['yes']['ledger_days'] for x in out[nm]))
