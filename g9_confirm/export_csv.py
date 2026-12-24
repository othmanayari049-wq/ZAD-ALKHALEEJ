"""One flat table with every scenario x policy outcome, so results can be checked without a solver."""
from common import *
import csv
from stats import load_mpc
RS=json.loads((HERE/'rule_share.json').read_text());rows=[]
for nm,folder in(('original',ROOT/'g5/results'),('fresh',HERE/'confirm')):
    M=load_mpc(folder);R={x['no']['id']:x for x in RS['original' if nm=='original' else 'confirm']}
    for i,s in M.items():
        P=s['policies']
        for o,sh,r,c in(('MPC','none',P['no_share'],None),('MPC','physical',P['cooperative'],P['cooperative']['comparison']),('MPC','guarded',P['guarded'],P['guarded']['comparison']),('rule','none',R[i]['no'],None),('rule','threshold',R[i]['yes'],R[i]['yes']['cmp'])):
            rows.append(dict(sample=nm,scenario=i,family=s['meta']['family'],ordering=o,sharing=sh,cost_qar=repr(r['cost']),cash_qar=repr(r['cash']),ebci_pct=repr(r['mean_daily_ebci']),shortage_pct=repr(float(r['normalized_shortage_pct'])),cost_A=repr(r['firm_cost']['A']),cost_B=repr(r['firm_cost']['B']),cost_C=repr(r['firm_cost']['C']),payment_feasible='' if c is None else int(c['ex_post_financial_feasible']),no_pair_worse='' if c is None else int(c['horizon_company_sku_no_worse'])))
with open(HERE/'per_scenario.csv','w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
print(len(rows),'rows')
