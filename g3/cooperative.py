"""G3 restricted protected scenario-tree LP. Exact within fixed activation/offer policy.
All operational data synthetic. No held-out paths accessed. Run from repo root.
"""
import argparse,csv,json,hashlib,sys,time,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'g2'))
from baseline import Data,Tree,H,SUP,EPS,num,rows,keyed,check,Model
ALPHA=.90; RISK_WEIGHT=1000.; TOL=2e-4
RIGHT_HASH={'transfer_arcs.csv':'8f36058a95a67a7111e251d0d3d07a2fbb8b554a','transfer_rights.csv':'707c82cbaac96a2acb5c277e6c3406d49edea0b2'}
def sha(p):
    b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def add(a,j,v):a[j]=a.get(j,0.)+v
def merge(a,b,f=1.):
    for j,v in b.items():add(a,j,f*v)
    return a
def dot(a,x):return sum(v*x[j] for j,v in a.items())
def close(a,b,msg):check(abs(a-b)<=TOL,msg+f' {a} vs {b}')
def cvar(losses,alpha=ALPHA):
    remaining=1-alpha;total=0.
    for loss,p in sorted(losses,reverse=True):
        q=min(remaining,p);total+=q*loss;remaining-=q
        if remaining<1e-12:break
    check(remaining<1e-9,'CVaR probabilities');return total/(1-alpha)
def minimal_settlement(delta,caps):
    # Positive delta requires compensation; negative delta can finance it.
    b={i:max(0.,v) for i,v in delta.items()};need=sum(b.values())
    for i in delta:
        check(b[i]<=caps[i]+TOL,'recipient settlement cap')
    for i in sorted(delta):
        if delta[i]<0:
            pay=min(need,-delta[i],caps[i]);b[i]=-pay;need-=pay
    check(need<=TOL,'insufficient settlement gains');return b
class Inputs:
    def __init__(self,root,ref):
        self.d=Data(root);self.tr=Tree(self.d,self.d.paths('planning'));d=self.d;tr=self.tr
        for name,h in RIGHT_HASH.items():check(sha(root/name)==h,'transfer data hash '+name)
        self.arc=keyed(rows(root,'transfer_arcs.csv'),'from','to');self.right=keyed(rows(root,'transfer_rights.csv'),'from','to','sku')
        self.ref=json.loads((ref/'planning_summary.json').read_text());self.hard=self.ref['hard_terminal'];self.refday={};self.refcost={};self.refserved={};self.act={};self.offer={};self.factor={};self.prob={}
        for r in rows(ref,'planning_daily.csv'):
            n,i,k=r['node'],r['firm'],r['sku'];key=n,i,k
            z={v:float(r[v]) for v in ('demand','fulfilled','ending','order_R','order_X','order_E')}
            if key in self.refday:
                for v in z:close(z[v],self.refday[key][v],'reference nonanticipativity')
            self.refday[key]=z
        for s in self.ref['scenarios']:
            sc=s['scenario'];self.prob[sc]=s['probability']
            for f in s['firm']:self.refcost[sc,f['firm']]=f['cost']
            for n,r in zip(tr.pathnodes[sc],tr.paths[sc]['days']):
                if n in self.factor:check(self.factor[n]==r[11],'arc factor nonanticipativity')
                self.factor[n]=r[11]
        for n in tr.order:
            parent=tr.nodes[n]['parent']
            for i in d.f:
                for s in ('X','E'):
                    active=(self.act[parent,i,s][0] if parent else False) or any(self.refday[n,i,k]['order_'+s]>1e-7 for k in d.ks)
                    self.act[n,i,s]=(active, active and not (self.act[parent,i,s][0] if parent else False))
                for k in d.ks:
                    self.offer[n,i,k]=self.refday[n,i,k]['ending']>=num(d.it[i,k],'donor_reserve_native')-1e-7
        for sc,path in tr.pathnodes.items():
            for i in d.f:
                ac=sum(num(d.suppliers[s],'activation') for n in path for s in ('X','E') if self.act[n,i,s][1]);f=next(f for a in self.ref['scenarios'] if a['scenario']==sc for f in a['firm'] if f['firm']==i);close(ac,f['cost_components']['activation'],'fixed activation reference')
                for k in d.ks:self.refserved[sc,i,k]=sum(self.refday[n,i,k]['fulfilled'] for n in path)
        self.old={};self.exp={};self.init={}
        for i in d.f:
            for k in d.ks:
                bs=[b for b in d.batches if b['company']==i and b['sku']==k];old=[b for b in bs if int(b['expiry_day'])<=H+1];check(len(old)==1,'one early cohort');self.old[i,k]=num(old[0],'qty');self.exp[i,k]=int(old[0]['expiry_day']);self.init[i,k]=sum(num(b,'qty') for b in bs)
                # Conservative rights: only long-life lots eligible, all such lots guaranteed to meet every applicable receipt floor throughout horizon.
                minlife=max(num(r,'minimum_remaining_life_on_receipt') for (u,v,l),r in self.right.items() if l==k)
                check(all(int(b['expiry_day'])-H>=minlife for b in bs if b not in old),'long-lot minimum life');check(all(int(b['expiry_day'])-H>=minlife for b in d.pre if b['company']==i and b['sku']==k),'prepaid life');check(int(d.p[k]['life'])+1-H>=minlife,'new lot life')

