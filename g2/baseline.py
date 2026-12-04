"""ZAD G2: scenario-tree independent inventory baseline (synthetic)."""
import argparse, csv, json, math, time, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix

H=30; EPS=1e-5; SUP=('R','X','E'); DAYS=(1000,1010,1020,1030,1080,900,930)
HASHES={'committed_orders.csv':'b418eebfcb5631f8048e326d909b0cc411137d85','commodities.csv':'11cde501318228e9b5fa3961eadc38836365e406','companies.csv':'6fce0e8a87bbc1f712ed07771cdf005dd8ac72dd','company_sku.csv':'9bf69bced2ccabbab338a7f5052ca9ca368dcbcb','initial_batches.csv':'1f4eda96f314788c3efaf78214a067d227409bc1','planning.json':'bea3b62dd4d75f0388b8e4e0f95230c160a2a820','stress.json':'f4d1bf1622fb47d88bfc88cb979a227ebd2b3a77','supplier_access.csv':'e44e8052a3adf01b13d8e4735c22a7c11cdea789','supplier_sku.csv':'be0dcfe3a20e50b7ac8200add69b8c91bf4e7c5d','suppliers.csv':'e06a5d8c97e7badfa158e5bc1ac814f4dadd1785','warehouse_capacity.csv':'01fa64edaa5ec3a8a6475f5ba1592abde9ab986c'}
def check(cond,msg):
    if not cond: raise AssertionError(msg)
def rh(x): return math.floor(x+0.5)
def rows(root,name):
    with (root/name).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def keyed(rs,*keys):return {tuple(r[k] for k in keys):r for r in rs}
def num(r,k):return float(r[k])
class Data:
    def __init__(self,root):
        self.root=root
        for name,expected in HASHES.items():
            b=(root/name).read_bytes(); sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest();check(sha==expected,'G1 hash mismatch '+name)
        self.p={r['id']:r for r in rows(root,'commodities.csv')};self.f={r['id']:r for r in rows(root,'companies.csv')};self.it=keyed(rows(root,'company_sku.csv'),'company','sku');self.s=keyed(rows(root,'supplier_sku.csv'),'supplier','sku');self.access=keyed(rows(root,'supplier_access.csv'),'company','supplier','sku');self.wh={r['company']:float(r['handling_slots_capacity']) for r in rows(root,'warehouse_capacity.csv')};self.batches=rows(root,'initial_batches.csv');self.pre=rows(root,'committed_orders.csv');self.suppliers={r['id']:r for r in rows(root,'suppliers.csv')};self.ks=list(self.p)
    def obs(self,r):
        t,d,reg,alt,em,price,rd,ad,ed,bd,ba,tr,*tail=r
        ds={}; quotes={};links={}
        for (i,k),a in self.it.items():
            total=rh(num(a,'base_daily_demand')*d/1000*(bd/1000 if i=='B' else 1)*tail[self.ks.index(k)]/1000*DAYS[(t-1)%7]/1000); fs=rh(total*num(a,'food_service_share'));ds[i,k]=(total-fs,fs)
        for (s,k),a in self.s.items():
            j=SUP.index(s);quotes[s,k]=(math.floor(num(a,'base_shared_daily_capacity')*[reg,alt,em][j]/1000),rh(num(a,'base_quote_qar_per_unit')*price)/1000,int(num(a,'base_quoted_lead_days'))+[rd,ad,ed][j])
        for (i,s,k),a in self.access.items():links[i,s,k]=math.floor(num(a,'base_link_daily_capacity')*(ba/1000 if i=='B' and s=='R' else 1)) if a['eligible']=='true' else 0
        limits={(i,s,k):min(links[i,s,k],quotes[s,k][0]*num(self.it[i,k],'base_daily_demand')/sum(num(self.it[j,k],'base_daily_demand') for j in self.f)) for i,s,k in links}
        return ds,quotes,links,limits
    def paths(self,split):return json.loads((self.root/(split+'.json')).read_text())
