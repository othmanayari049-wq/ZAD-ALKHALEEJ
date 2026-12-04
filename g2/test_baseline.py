"""Hand-derived regression cases for the actual G2 model and replay."""
from baseline import Data, Tree, solve_firm, replay, check, H

def fixture(demand, old=5, long=0, budget=100, cap=100, price=2, holding=0.1, terminal=0, order_day=1, life=2):
    d=Data.__new__(Data);d.ks=['rice'];d.f={'A':{'cash':budget}};d.p={'rice':{'unit':'kg','life':120,'holding':holding,'shortage':10,'disposal':.5,'slot':100}};d.it={('A','rice'):{'storage_capacity_native':cap,'terminal_stock_target_native':terminal,'terminal_shortfall_penalty_qar_per_unit':5}};d.wh={'A':cap/100};d.batches=[{'batch_id':'old_1','company':'A','sku':'rice','qty':old,'expiry_day':life},{'batch_id':'long_2','company':'A','sku':'rice','qty':long,'expiry_day':100}];d.pre=[];d.suppliers={'R':{'activation':0},'X':{'activation':250},'E':{'activation':180}}
    def obs(r):
        t=r[0];D=r[1];qs={('A','rice'):(D,0)};quotes={(s,'rice'):(100 if s=='R' and t==order_day else 0,price,1) for s in ('R','X','E')};links={('A',s,'rice'):v[0] for (s,k),v in quotes.items()};return qs,quotes,links,links
    d.obs=obs
    def path(id,dem,prob=1.,common=False):return {'meta':{'id':id,'probability':prob},'days':[[t,dem.get(t,0),1000,1000,1000,1000,0,0,0,1000,1000,1000,1000,1000,1000,1000,1000,('COMMON1' if common and t==1 else f'{id}_{t}')] for t in range(1,H+1)]}
    return d,path

def case(name,d,paths,expected,extra=None):
    tr=Tree(d,paths);x,m=solve_firm(d,tr,'A',10);check(m['status']==0,name+' optimal status');_,sc,audit=replay(d,tr,{'A':x},{'A':m});check(abs(m['objective']-expected)<1e-6,f'{name}: expected {expected}, got {m["objective"]}');check(audit['violations']==0,name+' replay');
    if extra:extra(x,sc)
    print(f'PASS {name}: objective {m["objective"]:.6f} QAR')

def main():
    d,p=fixture({1:6,2:5});case('lead time and shortage',d,[p('T1',{1:6,2:5})],20,lambda x,sc:check(abs(x['T1_1','order','R','rice']-5)<1e-6,'order5'))
    d,p=fixture({2:2},old=4,long=2);case('expiry and FEFO',d,[p('T2',{2:2})],2.2,lambda x,sc:check(abs(sc[0]['item']['rice']['waste']-4)<1e-6,'waste4'))
    d,p=fixture({2:8},old=0,budget=6);case('cash budget',d,[p('T3',{2:8})],56,lambda x,sc:check(abs(sc[0]['cash']-6)<1e-6,'cash6'))
    d,p=fixture({},old=0,holding=0);case('nonanticipative first-stage order',d,[p('LOW',{},.5,True),p('HIGH',{2:10},.5,True)],20,lambda x,sc:check(abs(x['COMMON1','order','R','rice']-10)<1e-6,'shared order10'))
    d,p=fixture({},old=0,holding=0,terminal=4,order_day=29);case('terminal soft target',d,[p('T5',{})],8,lambda x,sc:check(abs(sc[0]['item']['rice']['terminal']-4)<1e-6,'terminal4'))
    print('5/5 hand-derived cases passed')
if __name__=='__main__':main()