def solve(inp,name,sharing=False,reference=None,weight=0.,epsilon=None,risk_only=False,no_rights=False,full_reserve=False,seconds=20):
    """Full tree LP with frozen G2 activations. Reserve-safe windows common to all policies.
    Optional full_reserve uses an exact binary conditional reserve gate (not default).
    """
    d,tr=inp.d,inp.tr;N=tr.nodes;K=d.ks;F=list(d.f);m=Model();cost={};const={};cashconst={};losses={};service={};leafcost={};leafconst={};trans={};inbound=defaultdict(list);outbound=defaultdict(list)
    # Fixed activation and same reference offer windows for every matched policy.
    for n in tr.order:
        a=N[n];t=a['t'];p=a['p']
        for i in F:
            m.var((n,i,'cash'),num(d.f[i],'cash'));cost[n,i]={};const[n,i]=0.;cashconst[n,i]=sum(num(d.suppliers[s],'activation') for s in ('X','E') if inp.act[n,i,s][1]);const[n,i]+=cashconst[n,i]
            for k in K:
                prod=d.p[k];it=d.it[i,k];D=sum(a['ds'][i,k]);cap=num(it,'storage_capacity_native');ex=inp.exp[i,k];old=inp.old[i,k];const[n,i]+=D*num(prod,'shortage')
                def v(key,ub,c=0.,integer=0):
                    j=m.var((n,i,*key),ub,integer=integer);add(cost[n,i],j,c);return j
                v(('serve',k),D,-num(prod,'shortage'));v(('end',k),cap,num(prod,'holding'));v(('old_end',k),old if t<ex-1 else 0.);v(('old_use',k),old if t<ex else 0.);v(('waste',k),old if t==ex-1 else 0.,num(prod,'disposal'))
                if t==H:v(('terminal',k),0. if inp.hard else num(it,'terminal_stock_target_native'),num(it,'terminal_shortfall_penalty_qar_per_unit'))
                for s in SUP:
                    _,price,lead=a['quotes'][s,k];ub=a['limits'][i,s,k] if t+lead<=H and (s=='R' or inp.act[n,i,s][0]) else 0.;v(('order',s,k),ub,price)
        if sharing and not no_rights:
            for (i,j,k),r in inp.right.items():
                lead=int(inp.arc[i,j]['lead_days'])
                if (not full_reserve and not inp.offer[n,i,k]) or t+lead>H or not int(r['day_start'])<=t<=int(r['day_end']) or r['authorized_conditional']!='true' or inp.factor[n]<=0:continue
                idx=m.var((n,'transfer',i,j,k),num(r,'max_dispatch_per_day'));trans[n,i,j,k]=idx;outbound[n,i,k].append(idx);add(cost[n,i],idx,num(r,'transfer_cash_qar_per_unit'))
    I=m.idx
    for n in tr.order:
        a=N[n];t=a['t']
        for h in a['anc']:
            for (i,j,k),arc in ((key,inp.arc[key[0],key[1]]) for key in inp.right):
                if N[h]['t']+int(arc['lead_days'])==t and (h,i,j,k) in trans:inbound[n,j,k].append(trans[h,i,j,k])
        for i in F:
            par=a['parent'];cash={I[n,i,'cash']:1.};shared={};sharedrhs=d.wh[i]
            if par:add(cash,I[par,i,'cash'],-1)
            for k in K:
                prod=d.p[k];it=d.it[i,k];cap=num(it,'storage_capacity_native');slot=num(prod,'slot');opening=0. if par else inp.init[i,k];pre=sum(num(b,'qty') for b in a['receipts'] if b['company']==i and b['sku']==k);arr={}
                if par:add(arr,I[par,i,'end',k],1)
                for h in a['anc']:
                    for s in SUP:
                        if N[h]['t']+N[h]['quotes'][s,k][2]==t:add(arr,I[h,i,'order',s,k],1)
                for idx in inbound[n,i,k]:add(arr,idx,1)
                bal={I[n,i,'end',k]:1,I[n,i,'serve',k]:1,I[n,i,'waste',k]:1};merge(bal,arr,-1)
                for idx in outbound[n,i,k]:add(bal,idx,1)
                m.eq(bal,opening+pre);m.row(arr,hi=cap-opening-pre);merge(shared,arr,1/slot);sharedrhs-=(opening+pre)/slot
                # old cohort cannot be transferred; long cohort nonnegative after dispatch.
                ob={I[n,i,'old_end',k]:1,I[n,i,'old_use',k]:1,I[n,i,'waste',k]:1}
                if par:add(ob,I[par,i,'old_end',k],-1)
                m.eq(ob,0. if par else inp.old[i,k]);m.row({I[n,i,'old_use',k]:1,I[n,i,'serve',k]:-1},hi=0);m.row({I[n,i,'old_end',k]:1,I[n,i,'end',k]:-1},hi=0)
                if full_reserve and outbound[n,i,k]:
                    gate=m.var((n,i,'offer_gate',k),1,integer=1);m.row({**{idx:1 for idx in outbound[n,i,k]},gate:-sum(m.ub[idx] for idx in outbound[n,i,k])},hi=0);m.row({I[n,i,'end',k]:1,gate:-num(it,'donor_reserve_native')},lo=0)
                elif not full_reserve and inp.offer[n,i,k]:m.row({I[n,i,'end',k]:1},lo=num(it,'donor_reserve_native'))
                if t==H:m.row({I[n,i,'end',k]:1,I[n,i,'terminal',k]:1},lo=num(it,'terminal_stock_target_native'))
                for s in SUP:add(cash,I[n,i,'order',s,k],-a['quotes'][s,k][1])
                for j in F:
                    if (n,i,j,k) in trans:add(cash,trans[n,i,j,k],-num(inp.right[i,j,k],'transfer_cash_qar_per_unit'))
            m.row(shared,hi=sharedrhs);m.eq(cash,cashconst[n,i])
        for (i,j),arc in inp.arc.items():
            m.row({trans[n,i,j,k]:1/num(d.p[k],'slot') for k in K if (n,i,j,k) in trans},hi=math.floor(num(arc,'shared_handling_slots_per_day')*inp.factor[n]+.5)/1000)
    # Scope: own daily service at least original G2 for matched no-share models, corresponding risk/cost no-share reference for cooperation.
    floor=reference['daily'] if reference else {key:v['fulfilled'] for key,v in inp.refday.items()}
    for (n,i,k),v in floor.items():m.row({I[n,i,'serve',k]:1},lo=max(0.,v-1e-7))
    # per-leaf path limits, scenario-wise compensation, normalized shortage loss.
    for sc,path in tr.pathnodes.items():
        lc={};cc={};den={};loss={};
        for i in F:
            lc[i]={};cc[i]=sum(const[n,i] for n in path)
            for n in path:merge(lc[i],cost[n,i])
            for k in K:
                den[i,k]=sum(sum(N[n]['ds'][i,k]) for n in path)
                for n in path:
                    if den[i,k]>0:add(loss,I[n,i,'serve',k],-100/(len(F)*len(K)*den[i,k]))
                m.row({idx:1 for n in path for idx in outbound[n,i,k]},hi=num(d.it[i,k],'transfer_max_total_native'))
        for (i,j,k),r in inp.right.items():m.row({trans[n,i,j,k]:1 for n in path if (n,i,j,k) in trans},hi=num(r,'max_dispatch_horizon'))
        if reference:
            settle={}
            for i in F:
                cap=num(d.f[i],'settlementCap');b=m.var((sc,'settlement_shift',i),2*cap);settle[b]=1.;row=dict(lc[i]);add(row,b,-1);m.row(row,hi=reference['firmcost'][sc,i]-cc[i]-cap+1e-7)
            m.eq(settle,sum(num(d.f[i],'settlementCap') for i in F))
        losses[sc]=loss;leafcost[sc]=lc;leafconst[sc]=cc
    # CVaR for normalized percentage shortage. Constants 100 (all company/SKU demand positive).
    eta=m.var(('eta',),100);risk={eta:1.}
    for sc,loss in losses.items():
        u=m.var((sc,'tail_excess'),100);a=dict(loss);add(a,eta,-1);add(a,u,-1);m.row(a,hi=-100);risk[u]=inp.prob[sc]/(1-ALPHA)
    ec={};c0=0.
    for (n,i),a in cost.items():merge(ec,a,N[n]['p']);c0+=N[n]['p']*const[n,i]
    if epsilon is not None:m.row(risk,hi=epsilon)
    objective=dict(risk) if risk_only else merge(dict(ec),risk,weight)
    for j,v in objective.items():m.c[j]=v
    start=time.perf_counter()
    if any(m.integrality):
        r,elapsed,residual,integrality=m.solve(seconds);x=r.x;status=int(r.status);message=str(r.message);bound=float(r.mip_dual_bound)+(0 if risk_only else c0)
    else:
        A=coo_matrix((m.vv,(m.rr,m.cc)),shape=(len(m.lo),len(m.c))).tocsr();lo=np.array(m.lo);hi=np.array(m.hi);eq=np.isfinite(lo)&np.isfinite(hi)&(lo==hi);upper=np.isfinite(hi)&~eq;lower=np.isfinite(lo)&~eq
        from scipy.sparse import vstack
        r=linprog(np.array(m.c),A_ub=vstack([A[upper],-A[lower]],format='csr'),b_ub=np.r_[hi[upper],-lo[lower]],A_eq=A[eq],b_eq=lo[eq],bounds=np.c_[np.zeros(len(m.c)),m.ub],method='highs',options={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8,'time_limit':100});elapsed=time.perf_counter()-start
        check(r.success,f'{name}: {r.message}');x=r.x;ax=A@x;residual=max(np.max(np.maximum(lo-ax,0)),np.max(np.maximum(ax-hi,0)));integrality=0.;status=int(r.status);message=str(r.message);bound=float(r.fun)+(0 if risk_only else c0)
    check(residual<1e-4,'matrix residual');check(x is not None,'no solution')
    val={key:float(x[j]) for key,j in I.items()};daily={(n,i,k):val[n,i,'serve',k] for n in tr.order for i in F for k in K};firmcost={(sc,i):dot(lc[i],x)+leafconst[sc][i] for sc,lc in leafcost.items() for i in F};loss={sc:100+dot(l,x) for sc,l in losses.items()}
    riskval=cvar([(v,inp.prob[sc]) for sc,v in loss.items()]);actualcost=dot(ec,x)+c0
    if weight>0 or risk_only or epsilon is not None:check(dot(risk,x)+TOL>=riskval,'CVaR epigraph');check(epsilon is None or riskval<=epsilon+TOL,'risk cap')
    result={'name':name,'status':status,'message':message,'seconds':elapsed,'variables':len(m.c),'rows':len(m.lo),'binary':sum(m.integrality),'matrix_residual':float(residual),'objective_value':float(r.fun)+(0 if risk_only else c0),'solver_bound':bound,'expected_cost':actualcost,'cvar90_shortage_pct':riskval,'risk_weight':weight,'epsilon':epsilon,'risk_only':risk_only,'sharing':sharing,'reserve_mode':'conditional_binary' if full_reserve else 'fixed_safe_offer_windows','terminal_hard':inp.hard,'reference':reference['name'] if reference else 'G2_daily_service','scenario_loss':loss,'daily':daily,'firmcost':firmcost,'values':val}
    if reference:
        for sc in tr.pathnodes:
            # Replace any arbitrary feasible solver settlement by a deterministic minimal-flow settlement.
            raw={i:firmcost[sc,i]-reference['firmcost'][sc,i] for i in F}; caps={i:num(d.f[i],'settlementCap') for i in F}; settled=minimal_settlement(raw,caps)
            for i,b in settled.items():val[sc,'settlement_shift',i]=b+caps[i]
    result['replay']=replay(inp,result,reference,full_reserve);print(name, 'cost',round(actualcost,3),'CVaR',round(riskval,5),'sec',round(elapsed,2),'transfer_events',result['replay']['transfer_events'],flush=True)
    return result