class Tree:
    def __init__(self,d,paths):
        self.paths={p['meta']['id']:p for p in paths};self.nodes={};self.pathnodes={};self.override=paths[0]['meta'].get('overrides',{}) if len(paths)==1 else {}; seen={}
        for sc,p in self.paths.items():
            weight=p['meta']['probability'] if p['meta']['probability'] is not None else 1.;prefix=[];history=[];pending={r['order_id']:r for r in d.pre}
            for r in p['days']:
                t=r[0];n=r[-1];ds,quotes,links,limits=d.obs(r);arrivals=[]
                for oid,a in list(pending.items()):
                    if t>=int(a['scheduled_arrival_day']) and r[2]>=450 and (a['company']!='B' or r[10]>=600):arrivals.append(a);del pending[oid]
                sig=(tuple(ds.values()),tuple(quotes.values()),tuple(links.values()),tuple(a['order_id'] for a in arrivals))
                history.append(sig);key=tuple(history)
                check(key not in seen or seen[key]==n,'distinct nodes have identical observed histories');seen[key]=n
                if n not in self.nodes:self.nodes[n]={'t':t,'parent':prefix[-1] if prefix else None,'anc':tuple(prefix),'p':0.,'ds':ds,'quotes':quotes,'links':links,'limits':limits,'receipts':arrivals,'sig':key}
                z=self.nodes[n];check(z['sig']==key and z['anc']==tuple(prefix),'nonanticipativity information mismatch');z['p']+=weight;prefix.append(n)
            self.pathnodes[sc]=prefix
        self.order=sorted(self.nodes,key=lambda n:self.nodes[n]['t']);check(abs(sum(self.nodes[n]['p'] for n in self.order if self.nodes[n]['t']==H)-1)<EPS,'scenario weights')
class Model:
    def __init__(self):self.c=[];self.ub=[];self.integrality=[];self.names=[];self.idx={};self.rr=[];self.cc=[];self.vv=[];self.lo=[];self.hi=[]
    def var(self,key,ub=np.inf,c=0.,integer=0):
        j=len(self.c);self.idx[key]=j;self.names.append(key);self.c.append(c);self.ub.append(ub);self.integrality.append(integer);return j
    def row(self,a,lo=-np.inf,hi=np.inf):
        i=len(self.lo);self.lo.append(lo);self.hi.append(hi)
        for j,v in a.items():
            if v:self.rr.append(i);self.cc.append(j);self.vv.append(v)
    def eq(self,a,rhs):self.row(a,rhs,rhs)
    def solve(self,seconds):
        A=coo_matrix((self.vv,(self.rr,self.cc)),shape=(len(self.lo),len(self.c))).tocsc();start=time.perf_counter();r=milp(np.array(self.c),integrality=np.array(self.integrality),bounds=Bounds(np.zeros(len(self.c)),np.array(self.ub)),constraints=LinearConstraint(A,np.array(self.lo),np.array(self.hi)),options={'time_limit':seconds,'mip_rel_gap':1e-7});elapsed=time.perf_counter()-start
        if r.x is None:raise RuntimeError(f'Solver no feasible incumbent: {r.status} {r.message}')
        x=r.x;ax=A@x;vi=max(float(np.max(np.maximum(np.array(self.lo)-ax,0))),float(np.max(np.maximum(ax-np.array(self.hi),0))),float(np.max(np.maximum(-x,0))),float(np.max(np.maximum(x-np.array(self.ub),0))));check(vi<1e-4,f'linear residual {vi}')
        integ=max((abs(x[j]-round(x[j])) for j,z in enumerate(self.integrality) if z),default=0.);check(integ<1e-5,'integrality')
        return r,elapsed,vi,integ

