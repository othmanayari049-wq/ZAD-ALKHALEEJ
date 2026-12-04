"""Second implementation of lot-flow and cost accounting. No imports from G2/G3/G4."""
from pathlib import Path
import csv,json,gzip,math,collections
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data/g1';OUT=ROOT/'g5/results';TOL=2e-4
read=lambda n:list(csv.DictReader((D/n).open()))
key=lambda r,*ks:tuple(r[k] for k in ks)
index=lambda rs,*ks:{key(r,*ks):r for r in rs}
products={r['id']:r for r in read('commodities.csv')};firms={r['id']:r for r in read('companies.csv')};items=index(read('company_sku.csv'),'company','sku');supply=index(read('supplier_sku.csv'),'supplier','sku');access=index(read('supplier_access.csv'),'company','supplier','sku');arcs=index(read('transfer_arcs.csv'),'from','to');rights=index(read('transfer_rights.csv'),'from','to','sku');wh={r['company']:float(r['handling_slots_capacity']) for r in read('warehouse_capacity.csv')};sup={r['id']:r for r in read('suppliers.csv')};skus=list(products);pairs=list(items);batches=read('initial_batches.csv');pre=read('committed_orders.csv');num=lambda r,k:float(r[k]);rh=lambda x:math.floor(x+.5)
def check(c,msg):
    if not c:raise AssertionError(msg)
