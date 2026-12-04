"""Observation-only rolling-horizon model, G1 synthetic data. Development only."""
import argparse,copy,json,sys,time
from pathlib import Path
from collections import defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'g2'),str(ROOT/'g3')]
from baseline import Data,Model,num,rows,keyed,H,SUP
from cooperative import RIGHT_HASH,sha,minimal_settlement
OPTIONS=('alternate','emergency','donor_A','donor_B','donor_C'); LOOK=14; TOL=2e-4

def req(ok,msg):
    if not ok: raise ValueError(msg)
class State:
    def __init__(self,d,over=None):
        self.d=d;self.t=0;self.over=over or {};self.lots=defaultdict(list);self.pending=[];self.cash=defaultdict(float);self.cost=defaultdict(float);self.active=set();self.sent=defaultdict(float);self.served=defaultdict(float);self.dem=defaultdict(float);self.waste=defaultdict(float);self.orders=defaultdict(float);self.audit=[];self.fallback=0
        for b in d.batches:self.lots[b['company'],b['sku']].append([b['batch_id'],2 if self.over.get('near_expiry') and b['batch_id'].endswith('_1') else int(b['expiry_day']),num(b,'qty')])
        for b in d.pre:self.pending.append(dict(id=b['order_id'],i=b['company'],k=b['sku'],q=num(b,'qty'),due=int(b['scheduled_arrival_day']),e=int(b['expiry_day']),kind='pre'))
        self.init={k:sum(num(b,'qty') for b in d.batches+d.pre if b['sku']==k) for k in d.ks};self.capacity(True)
    def stock(self,i,k):return sum(b[2] for b in self.lots[i,k])
    def budget(self,i):return 0. if self.over.get('zero_cash') else num(self.d.f[i],'cash')
    def capacity(self,book=False):
        d=self.d
        for i in d.f:
            slots=0.
            for k in d.ks:
                q=self.stock(i,k)+sum(p['q'] for p in self.pending if book and (p['i'],p['k'])==(i,k));req(q<=num(d.it[i,k],'storage_capacity_native')+TOL,'SKU cap');slots+=q/num(d.p[k],'slot')
            req(slots<=d.wh[i]+TOL,'warehouse cap')
    def take(self,i,k,q,eligible=lambda b:True):
        parts=[];left=q
        for b in sorted(self.lots[i,k],key=lambda x:(x[1],x[0])):
            if eligible(b):
                z=min(max(left,0),b[2]);b[2]-=z;left-=z
                if z>1e-9:parts.append((b[0],b[1],z))
        req(abs(left)<TOL,'lot deficit');self.lots[i,k]=[b for b in self.lots[i,k] if b[2]>1e-9];return parts
    def observe(self,row):
        # Input is exactly the present observation; discard hidden scenario node.
        t=int(row[0]);req(t==self.t+1,'day sequence');self.t=t;d=self.d
        self.ds,self.quotes,self.links,self.limits=d.obs(list(row[:17])+['observed']);self.factor=row[11]/1000
        self.release={i:row[2]>=450 and (i!='B' or row[10]>=600) for i in d.f};keep=[]
        for p in self.pending:
            if p['due']<=t and (p['kind']!='pre' or self.release[p['i']]):
                req(p['e']>t,'expired receipt');self.lots[p['i'],p['k']].append([p['id'],p['e'],p['q']])
            else:keep.append(p)
        self.pending=keep;self.capacity();self.today={}
        for (i,k),g in self.ds.items():
            D=sum(g);q=min(D,self.stock(i,k));self.take(i,k,q);self.today[i,k]=(D,q);self.dem[i,k]+=D;self.served[i,k]+=q;self.cost[i]+=(D-q)*num(d.p[k],'shortage')
    def execute(self,a,P):
        d=self.d;t=self.t;spent=defaultdict(float);out=defaultdict(float);slots=defaultdict(float);newactive=set()
        for (i,s,k),q in a['orders'].items():
            cap,price,lead=self.quotes[s,k];req(q>=0 and q<=self.limits[i,s,k]+TOL and t+lead<=H,'order cap/lead');spent[i]+=price*q;self.orders[i,k]+=q
            if s!='R' and (i,s) not in self.active:newactive.add((i,s))
            self.pending.append(dict(id=f'P{t}-{i}-{s}-{k}',i=i,k=k,q=q,due=t+lead,e=t+int(num(d.p[k],'life')),kind='purchase'))
        for s,k in self.quotes:req(sum(q for (i,ss,kk),q in a['orders'].items() if (ss,kk)==(s,k))<=self.quotes[s,k][0]+TOL,'shared cap')
        for i,s in newactive:spent[i]+=num(d.suppliers[s],'activation')
        for (i,j,k),q in a['transfers'].items():
            r=P.right[i,j,k];lead=int(P.arc[i,j]['lead_days']);req(r['authorized_conditional']=='true' and int(r['day_start'])<=t<=int(r['day_end']) and t+lead<=H,'rights/lead');req(q>=0 and q<=num(r,'max_dispatch_per_day')+TOL and self.sent[i,j,k]+q<=num(r,'max_dispatch_horizon')+TOL,'transfer cap');req(self.today[i,k][0]-self.today[i,k][1]<=TOL,'own service');self.sent[i,j,k]+=q;out[i,k]+=q;slots[i,j]+=q/num(d.p[k],'slot');spent[i]+=q*num(r,'transfer_cash_qar_per_unit')
            for n,(bid,e,v) in enumerate(self.take(i,k,q,lambda b:b[1]>H+1 and b[1]-(t+lead)>=num(r,'minimum_remaining_life_on_receipt'))):self.pending.append(dict(id=f'{bid}@{t}-{j}-{n}',i=j,k=k,q=v,due=t+lead,e=e,kind='transfer'))
        for (i,j),v in slots.items():req(v<=num(P.arc[i,j],'shared_handling_slots_per_day')*self.factor+TOL,'arc slots')
        for i,k in out:
            req(sum(b[2] for b in self.lots[i,k] if b[1]>t+1)>=num(d.it[i,k],'donor_reserve_native')-TOL,'usable end-of-day reserve');req(sum(v for (ii,j,kk),v in self.sent.items() if (ii,kk)==(i,k))<=num(d.it[i,k],'transfer_max_total_native')+TOL,'total donor cap')
        for i in d.f:self.cash[i]+=spent[i];self.cost[i]+=spent[i];req(self.cash[i]<=self.budget(i)+TOL,'cash')
        self.active|=newactive
        for i,k in d.it:
            expired=sum(b[2] for b in self.lots[i,k] if b[1]<=t+1);self.lots[i,k]=[b for b in self.lots[i,k] if b[1]>t+1];self.waste[i,k]+=expired;self.cost[i]+=expired*num(d.p[k],'disposal')+self.stock(i,k)*num(d.p[k],'holding')
        self.capacity(True)
        for k in d.ks:
            v=self.init[k]+sum(self.orders[i,k]-self.served[i,k]-self.waste[i,k]-self.stock(i,k) for i in d.f)-sum(p['q'] for p in self.pending if p['k']==k);req(abs(v)<TOL,'network balance')
        if t==H:
            for (i,k),it in d.it.items():self.cost[i]+=max(0,num(it,'terminal_stock_target_native')-self.stock(i,k))*num(it,'terminal_shortfall_penalty_qar_per_unit')
        self.audit.append(dict(day=t,ebci=100*min((q/D for D,q in self.today.values() if D>0),default=1),demand={i+'_'+k:D for (i,k),(D,q) in self.today.items()},served={i+'_'+k:q for (i,k),(D,q) in self.today.items()},stock={i+'_'+k:self.stock(i,k) for i,k in d.it},cash=dict(self.cash),orders={'/'.join(k):v for k,v in a['orders'].items()},transfers={'/'.join(k):v for k,v in a['transfers'].items()},pending=copy.deepcopy(self.pending),fallback=a.get('fallback',False),projected_protection=a.get('projected_protection')))