# Independent physical simulation with original lot IDs, expiry and positive transfer lead.
def replay(inp,r,ref,full_reserve):
    d,tr=inp.d,inp.tr;F=list(d.f);K=d.ks;v=r['values'];reports=[];transfer_events=[];daily=[];maxerr=0.;maxreserve=0.;maxir=0.;maxservice=0.;maxcash=0.;maxnet=0.;expected_cost=0.;exp_ebci=0.;exp_cash=0.;exp_waste={k:0. for k in K};exp_trans={k:0. for k in K};exp_items={k:{'demand':0.,'served':0.,'terminal':0.} for k in K};nchecks=0
    def eq(a,b,msg):
        nonlocal maxerr
        maxerr=max(maxerr,abs(a-b));close(a,b,msg)
    for sc,path in tr.pathnodes.items():
        p=inp.prob[sc];lots=defaultdict(list);pend=[];cash={i:0. for i in F};cost={i:defaultdict(float) for i in F};arcqty=defaultdict(float);donqty=defaultdict(float);total_init=defaultdict(float);total_pre=defaultdict(float);total_orders=defaultdict(float);total_serv=defaultdict(float);total_waste=defaultdict(float);demand=defaultdict(float);served=defaultdict(float);ebci=[];old_names=set();used=set()
        for b in d.batches:
            i,k=b['company'],b['sku'];lots[i,k].append([b['batch_id'],int(b['expiry_day']),num(b,'qty')]);total_init[k]+=num(b,'qty');
            if int(b['expiry_day'])<=H+1:old_names.add(b['batch_id'])
        for b in d.pre:
            pend.append({'id':b['order_id'],'i':b['company'],'k':b['sku'],'expiry':int(b['expiry_day']),'q':num(b,'qty'),'due':int(b['scheduled_arrival_day']),'kind':'pre'});total_pre[b['sku']]+=num(b,'qty')
        def take(i,k,q,eligible):
            rem=q;parts=[]
            for b in sorted(lots[i,k],key=lambda a:(a[1],a[0])):
                if not eligible(b):continue
                z=min(max(0.,rem),b[2]);b[2]-=z;rem-=z
                if z>1e-8:parts.append((b[0],b[1],z))
            check(abs(rem)<=TOL,'insufficient eligible stock');return parts
        for n in path:
            a=tr.nodes[n];t=a['t'];raw=tr.paths[sc]['days'][t-1];ds,quotes,links,limits=d.obs(raw);due=[]
            for b in pend:
                ok=t>=b['due'] and raw[2]>=450 and (b['i']!='B' or raw[10]>=600) if b['kind']=='pre' else t==b['due']
                if ok:
                    check(b['expiry']>t,'expired receipt');lots[b['i'],b['k']].append([b['id'],b['expiry'],b['q']]);due.append(b)
            pend=[b for b in pend if b not in due];rat=[];startstock={};daytrans=defaultdict(float)
            for i in F:
                check(sum(sum(b[2] for b in lots[i,k])/num(d.p[k],'slot') for k in K)<=d.wh[i]+TOL,'shared warehouse cap')
                for s in ('X','E'):
                    if inp.act[n,i,s][1]:check((i,s) not in used,'double activation');used.add((i,s));z=num(d.suppliers[s],'activation');cash[i]+=z;cost[i]['activation']+=z
                for k in K:
                    D=sum(ds[i,k]);q=v[n,i,'serve',k];startstock[i,k]=sum(b[2] for b in lots[i,k]);check(startstock[i,k]<=num(d.it[i,k],'storage_capacity_native')+TOL,'SKU capacity');check(-TOL<=q<=D+TOL,'demand bound');check(all(b[1]>t or b[2]<TOL for b in lots[i,k]),'expired stock');take(i,k,q,lambda b:b[1]>t);total_serv[k]+=q;demand[i,k]+=D;served[i,k]+=q;rat.append(q/D if D else 1.);cost[i]['shortage']+=(D-q)*num(d.p[k],'shortage')
                    f=ref['daily'][n,i,k] if ref else inp.refday[n,i,k]['fulfilled'];maxservice=max(maxservice,f-q);check(q>=f-TOL,'daily service protection')
                    for s in SUP:
                        o=v[n,i,'order',s,k];_,price,lead=quotes[s,k];check(-TOL<=o<=limits[i,s,k]+TOL and o<=links[i,s,k]+TOL,'quota/link');check(o<TOL or s=='R' or (i,s) in used,'supplier activation');check(o<TOL or t+lead<=H,'late order');cash[i]+=o*price;cost[i]['procurement']+=o*price;total_orders[k]+=o
                        if o>1e-8:pend.append({'id':f'{i}_{n}_{s}_{k}','i':i,'k':k,'expiry':t+int(d.p[k]['life']),'q':o,'due':t+lead,'kind':'new'})
            for s in SUP:
                for k in K:check(sum(v[n,i,'order',s,k] for i in F)<=quotes[s,k][0]+TOL,'network supplier cap')
            for (i,j,k),right in inp.right.items():
                q=v.get((n,'transfer',i,j,k),0.);check(q>=-TOL,'negative transfer')
                if q<=1e-8:continue
                check(r['sharing'] and right['authorized_conditional']=='true' and int(right['day_start'])<=t<=int(right['day_end']),'rights');check(full_reserve or inp.offer[n,i,k],'offer window');lead=int(inp.arc[i,j]['lead_days']);arrival=t+lead;check(arrival>t and arrival<=H,'transfer lead');check(q<=num(right,'max_dispatch_per_day')+TOL,'daily arc qty');arcqty[i,j,k]+=q;donqty[i,k]+=q;daytrans[i,j]+=q/num(d.p[k],'slot');check(arcqty[i,j,k]<=num(right,'max_dispatch_horizon')+TOL and donqty[i,k]<=num(d.it[i,k],'transfer_max_total_native')+TOL,'horizon transfer cap');parts=take(i,k,q,lambda b:b[0] not in old_names and b[1]-arrival>=num(right,'minimum_remaining_life_on_receipt'))
                for bid,expiry,z in parts:pend.append({'id':bid,'i':j,'k':k,'expiry':expiry,'q':z,'due':arrival,'kind':'transfer'});transfer_events.append({'scenario':sc,'day':t,'arrival':arrival,'from':i,'to':j,'sku':k,'unit':d.p[k]['unit'],'batch_id':bid,'expiry':expiry,'qty':z})
                cost[i]['transfer']+=q*num(right,'transfer_cash_qar_per_unit');cash[i]+=q*num(right,'transfer_cash_qar_per_unit');exp_trans[k]+=p*q
            for (i,j),q in daytrans.items():check(q<=math.floor(num(inp.arc[i,j],'shared_handling_slots_per_day')*raw[11]+.5)/1000+TOL,'arc slots')
            for i in F:
                for k in K:
                    waste=0.
                    for b in lots[i,k]:
                        if b[1]==t+1:waste+=b[2];b[2]=0.
                    lots[i,k]=[b for b in lots[i,k] if b[2]>1e-8];end=sum(b[2] for b in lots[i,k]);eq(end,v[n,i,'end',k],'inventory replay');eq(waste,v[n,i,'waste',k],'waste replay');total_waste[k]+=waste;cost[i]['disposal']+=waste*num(d.p[k],'disposal');cost[i]['holding']+=end*num(d.p[k],'holding');out=sum(v.get((n,'transfer',i,j,k),0.) for j in F if j!=i)
                    if out>TOL or (not full_reserve and inp.offer[n,i,k]):
                        res=num(d.it[i,k],'donor_reserve_native');maxreserve=max(maxreserve,res-end);check(end>=res-TOL,'donor reserve')
                    if t==H:
                        slack=max(0.,num(d.it[i,k],'terminal_stock_target_native')-end);eq(slack,v[n,i,'terminal',k],'terminal');check(not inp.hard or slack<TOL,'hard terminal');cost[i]['terminal']+=slack*num(d.it[i,k],'terminal_shortfall_penalty_qar_per_unit');exp_items[k]['terminal']+=p*end
                    daily.append({'scenario':sc,'day':t,'node':n,'firm':i,'sku':k,'unit':d.p[k]['unit'],'demand':sum(ds[i,k]),'served':v[n,i,'serve',k],'ending':end,'outgoing':out,'waste':waste,**{f'order_{s}':v[n,i,'order',s,k] for s in SUP}})
                eq(cash[i],v[n,i,'cash'],'cash replay');maxcash=max(maxcash,cash[i]-num(d.f[i],'cash'));check(cash[i]<=num(d.f[i],'cash')+TOL,'cash cap')
            # network conservation includes both pending supplier and transfer pipelines.
            for k in K:
                stock=sum(b[2] for i in F for b in lots[i,k]);pipe=sum(b['q'] for b in pend if b['k']==k);err=total_init[k]+total_pre[k]+total_orders[k]-total_serv[k]-total_waste[k]-stock-pipe;maxnet=max(maxnet,abs(err));check(abs(err)<TOL,'network conservation')
            ebci.append(100*min(rat));nchecks+=len(F)
        check(all(b['kind']=='pre' for b in pend),'new pipeline beyond horizon');loss=100*sum(1-served[i,k]/demand[i,k] for i in F for k in K)/(len(F)*len(K));eq(loss,r['scenario_loss'][sc],'normalized loss');netcost=0.;firm=[];settlements=[]
        for i in F:
            c=sum(cost[i].values());eq(c,r['firmcost'][sc,i],'economic cost');netcost+=c
            b=v.get((sc,'settlement_shift',i),num(d.f[i],'settlementCap'))-num(d.f[i],'settlementCap');settlements.append(b);check(abs(b)<=num(d.f[i],'settlementCap')+TOL,'compensation cap')
            if ref:
                excess=c-b-ref['firmcost'][sc,i];maxir=max(maxir,excess);check(excess<=TOL,'individual rationality')
            firm.append({'firm':i,'cost':c,'cash':cash[i],'net_compensation_received':b,'net_cost':c-b,'reference_cost':ref['firmcost'][sc,i] if ref else None,'cost_components':dict(cost[i])})
        eq(sum(settlements),0.,'zero sum compensation');expected_cost+=p*netcost;exp_cash+=p*sum(cash.values());exp_ebci+=p*sum(ebci)/H
        for k in K:
            exp_waste[k]+=p*total_waste[k];exp_items[k]['demand']+=p*sum(demand[i,k] for i in F);exp_items[k]['served']+=p*sum(served[i,k] for i in F)
        reports.append({'scenario':sc,'probability':p,'cost':netcost,'cash':sum(cash.values()),'loss_pct':loss,'mean_daily_ebci_pct':sum(ebci)/H,'worst_daily_ebci_pct':min(ebci),'firm':firm})
    eq(expected_cost,r['expected_cost'],'expected cost');eq(cvar([(x['loss_pct'],x['probability']) for x in reports]),r['cvar90_shortage_pct'],'CVaR replay');
    return {'firm_days':nchecks,'violations':0,'max_equality_error':maxerr,'max_network_conservation_error':maxnet,'max_reserve_shortfall':maxreserve,'max_service_shortfall':maxservice,'max_ir_excess_qar':maxir,'max_cash_excess':maxcash,'expected_cash':exp_cash,'expected_mean_daily_ebci_pct':exp_ebci,'worst_daily_ebci_pct':min(s['worst_daily_ebci_pct'] for s in reports),'expected_waste_by_sku':exp_waste,'expected_transfer_by_sku':exp_trans,'transfer_events':len(transfer_events),'items':exp_items,'scenarios':reports,'transfer_rows':transfer_events,'daily_rows':daily}