def solve_firm(d,tr,i,seconds=90,hard_terminal=False):
    m=Model();K=d.ks;N=tr.nodes;cash=0. if tr.override.get('zero_cash') else num(d.f[i],'cash'); init={};old={};exp={};constant=0.
    for k in K:
        bs=[b for b in d.batches if b['company']==i and b['sku']==k];init[k]=sum(num(b,'qty') for b in bs); short=[b for b in bs if int(b['expiry_day'])<=H+1 or (tr.override.get('near_expiry') and b['batch_id'].endswith('_1'))];check(len(short)==1,'G2 supports one expiry cohort within horizon per SKU');old[k]=num(short[0],'qty');exp[k]=2 if tr.override.get('near_expiry') else int(short[0]['expiry_day']);check(all(int(b['expiry_day'])>H+1 for b in bs if b not in short),'long life cohort')
    for n in tr.order:
        a=N[n];t=a['t'];p=a['p'];m.var((n,'cash'),cash)
        for s in ('X','E'):
            m.var((n,'active',s),1,integer=1);m.var((n,'activate',s),1,c=p*num(d.suppliers[s],'activation'),integer=1)
        for k in K:
            prod=d.p[k];it=d.it[i,k];D=sum(a['ds'][i,k]);constant+=p*D*num(prod,'shortage');cap=num(it,'storage_capacity_native')
            m.var((n,'serve',k),D,-p*num(prod,'shortage'));m.var((n,'end',k),cap,p*num(prod,'holding'))
            m.var((n,'old_end',k),old[k] if t<exp[k]-1 else 0.);m.var((n,'old_use',k),old[k] if t<exp[k] else 0.);m.var((n,'waste',k),old[k] if t==exp[k]-1 else 0.,p*num(prod,'disposal'))
            if t==H:m.var((n,'terminal_slack',k),0. if hard_terminal else num(it,'terminal_stock_target_native'),p*num(it,'terminal_shortfall_penalty_qar_per_unit'))
            for s in SUP:
                _,price,lead=a['quotes'][s,k];check(t+int(num(prod,'life'))>H+1,'new lot expiry beyond horizon assumption');lim=a['limits'][i,s,k] if t+lead<=H else 0.
                m.var((n,'order',s,k),lim,p*price)
    I=m.idx
    for n in tr.order:
        a=N[n];t=a['t'];parent=a['parent'];cost={I[n,'cash']:1};shared={};sharedrhs=d.wh[i]
        if parent:cost[I[parent,'cash']]=-1
        for s in ('X','E'):
            z={I[n,'active',s]:1,I[n,'activate',s]:-1}
            if parent:z[I[parent,'active',s]]=-1
            m.eq(z,0);cost[I[n,'activate',s]]=-num(d.suppliers[s],'activation')
        for k in K:
            prod=d.p[k];it=d.it[i,k];cap=num(it,'storage_capacity_native');slot=num(prod,'slot');pre=sum(num(b,'qty') for b in a['receipts'] if b['company']==i and b['sku']==k)
            arrival={};opening=0. if parent else init[k]
            if parent:arrival[I[parent,'end',k]]=1.
            for h in a['anc']:
                ah=N[h]
                for s in SUP:
                    if ah['t']+ah['quotes'][s,k][2]==t:arrival[I[h,'order',s,k]]=1.
            b={I[n,'end',k]:1,I[n,'serve',k]:1,I[n,'waste',k]:1,**{j:-v for j,v in arrival.items()}};m.eq(b,opening+pre)
            m.row(arrival,hi=cap-opening-pre)
            for j,v in arrival.items():shared[j]=shared.get(j,0)+v/slot
            sharedrhs-=(opening+pre)/slot
            ob={I[n,'old_end',k]:1,I[n,'old_use',k]:1,I[n,'waste',k]:1}
            if parent:ob[I[parent,'old_end',k]]=-1
            m.eq(ob,0. if parent else old[k]);m.row({I[n,'old_use',k]:1,I[n,'serve',k]:-1},hi=0);m.row({I[n,'old_end',k]:1,I[n,'end',k]:-1},hi=0)
            if t==H:m.row({I[n,'end',k]:1,I[n,'terminal_slack',k]:1},lo=num(it,'terminal_stock_target_native'))
            for s in SUP:
                j=I[n,'order',s,k];_,price,lead=a['quotes'][s,k];cost[j]=-price
                if s!='R':m.row({j:1,I[n,'active',s]:-m.ub[j]},hi=0)
        m.row(shared,hi=sharedrhs);m.eq(cost,0)
    r,elapsed,resid,integ=m.solve(seconds);x={key:float(v) for key,v in zip(m.names,r.x)}
    obj=float(r.fun+constant);bound=float(getattr(r,'mip_dual_bound',r.fun)+constant);gap=max(0.,obj-bound)/max(1.,abs(obj));meta={'firm':i,'status':int(r.status),'message':str(r.message),'objective':obj,'lower_bound':bound,'gap':gap,'solver_relative_gap_shifted':float(getattr(r,'mip_gap',0.)),'seconds':elapsed,'variables':len(m.c),'rows':len(m.lo),'binary_variables':sum(m.integrality),'max_linear_residual':resid,'max_integrality_error':integ}
    return x,meta