class Planner:
    def __init__(self,d):
        self.d=d
        for n,h in RIGHT_HASH.items():req(sha(d.root/n)==h,'rights hash')
        self.arc=keyed(rows(d.root,'transfer_arcs.csv'),'from','to');self.right=keyed(rows(d.root,'transfer_rights.csv'),'from','to','sku')
    def solve(self,S,options=OPTIONS,look=LOOK,reference=None):
        """Persist current observations for forecast, 14-day receding horizon. Today's service already served FEFO. Future transfer decisions deferred."""
        d=self.d;t=S.t;last=min(H,t+look-1);T=range(t,last+1);m=Model();const=0.;orders={};trans={};act={};fixed=defaultdict(float);book=defaultdict(float);old={};long={};expiry={};out=defaultdict(list)
        def add(a,j,v):a[j]=a.get(j,0.)+v
        for i,k in d.it:
            es={b[1] for b in S.lots[i,k] if b[1]<=H+1};req(len(es)<=1,'short cohort');e=next(iter(es),H+2);expiry[i,k]=e;old[i,k]=sum(b[2] for b in S.lots[i,k] if b[1]==e);long[i,k]=S.stock(i,k)-old[i,k]
        for p in S.pending:
            due=max(t+1,p['due']) if p['kind']!='pre' or S.release[p['i']] else H+1;req(p['e']>H+1,'pending expiry')
            if due<=last:fixed[due,p['i'],p['k']]+=p['q']
            for day in T:
                if due>day:book[day,p['i'],p['k']]+=p['q']
        for i in d.f:
            for s,o in [('X','alternate'),('E','emergency')]:
                if o in options and (i,s) not in S.active:act[i,s]=m.var(('act',i,s),1,num(d.suppliers[s],'activation'),1)
        for day in T:
            for (i,k),it in d.it.items():
                p=d.p[k];cap=num(it,'storage_capacity_native');D=sum(S.ds[i,k]);e=expiry[i,k]
                m.var(('L',day,i,k),cap,num(p,'holding'));m.var(('O',day,i,k),cap if day<e-1 else 0,num(p,'holding'));m.var(('W',day,i,k),cap if day==e-1 else 0,num(p,'disposal'))
                if day>t:m.var(('UL',day,i,k),D,-num(p,'shortage'));m.var(('UO',day,i,k),D if day<e else 0,-num(p,'shortage'));const+=D*num(p,'shortage')
                if day==last:m.var(('Z',i,k),num(it,'terminal_stock_target_native'),num(it,'terminal_shortfall_penalty_qar_per_unit'))
                for s in SUP:
                    _,price,lead=S.quotes[s,k];allow=s=='R' or ('alternate' if s=='X' else 'emergency') in options;lim=S.limits[i,s,k] if allow and day+lead<=last else 0
                    if lim>0:orders[day,i,s,k]=m.var(('x',day,i,s,k),lim,price)
        for (i,j,k),r in self.right.items():
            lead=int(self.arc[i,j]['lead_days']);it=d.it[i,k]
            if 'donor_'+i not in options or t+lead>last or r['authorized_conditional']!='true' or not int(r['day_start'])<=t<=int(r['day_end']) or S.factor<=0 or S.today[i,k][1]<S.today[i,k][0]-TOL:continue
            eligible=sum(b[2] for b in S.lots[i,k] if b[1]>H+1 and b[1]-t-lead>=num(r,'minimum_remaining_life_on_receipt'));ub=min(eligible,max(0,sum(b[2] for b in S.lots[i,k] if b[1]>t+1)-num(it,'donor_reserve_native')),num(r,'max_dispatch_per_day'),num(r,'max_dispatch_horizon')-S.sent[i,j,k])
            if ub>1e-8:idx=m.var(('y',i,j,k),ub,num(r,'transfer_cash_qar_per_unit'));trans[i,j,k]=idx;out[i,k].append(idx)
        I=m.idx
        for i in d.f:
            c={idx:num(d.suppliers[s],'activation') for (ii,s),idx in act.items() if ii==i}
            for (day,ii,s,k),idx in orders.items():
                if ii==i:
                    c[idx]=S.quotes[s,k][1]
                    if (i,s) in act:m.row({idx:1,act[i,s]:-m.ub[idx]},hi=0)
            for (ii,j,k),idx in trans.items():
                if ii==i:c[idx]=num(self.right[ii,j,k],'transfer_cash_qar_per_unit')
            m.row(c,hi=max(0,S.budget(i)-S.cash[i]))
        for (i,j),a in self.arc.items():m.row({idx:1/num(d.p[k],'slot') for (ii,jj,k),idx in trans.items() if (ii,jj)==(i,j)},hi=num(a,'shared_handling_slots_per_day')*S.factor)
        for (i,k),it in d.it.items():
            if out[i,k]:m.row({idx:1 for idx in out[i,k]},hi=min(long[i,k],max(0,sum(b[2] for b in S.lots[i,k] if b[1]>t+1)-num(it,'donor_reserve_native')),num(it,'transfer_max_total_native')-sum(v for (ii,j,kk),v in S.sent.items() if (ii,kk)==(i,k))))
        for day in T:
            for i in d.f:
                wh={};whrhs=d.wh[i]
                for k in d.ks:
                    slot=num(d.p[k],'slot');cap=num(d.it[i,k],'storage_capacity_native');a={I['L',day,i,k]:1};o={I['O',day,i,k]:1,I['W',day,i,k]:1};rhs=fixed[day,i,k];orhs=0.;pending={}
                    if day==t:
                        rhs+=long[i,k];orhs=old[i,k]
                        for idx in out[i,k]:add(a,idx,1)
                    else:
                        add(a,I['L',day-1,i,k],-1);add(o,I['O',day-1,i,k],-1);add(a,I['UL',day,i,k],1);add(o,I['UO',day,i,k],1);m.row({I['UL',day,i,k]:1,I['UO',day,i,k]:1},hi=sum(S.ds[i,k]))
                    for (dd,ii,s,kk),idx in orders.items():
                        if (ii,kk)!=(i,k) or dd>day:continue
                        due=dd+S.quotes[s,k][2]
                        if due==day:add(a,idx,-1)
                        elif due>day:pending[idx]=1
                    for (ii,j,kk),idx in trans.items():
                        if (j,kk)!=(i,k):continue
                        due=t+int(self.arc[ii,j]['lead_days'])
                        if due==day:add(a,idx,-1)
                        elif due>day:pending[idx]=1
                    m.eq(a,rhs);m.eq(o,orhs);b={I['L',day,i,k]:1,I['O',day,i,k]:1,**pending};m.row(b,hi=cap-book[day,i,k]);whrhs-=book[day,i,k]/slot
                    for idx,v in b.items():add(wh,idx,v/slot)
                    if day==last:m.row({I['L',day,i,k]:1,I['O',day,i,k]:1,I['Z',i,k]:1},lo=num(d.it[i,k],'terminal_stock_target_native'))
                m.row(wh,hi=whrhs)
        # Individual projected economic costs and future service for same-state comparison.
        fc={i:{} for i in d.f}; fconst={i:0. for i in d.f}
        for day in T:
            if day>t:
                for i,k in d.it:fconst[i]+=sum(S.ds[i,k])*num(d.p[k],'shortage')
        for idx,key in enumerate(m.names):
            i=key[1] if key[0] in ('act','Z','y') else key[2]
            if m.c[idx]:fc[i][idx]=m.c[idx]
        if reference is not None:
            for (day,i,k),q in reference['forecast_service'].items():m.row({I['UL',day,i,k]:1,I['UO',day,i,k]:1},lo=max(0,q-1e-5))
            b={}
            for i in d.f:
                cap=0. if S.over.get('zero_cash') else num(d.f[i],'settlementCap');j=m.var(('settle',i),2*cap);b[j]=1;row=dict(fc[i]);row[j]=-1;m.row(row,hi=reference['forecast_cost'][i]-fconst[i]-cap+1e-5)
            m.eq(b,sum(0. if S.over.get('zero_cash') else num(d.f[i],'settlementCap') for i in d.f))
        r,secs,resid,integ=m.solve(8);req(r.status==0,'MPC solve not optimal')
        fcost={i:fconst[i]+sum(v*r.x[j] for j,v in a.items()) for i,a in fc.items()};fservice={(day,i,k):float(r.x[I['UL',day,i,k]]+r.x[I['UO',day,i,k]]) for day in T if day>t for i,k in d.it}
        req(abs(sum(fcost.values())-r.fun-const)<TOL,'projected cost reconciliation')
        protection=None
        if reference is not None:
            req(all(fservice[k]+TOL>=v for k,v in reference['forecast_service'].items()),'projected service')
            settlement=minimal_settlement({i:fcost[i]-reference['forecast_cost'][i] for i in d.f},{i:0 if S.over.get('zero_cash') else num(d.f[i],'settlementCap') for i in d.f})
            protection={'projected_cost':fcost,'reference_cost':reference['forecast_cost'],'settlement':settlement,'max_service_deficit':max((max(0,v-fservice[k]) for k,v in reference['forecast_service'].items()),default=0.)}
        return dict(projected_protection=protection,forecast_cost=fcost,forecast_service=fservice,objective=float(r.fun)+const,orders={(i,s,k):float(r.x[idx]) for (day,i,s,k),idx in orders.items() if day==t and r.x[idx]>1e-8},transfers={k:float(r.x[idx]) for k,idx in trans.items() if r.x[idx]>1e-8},seconds=secs,gap=float(getattr(r,'mip_gap',0.) or 0.),fallback=False)