def close(x,y,msg):check(abs(x-y)<TOL,f'{msg}: {x} != {y}')
def audit(path,log,summary,policy):
    # Expiry-cohort ledger independent of production engine's named lot objects.
    inv={p:collections.defaultdict(float) for p in pairs};transit=[];cash=dict.fromkeys(firms,0.);cost=dict.fromkeys(firms,0.);sent=collections.defaultdict(float);active=set();demand=collections.defaultdict(float);served=collections.defaultdict(float);waste=collections.defaultdict(float);order_tot=collections.defaultdict(float);maxerr=0.
    for b in batches:inv[b['company'],b['sku']][int(b['expiry_day'])]+=num(b,'qty')
    for p in pre:transit.append((p['company'],p['sku'],int(p['scheduled_arrival_day']),int(p['expiry_day']),num(p,'qty'),'pre'))
    def stock(p):return sum(inv[p].values())
    def take(p,amount,eligible=lambda e:True):
        result=[]
        for e in sorted(inv[p]):
            if not eligible(e):continue
            q=min(amount,inv[p][e]);inv[p][e]-=q;amount-=q
            if q>0:result.append((e,q))
        close(amount,0,'lot deficit');return result
    def capacity(book):
        for i in firms:
            qty={k:stock((i,k))+(sum(q for j,kk,_,_,q,_ in transit if (i,k)==(j,kk)) if book else 0) for k in skus}
            check(all(v<=num(items[i,k],'storage_capacity_native')+TOL for k,v in qty.items()),'SKU capacity');check(sum(v/num(products[k],'slot') for k,v in qty.items())<=wh[i]+TOL,'warehouse capacity')
    for t,(row,rec) in enumerate(zip(path['days'],log),1):
        check(t==rec['day']==row[0],'time');kept=[]
        for i,k,due,e,q,typ in transit:
            if due<=t and (typ!='pre' or (row[2]>=450 and (i!='B' or row[10]>=600))):check(e>t,'expired receipt');inv[i,k][e]+=q
            else:kept.append((i,k,due,e,q,typ))
        transit=kept;capacity(False);tod={}
        for i,k in pairs:
            a=items[i,k];D= rh(num(a,'base_daily_demand')*row[1]/1000*(row[9]/1000 if i=='B' else 1)*row[12+skus.index(k)]/1000*[1000,1010,1020,1030,1080,900,930][(t-1)%7]/1000)
            q=min(stock((i,k)),D);take((i,k),q);tod[i,k]=(D,q);demand[i,k]+=D;served[i,k]+=q;cost[i]+=(D-q)*num(products[k],'shortage');close(rec['demand'][i+'_'+k],D,'demand');close(rec['served'][i+'_'+k],q,'served')
        shared=collections.defaultdict(float);daily_slots=collections.defaultdict(float);out=collections.defaultdict(float)
        for kk,q in rec['orders'].items():
            i,s,k=kk.split('/');j=['R','X','E'].index(s);a=supply[s,k];cap=math.floor(num(a,'base_shared_daily_capacity')*row[2+j]/1000);quota=cap*num(items[i,k],'base_daily_demand')/sum(num(items[ii,k],'base_daily_demand') for ii in firms);link=math.floor(num(access[i,s,k],'base_link_daily_capacity')*(row[10]/1000 if i=='B' and s=='R' else 1));lead=int(num(a,'base_quoted_lead_days'))+row[6+j];price=rh(num(a,'base_quote_qar_per_unit')*row[5])/1000
            check(access[i,s,k]['eligible']=='true' and 0<=q<=min(quota,link)+TOL and t+lead<=30,'order');shared[s,k]+=q;check(shared[s,k]<=cap+TOL,'shared supply');charge=price*q
            if s!='R' and (i,s) not in active:charge+=num(sup[s],'activation');active.add((i,s))
            cash[i]+=charge;cost[i]+=charge;order_tot[i,k]+=q;transit.append((i,k,t+lead,t+int(num(products[k],'life')),q,'purchase'))
        for kk,q in rec['transfers'].items():
            check(policy!='no_share','no-share policy');i,j,k=kk.split('/');r=rights[i,j,k];lead=int(arcs[i,j]['lead_days']);check(r['authorized_conditional']=='true' and int(r['day_start'])<=t<=int(r['day_end']) and t+lead<=30,'transfer right/lead');check(0<=q<=num(r,'max_dispatch_per_day')+TOL and sent[i,j,k]+q<=num(r,'max_dispatch_horizon')+TOL,'transfer cap');close(tod[i,k][0],tod[i,k][1],'donor service');sent[i,j,k]+=q;out[i,k]+=q;daily_slots[i,j]+=q/num(products[k],'slot');charge=q*num(r,'transfer_cash_qar_per_unit');cash[i]+=charge;cost[i]+=charge
            for e,v in take((i,k),q,lambda e:e>31 and e-(t+lead)>=num(r,'minimum_remaining_life_on_receipt')):transit.append((j,k,t+lead,e,v,'transfer'))
        for (i,j),v in daily_slots.items():check(v<=num(arcs[i,j],'shared_handling_slots_per_day')*row[11]/1000+TOL,'arc cap')
        for i,k in out:
            check(sum(q for e,q in inv[i,k].items() if e>t+1)>=num(items[i,k],'donor_reserve_native')-TOL,'reserve');check(sum(q for (ii,j,kk),q in sent.items() if (ii,kk)==(i,k))<=num(items[i,k],'transfer_max_total_native')+TOL,'donor cap')
        for i,k in pairs:
            expired=sum(q for e,q in inv[i,k].items() if e<=t+1);waste[i,k]+=expired;inv[i,k]={e:q for e,q in inv[i,k].items() if e>t+1};inv[i,k]=collections.defaultdict(float,inv[i,k]);cost[i]+=expired*num(products[k],'disposal')+stock((i,k))*num(products[k],'holding');close(stock((i,k)),rec['stock'][i+'_'+k],'closing inventory')
            if t==30:cost[i]+=max(0,num(items[i,k],'terminal_stock_target_native')-stock((i,k)))*num(items[i,k],'terminal_shortfall_penalty_qar_per_unit')
        for i in firms:check(cash[i]<=num(firms[i],'cash')+TOL,'cash budget');close(cash[i],rec['cash'][i],'cash accounting')
        capacity(True)
        for k in skus:
            total=sum(num(b,'qty') for b in batches+pre if b['sku']==k)+sum(order_tot[i,k] for i in firms);used=sum(stock((i,k))+served[i,k]+waste[i,k] for i in firms)+sum(q for _,kk,_,_,q,_ in transit if kk==k);close(total,used,'network balance')
        close(100*min(q/D for D,q in tod.values() if D>0),rec['ebci'],'EBCI')
        for i,k in pairs:
            a=sum(q for j,kk,_,_,q,_ in transit if (j,kk)==(i,k));b=sum(p['q'] for p in rec['pending'] if (p['i'],p['k'])==(i,k));close(a,b,'pipeline total')
    for i in firms:close(cost[i],summary['firm_cost'][i],'firm economic cost')
    for i,k in pairs:close(served[i,k],summary['fulfilled'][i+'_'+k],'horizon service')
    close(sum(cost.values()),summary['cost'],'total cost');close(sum(cash.values()),summary['cash'],'total cash')
    return len(log)
def main():
    paths={p['meta']['id']:p for f in sorted((D/'evaluation').glob('*.json')) for p in json.loads(f.read_text())};errors=[];runs=days=0;records=0
    for f in sorted(OUT.glob('E*.json.gz')):
        v=json.load(gzip.open(f,'rt'));r=v['summary'];sid=r['meta']['id'];records+=1
        for policy,log in v['logs'].items():
            try:days+=audit(paths[sid],log,r['policies'][policy],policy);runs+=1
            except Exception as e:errors.append(dict(scenario=sid,policy=policy,error=repr(e)))
    report=dict(status='PASS' if not errors else 'FAIL',scenario_records=records,verified_policy_runs=runs,verified_network_days=days,errors=errors,method='Independent expiry-cohort accounting, no optimizer/controller imports')
    (OUT/'independent_audit.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