# Independent replay: original batch IDs and explicit order pipeline, not constraint matrix.
def replay(d,tr,solutions,metas):
    records=[];scenario_metrics=[];audit={'max_inventory_error':0.,'max_cost_error':0.,'max_capacity_excess':0.,'max_supplier_excess':0.,'max_cash_excess':0.,'max_batch_balance_error':0.,'max_terminal_error':0.,'violations':0,'replayed_firm_days':0,'replayed_batch_days':0};exp_cost={i:0. for i in d.f}
    def valid(cond,msg):check(cond,msg)
    def equal(v,w,msg):valid(abs(v-w)<1e-4,msg+f': {v} != {w}')
    for sc,path in tr.pathnodes.items():
        p=tr.paths[sc];weight=p['meta']['probability'] if p['meta']['probability'] is not None else 1.;net_item={k:{'demand':0.,'served':0.,'waste':0.,'terminal':0.,'terminal_shortfall':0.} for k in d.ks};firm_metrics=[];daily_service=defaultdict(list)
        for i in d.f:
            x=solutions[i];lots={k:[] for k in d.ks};pend={};qty_balance=defaultdict(float);received=defaultdict(float);served=defaultdict(float);wasted=defaultdict(float);ordered=defaultdict(float);cost={'procurement':0.,'activation':0.,'holding':0.,'shortage':0.,'disposal':0.,'terminal':0.};used=set();cash=0.
            for b in d.batches:
                if b['company']==i:
                    e=2 if tr.override.get('near_expiry') and b['batch_id'].endswith('_1') else int(b['expiry_day']);lots[b['sku']].append([e,num(b,'qty'),b['batch_id']]);qty_balance[b['sku']]+=num(b,'qty')
            for a in d.pre:
                if a['company']==i:pend[a['order_id']]={'k':a['sku'],'q':num(a,'qty'),'expiry':int(a['expiry_day']),'scheduled':int(a['scheduled_arrival_day']),'pre':True}
            for n in path:
                a=tr.nodes[n];t=a['t'];r=p['days'][t-1];ds,quotes,links,limits=d.obs(r);audit['replayed_firm_days']+=1
                for oid,b in list(pend.items()):
                    due=t>=b['scheduled'] and r[2]>=450 and (i!='B' or r[10]>=600) if b['pre'] else t==b['scheduled']
                    if due:
                        valid(b['expiry']>t,'expired receipt');lots[b['k']].append([b['expiry'],b['q'],oid]);received[b['k']]+=b['q'];del pend[oid]
                for s in ('X','E'):
                    z=x[n,'activate',s];valid(abs(z-round(z))<EPS,'activation integrality')
                    if z>.5:valid(s not in used,'double activation');used.add(s);cost['activation']+=num(d.suppliers[s],'activation');cash+=num(d.suppliers[s],'activation')
                    equal(x[n,'active',s],float(s in used),'activation state')
                slot_total=sum(sum(b[1] for b in lots[k])/num(d.p[k],'slot') for k in d.ks);audit['max_capacity_excess']=max(audit['max_capacity_excess'],slot_total-d.wh[i]);valid(slot_total<=d.wh[i]+EPS,'pre-service warehouse cap')
                for k in d.ks:
                    prod=d.p[k];it=d.it[i,k];opening=sum(b[1] for b in lots[k]);audit['max_capacity_excess']=max(audit['max_capacity_excess'],opening-num(it,'storage_capacity_native'));valid(opening<=num(it,'storage_capacity_native')+EPS,'SKU cap');valid(all(b[0]>t or b[1]<EPS for b in lots[k]),'expired opening stock')
                    D=sum(ds[i,k]);q=x[n,'serve',k];valid(-EPS<=q<=D+EPS and q<=opening+EPS,'service feasibility');left=q
                    for b in sorted(lots[k],key=lambda b:(b[0],b[2])):
                        take=min(b[1],max(0.,left));b[1]-=take;left-=take;audit['replayed_batch_days']+=1
                    valid(abs(left)<EPS,'FEFO insufficient inventory');w=0.
                    for b in lots[k]:
                        if b[0]==t+1:w+=b[1];b[1]=0.
                    lots[k]=[b for b in lots[k] if b[1]>1e-8];ending=sum(b[1] for b in lots[k]);equal(ending,x[n,'end',k],'FEFO ending stock');equal(w,x[n,'waste',k],'FEFO waste');audit['max_inventory_error']=max(audit['max_inventory_error'],abs(ending-x[n,'end',k]),abs(w-x[n,'waste',k]));served[k]+=q;wasted[k]+=w
                    imbalance=qty_balance[k]+received[k]-served[k]-wasted[k]-ending;audit['max_batch_balance_error']=max(audit['max_batch_balance_error'],abs(imbalance));valid(abs(imbalance)<1e-4,'batch conservation')
                    cost['holding']+=ending*num(prod,'holding');cost['shortage']+=(D-q)*num(prod,'shortage');cost['disposal']+=w*num(prod,'disposal')
                    for s in SUP:
                        o=x[n,'order',s,k];cap,price,lead=quotes[s,k];valid(-EPS<=o<=limits[i,s,k]+EPS and o<=links[i,s,k]+EPS,'order quota/link');valid(o<EPS or s=='R' or s in used,'supplier activated');valid(o<EPS or t+lead<=H,'late order')
                        if o>1e-8:pend[f'{n}_{s}_{k}']={'k':k,'q':o,'expiry':t+int(prod['life']),'scheduled':t+lead,'pre':False};ordered[k]+=o
                        cost['procurement']+=o*price;cash+=o*price
                    net_item[k]['demand']+=D;net_item[k]['served']+=q;net_item[k]['waste']+=w;daily_service[t].append(q/D if D else 1.)
                    if t==H:
                        short=max(0.,num(it,'terminal_stock_target_native')-ending);equal(short,x[n,'terminal_slack',k],'terminal slack');audit['max_terminal_error']=max(audit['max_terminal_error'],abs(short-x[n,'terminal_slack',k]));cost['terminal']+=short*num(it,'terminal_shortfall_penalty_qar_per_unit');net_item[k]['terminal']+=ending;net_item[k]['terminal_shortfall']+=short
                    records.append({'scenario':sc,'day':t,'node':n,'firm':i,'sku':k,'unit':prod['unit'],'demand':D,'retail_demand':ds[i,k][0],'food_service_demand':ds[i,k][1],'fulfilled':q,'retail_fulfilled':q*ds[i,k][0]/D if D else 0.,'food_service_fulfilled':q*ds[i,k][1]/D if D else 0.,'shortage':D-q,'opening':opening,'ending':ending,'expiry_waste':w,**{f'order_{s}':x[n,'order',s,k] for s in SUP}})
                equal(cash,x[n,'cash'],'cash state');budget=0. if tr.override.get('zero_cash') else num(d.f[i],'cash');audit['max_cash_excess']=max(audit['max_cash_excess'],cash-budget);valid(cash<=budget+EPS,'cash budget')
            valid(all(b['pre'] for b in pend.values()),'new order outstanding')
            for k in d.ks:
                committed=sum(num(a,'qty') for a in d.pre if a['company']==i and a['sku']==k);outstanding=sum(b['q'] for b in pend.values() if b['k']==k);equal(committed+ordered[k],received[k]+outstanding,'pipeline conservation')
            total=sum(cost.values());exp_cost[i]+=weight*total;firm_metrics.append({'firm':i,'cost':total,'cash':cash,'cost_components':cost,'pending_prepaid_by_sku':{k:sum(b['q'] for b in pend.values() if b['k']==k) for k in d.ks}})
        for n in path:
            for s in SUP:
                for k in d.ks:
                    cap=tr.nodes[n]['quotes'][s,k][0];q=sum(solutions[i][n,'order',s,k] for i in d.f);audit['max_supplier_excess']=max(audit['max_supplier_excess'],q-cap);valid(q<=cap+EPS,'shared supplier capacity')
        for k,z in net_item.items():z['fulfillment']=z['served']/z['demand'] if z['demand'] else None;z['shortage']=z['demand']-z['served'];z['unit']=d.p[k]['unit']
        ebci=[min(daily_service[t])*100 for t in range(1,H+1)];scenario_metrics.append({'scenario':sc,'probability':weight,'firm':firm_metrics,'item':net_item,'cost':sum(f['cost'] for f in firm_metrics),'cash':sum(f['cash'] for f in firm_metrics),'mean_daily_ebci_pct':sum(ebci)/H,'worst_daily_ebci_pct':min(ebci),'days_ebci_ge90':sum(v>=90-EPS for v in ebci),'daily_ebci_pct':ebci})
    for i in d.f:equal(exp_cost[i],metas[i]['objective'],'independent economic objective');audit['max_cost_error']=max(audit['max_cost_error'],abs(exp_cost[i]-metas[i]['objective']))
    return records,scenario_metrics,audit

