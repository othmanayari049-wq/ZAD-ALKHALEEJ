"""Development-only sensitivity. Never tune on evaluation paths."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,csv,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'g4'))
from controller import Data,Planner,OPTIONS,run,num
from development import compare
class Horizon(Planner):
    def __init__(self,d,look):super().__init__(d);self.look=look
    def solve(self,S,options=OPTIONS,look=14,reference=None):return super().solve(S,options,self.look,reference)
def main():
    d0=Data(ROOT/'data/g1');paths=[p for p in d0.paths('planning') if p['meta']['id'] in ('P01','P04','P12')];out=[]
    for label,look,reserve in [('look7',7,1),('look21',21,1),('reserve_half',14,.5),('reserve_double',14,2)]:
        d=copy.deepcopy(d0)
        for it in d.it.values():it['donor_reserve_native']=num(it,'donor_reserve_native')*reserve
        P=Horizon(d,look)
        for path in paths:
            sid=path['meta']['id'];row={'variant':label,'scenario':sid,'look':look,'reserve_multiplier':reserve}
            try:
                _,_,a=run(d,P,path,OPTIONS[:2],False);_,_,b=run(d,P,path,OPTIONS,True);c=compare(a,b,d,{})
                row.update(base_cost=a['cost'],guarded_cost=b['cost'],cost_saving=a['cost']-b['cost'],base_ebci=a['mean_daily_ebci'],guarded_ebci=b['mean_daily_ebci'],ebci_gain=b['mean_daily_ebci']-a['mean_daily_ebci'],base_shortage=a['normalized_shortage_pct'],guarded_shortage=b['normalized_shortage_pct'],fallback=a['fallback']+b['fallback'],financial=c['ex_post_financial_feasible'],service=c['horizon_company_sku_no_worse'],error='')
            except Exception as e:row['error']=repr(e)
            out.append(row);print(row,flush=True)
            (ROOT/'g5/sensitivity.json').write_text(json.dumps(out,indent=2)+'\n')
    keys=list(dict.fromkeys(k for r in out for k in r));f=(ROOT/'g5/sensitivity.csv').open('w',newline='');w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(out);f.close()
if __name__=='__main__':main()
