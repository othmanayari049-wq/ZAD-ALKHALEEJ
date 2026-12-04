"""Small independent analytical tests for G3 implementation."""
from cooperative import *
from types import SimpleNamespace

def fixture(old=2,long=15,reserve=5,cap=100,settle=100,recipient_day=2,authorized=True):
    d=Data.__new__(Data);d.ks=['rice'];d.f={i:{'cash':cap,'settlementCap':settle} for i in 'AB'};d.p={'rice':{'unit':'kg','life':120,'holding':0,'shortage':10,'disposal':.5,'slot':100}};d.it={(i,'rice'):{'storage_capacity_native':100,'terminal_stock_target_native':0,'terminal_shortfall_penalty_qar_per_unit':5,'donor_reserve_native':reserve,'transfer_max_total_native':6} for i in 'AB'};d.wh={'A':1,'B':1};d.pre=[];d.suppliers={s:{'activation':0} for s in SUP};d.batches=[{'batch_id':'A_old','company':'A','sku':'rice','qty':old,'expiry_day':2},{'batch_id':'A_long','company':'A','sku':'rice','qty':long,'expiry_day':120},{'batch_id':'B_old','company':'B','sku':'rice','qty':0,'expiry_day':2}]
    def obs(row):
        t=row[0];ds={('A','rice'):(1 if t==1 else 0,0),('B','rice'):(6 if t==recipient_day else 0,0)};qs={(s,'rice'):(0,1,1) for s in SUP};links={(i,s,'rice'):0 for i in 'AB' for s in SUP};return ds,qs,links,links
    d.obs=obs;p={'meta':{'id':'T','probability':1},'days':[[t,1000,1000,1000,1000,1000,0,0,0,1000,1000,1000,1000,1000,1000,1000,1000,f'T{t}'] for t in range(1,H+1)]};tr=Tree(d,[p]);arc={('A','B'):{'lead_days':1,'shared_handling_slots_per_day':1}};right={('A','B','rice'):{'authorized_conditional':str(authorized).lower(),'day_start':1,'day_end':30,'max_dispatch_per_day':6,'max_dispatch_horizon':6,'transfer_cash_qar_per_unit':1,'minimum_remaining_life_on_receipt':10}}
    refday={};offer={};act={};factor={}
    for n in tr.order:
        t=tr.nodes[n]['t'];factor[n]=1000
        for i in 'AB':
            for s in ('X','E'):act[n,i,s]=(False,False)
            refday[n,i,'rice']={'fulfilled':1 if i=='A' and t==1 and old+long>=1 else 0};offer[n,i,'rice']=i=='A' and long>=reserve
    return SimpleNamespace(d=d,tr=tr,arc=arc,right=right,hard=False,refday=refday,offer=offer,act=act,factor=factor,prob={'T':1},old={('A','rice'):old,('B','rice'):0},exp={('A','rice'):2,('B','rice'):2},init={('A','rice'):old+long,('B','rice'):0})

def case(name,inp,expected_base,expected_coop,transfer):
    b=solve(inp,name+'_base');c=solve(inp,name+'_coop',True,b);close(b['expected_cost'],expected_base,name+' B1');close(c['expected_cost'],expected_coop,name+' coop');close(c['replay']['expected_transfer_by_sku']['rice'],transfer,name+' transfer');check(c['replay']['violations']==0,'replay');return c

def main():
    c=case('delayed_eligible_transfer',fixture(),60.5,6.5,6);check(all(r['day']==1 and r['arrival']==2 and r['batch_id']=='A_long' for r in c['replay']['transfer_rows']),'batch/arrival');a,b=c['replay']['scenarios'][0]['firm'];close(a['net_compensation_received'],6,'donor compensated');close(b['net_compensation_received'],-6,'recipient pays');
    case('no_same_day_delivery',fixture(recipient_day=1),60.5,60.5,0)
    case('protected_reserve',fixture(long=8),60.5,33.5,3)
    case('expired_or_short_life_excluded',fixture(old=12,long=0),65.5,65.5,0)
    case('financial_participation_cap_zero',fixture(settle=0),60.5,60.5,0)
    case('permission_disabled',fixture(authorized=False),60.5,60.5,0)
    close(cvar([(1,.95),(11,.05)],.9),6,'weighted CVaR fractional tail');check(minimal_settlement({'A':6,'B':-60},{'A':100,'B':100})=={'A':6,'B':-6},'minimal settlement');print('PASS: 6 integrated hand-derived cases + 2 independent risk/settlement checks')
if __name__=='__main__':main()