def step(S,P,row,opts=OPTIONS,guard=False):
    S.observe(row);ref=None;reason=None
    try:
        ref=P.solve(S,tuple(o for o in opts if not o.startswith('donor_'))) if guard else None
        a=P.solve(S,opts,reference=ref);trial=copy.deepcopy(S);trial.execute(a,P)
    except (ValueError,AssertionError,RuntimeError) as e:
        reason=str(e)
        # A verified independent proposal is preferred to a no-new-orders fallback.
        a=ref if ref is not None else dict(orders={},transfers={})
        a=dict(a,fallback=True,reason=reason);trial=copy.deepcopy(S)
        try:trial.execute(a,P)
        except (ValueError,AssertionError,RuntimeError):
            a=dict(orders={},transfers={},fallback=True,reason=reason+'; reference rejected');trial=copy.deepcopy(S);trial.execute(a,P)
        trial.fallback+=1
    return trial,a

def report(S):
    return dict(cost=sum(S.cost.values()),cash=sum(S.cash.values()),firm_cost=dict(S.cost),mean_daily_ebci=float(np.mean([x['ebci'] for x in S.audit])),worst_daily_ebci=min(x['ebci'] for x in S.audit),normalized_shortage_pct=100*np.mean([1-S.served[i,k]/S.dem[i,k] for i,k in S.d.it]),fulfilled={i+'_'+k:S.served[i,k] for i,k in S.d.it},transfer={k:sum(v for (i,j,kk),v in S.sent.items() if kk==k) for k in S.d.ks},waste={k:sum(S.waste[i,k] for i in S.d.f) for k in S.d.ks},terminal={k:sum(S.stock(i,k) for i in S.d.f) for k in S.d.ks},fallback=S.fallback,days_verified=len(S.audit))
