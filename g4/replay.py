"""Re-read saved action logs and verify physical execution without invoking the solver."""
import json,math
from controller import *
from development import POLICIES

def main():
    d=Data(ROOT/'data/g1');P=Planner(d);out=ROOT/'g4/results';report_saved=json.loads((out/'full_development.json').read_text());n=0;protection=0;max_error=0.
    for path in d.paths('planning')+d.paths('stress'):
        sid=path['meta']['id']
        for policy in POLICIES:
            log=json.loads((out/f'{sid}_{policy}_daily.json').read_text());s=State(d,path['meta'].get('overrides'));req(len(log)==H,'missing days')
            for row,rec in zip(path['days'],log):
                s.observe(row);a={name:{tuple(k.split('/')):v for k,v in rec[name].items()} for name in ('orders','transfers')};req(policy!='no_share' or not a['transfers'],'no-sharing violation');s.execute(a,P)
                for name in ('cash','stock','served','demand'):
                    actual=s.audit[-1][name];req(set(actual)==set(rec[name]),'replay keys');err=max((abs(actual[k]-rec[name][k]) for k in actual),default=0.);max_error=max(max_error,err);req(err<TOL,'persisted replay mismatch')
                g=rec.get('projected_protection')
                if g:
                    req(g['max_service_deficit']<TOL,'projected service');req(abs(sum(g['settlement'].values()))<TOL,'zero sum');req(all(g['projected_cost'][i]-g['settlement'][i]<=g['reference_cost'][i]+TOL for i in d.f),'projected individual cost');protection+=1
                n+=1
            actual=report(s);saved=report_saved[sid][policy]
            for k in ('cost','cash','mean_daily_ebci','normalized_shortage_pct'):req(abs(actual[k]-saved[k])<TOL,'aggregate replay '+k)
    v=dict(status='PASS',network_days=n,company_days=n*len(d.f),projected_guard_records=protection,max_logged_value_error=max_error,holdout_read=False)
    (out/'replay_report.json').write_text(json.dumps(v,indent=2)+'\n');print(v)
if __name__=='__main__':main()