def run(d,paths,seconds,hard_terminal=False):
    tr=Tree(d,paths);solutions={};metas={}
    for i in d.f:solutions[i],metas[i]=solve_firm(d,tr,i,seconds,hard_terminal);print(i,metas[i]['status'],round(metas[i]['objective'],3),'gap',metas[i]['gap'], 'sec',round(metas[i]['seconds'],2),flush=True)
    rec,sc,audit=replay(d,tr,solutions,metas);expected=sum(s['probability']*s['cost'] for s in sc);bound=sum(m['lower_bound'] for m in metas.values());items={k:{'unit':d.p[k]['unit'],**{v:sum(s['probability']*s['item'][k][v] for s in sc) for v in ('demand','served','shortage','waste','terminal','terminal_shortfall')}} for k in d.ks}
    for k,z in items.items():z['fulfillment_pct']=100*z['served']/z['demand'] if z['demand'] else None
    result={'model':'G2-B1-v1.0','data_version':'G1-v1.0.0','hard_terminal':hard_terminal,'scipy':scipy.__version__,'numpy':np.__version__,'scenario_count':len(paths),'nodes':len(tr.nodes),'solver':metas,'expected_modeled_cost':expected,'expected_cash':sum(s['probability']*s['cash'] for s in sc),'expected_cost_lower_bound':bound,'relative_gap':max(0.,expected-bound)/max(1.,abs(expected)),'all_solver_optimal_status':all(m['status']==0 for m in metas.values()),'expected_mean_daily_ebci_pct':sum(s['probability']*s['mean_daily_ebci_pct'] for s in sc),'worst_daily_ebci_pct':min(s['worst_daily_ebci_pct'] for s in sc),'items':items,'audit':audit,'scenarios':sc,'interpretation':'synthetic planning-tree optimization; fixed supplier quotas, no sharing, no CVaR; stress paths are offline perfect-information checks, not operational performance'}
    return result,rec

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=Path(__file__).resolve().parents[1]/'data/g1');ap.add_argument('--out',type=Path,default=Path('g2/results'));ap.add_argument('--seconds',type=float,default=90);ap.add_argument('--stress',action='store_true');ap.add_argument('--hard-terminal',action='store_true');args=ap.parse_args();d=Data(args.data);args.out.mkdir(parents=True,exist_ok=True)
    if args.stress:
        results=[]
        for p in d.paths('stress'):
            print('STRESS',p['meta']['id'],flush=True);r,_=run(d,[p],args.seconds);results.append(r);(args.out/'stress.json').write_text(json.dumps(results,indent=2)+'\n')
    else:
        r,rec=run(d,d.paths('planning'),args.seconds,args.hard_terminal);(args.out/'planning_summary.json').write_text(json.dumps(r,indent=2)+'\n')
        with (args.out/'planning_daily.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=rec[0]);w.writeheader();w.writerows(rec)
        print('VERIFIED',r['expected_modeled_cost'],r['relative_gap'],r['audit'],flush=True)
if __name__=='__main__':main()