def run(d,P,path,opts,guard=False):
    S=State(d,path['meta'].get('overrides'));snaps={};secs=0.;reasons=[]
    for row in path['days']:
        if row[0] in (5,12,19):q=copy.deepcopy(S);q.observe(row);snaps[row[0]]=q
        start=time.perf_counter();S,a=step(S,P,row,opts,guard);secs+=time.perf_counter()-start
        if a.get('fallback'):reasons.append((row[0],a['reason']))
    return S,snaps,dict(report(S),solve_seconds=secs,fallback_reasons=reasons)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'g4/results');args=ap.parse_args();d=Data(ROOT/'data/g1');P=Planner(d);args.out.mkdir(parents=True,exist_ok=True);res={}
    paths=[x for x in d.paths('planning') if x['meta']['id'] in ('P01','P04','P12')]+[x for x in d.paths('stress') if x['meta']['id'] in ('S05','S07','S08')]
    for path in paths:
        sid=path['meta']['id'];res[sid]={}
        for n,opts in [('no_share',OPTIONS[:2]),('cooperative',OPTIONS)]:
            S,snaps,r=run(d,P,path,opts);res[sid][n]=r;(args.out/f'{sid}_{n}_daily.json').write_text(json.dumps(S.audit));print(sid,n,round(r['cost'],2),round(r['mean_daily_ebci'],3),'fallback',r['fallback'],flush=True)
        a,b=res[sid]['no_share'],res[sid]['cooperative'];delta={i:b['firm_cost'][i]-a['firm_cost'][i] for i in d.f};caps={i:0 if path['meta'].get('overrides',{}).get('zero_cash') else num(d.f[i],'settlementCap') for i in d.f}
        try:settle=minimal_settlement(delta,caps);financial=True
        except AssertionError:settle=None;financial=False
        res[sid]['comparison']=dict(cost_saving=a['cost']-b['cost'],ex_post_financial_feasible=financial,settlement=settle,horizon_company_sku_no_worse=all(b['fulfilled'][k]+TOL>=v for k,v in a['fulfilled'].items()));(args.out/'development.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':main()
