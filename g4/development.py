"""Full development suite. Does not load G1 evaluation directory."""
import json,csv
from controller import *
POLICIES={'no_share':(OPTIONS[:2],False),'cooperative':(OPTIONS,False),'guarded':(OPTIONS,True)}
def compare(a,b,d,over):
    delta={i:b['firm_cost'][i]-a['firm_cost'][i] for i in d.f};caps={i:0 if over.get('zero_cash') else num(d.f[i],'settlementCap') for i in d.f}
    try:settlement=minimal_settlement(delta,caps);financial=True
    except AssertionError:settlement=None;financial=False
    deficits={k:max(0,q-b['fulfilled'][k]) for k,q in a['fulfilled'].items()}
    return dict(cost_saving=a['cost']-b['cost'],ex_post_financial_feasible=financial,settlement=settlement,horizon_company_sku_no_worse=all(v<=TOL for v in deficits.values()),service_deficits=deficits)
def main():
    d=Data(ROOT/'data/g1');P=Planner(d);out=ROOT/'g4/results';out.mkdir(exist_ok=True);r={};paths=d.paths('planning')+d.paths('stress')
    for path in paths:
        sid=path['meta']['id'];r[sid]={'probability':path['meta']['probability']}
        for n,(opts,guard) in POLICIES.items():
            S,_,v=run(d,P,path,opts,guard);r[sid][n]=v;(out/f'{sid}_{n}_daily.json').write_text(json.dumps(S.audit));print(sid,n,round(v['cost'],2),round(v['mean_daily_ebci'],3),v['fallback'],flush=True)
            if n!='no_share':v['comparison']=compare(r[sid]['no_share'],v,d,path['meta'].get('overrides',{}))
        (out/'full_development.json').write_text(json.dumps(r,indent=2))
    with (out/'development_comparison.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['scenario','probability','policy','cost_QAR','cash_QAR','mean_daily_EBCI_pct','normalized_shortage_pct','fallback_days','realized_financial_feasible','realized_all_SKU_service_no_worse','cost_saving_QAR'])
        for sid,p in r.items():
            for n in POLICIES:
                v=p[n];c=v.get('comparison',{});w.writerow([sid,p['probability'],n,v['cost'],v['cash'],v['mean_daily_ebci'],v['normalized_shortage_pct'],v['fallback'],c.get('ex_post_financial_feasible'),c.get('horizon_company_sku_no_worse'),c.get('cost_saving')])
if __name__=='__main__':main()