def save(r,out):
    out.mkdir(parents=True,exist_ok=True);a=r['replay'];summary={k:v for k,v in r.items() if k not in ('values','daily','firmcost','replay')};summary['replay']={k:v for k,v in a.items() if k not in ('transfer_rows','daily_rows')};(out/(r['name']+'.json')).write_text(json.dumps(summary,indent=2)+'\n')
    for name,rr in [('transfers',a['transfer_rows']),('daily',a['daily_rows'])]:
        if rr:
            with (out/(r['name']+'_'+name+'.csv')).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'data/g1');ap.add_argument('--reference',type=Path,default=ROOT/'g2/results');ap.add_argument('--out',type=Path,default=ROOT/'g3/results');ap.add_argument('--weight',type=float,default=RISK_WEIGHT);ap.add_argument('--full-reserve',action='store_true');args=ap.parse_args();inp=Inputs(args.data,args.reference);out=args.out
    b=solve(inp,'B1_matched');save(b,out);close(b['expected_cost'],inp.ref['expected_modeled_cost'],'B1 objective reproduction')
    c=solve(inp,'NIMAH_cost',True,b);save(c,out)
    br=solve(inp,'B1_CVaR',weight=args.weight);save(br,out)
    cr=solve(inp,'NIMAH_CVaR',True,br,weight=args.weight);save(cr,out)
    # Pareto frontier with one fixed reference, cost endpoint and risk-only endpoint; lexicographic refinement.
    rr=solve(inp,'NIMAH_risk_endpoint_raw',True,b,risk_only=True);save(rr,out)
    riskmin=rr['cvar90_shortage_pct'];riskmax=c['cvar90_shortage_pct'];
    for label,eps in [('pareto_risk_endpoint',riskmin+1e-6),('pareto_mid_25',riskmin+.25*(riskmax-riskmin)+1e-6),('pareto_mid_50',riskmin+.5*(riskmax-riskmin)+1e-6),('pareto_mid_75',riskmin+.75*(riskmax-riskmin)+1e-6)]:
        if riskmax-riskmin>1e-5 or label=='pareto_risk_endpoint':p=solve(inp,label,True,b,epsilon=eps);save(p,out)
    z=solve(inp,'NIMAH_zero_rights',True,b,no_rights=True);save(z,out);close(z['expected_cost'],b['expected_cost'],'zero rights regression')
    if args.full_reserve:
        full=out/'conditional_binary';bf=solve(inp,'B1_matched_full',full_reserve=True);save(bf,full);close(bf['expected_cost'],inp.ref['expected_modeled_cost'],'full B1 objective');f=solve(inp,'NIMAH_full_cost',True,bf,full_reserve=True,seconds=12);save(f,full)
if __name__=='__main__':main()
