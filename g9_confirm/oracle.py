"""Perfect-information independent planning on the original 400 paths (G2 model, one path = one tree)."""
from common import *
import io,contextlib,baseline
def go(path):
    d=Data(ROOT/'data/g1');p=copy.deepcopy(path);p['meta']['probability']=1.
    with contextlib.redirect_stdout(io.StringIO()):r,_=baseline.run(d,[p],20)
    return dict(id=path['meta']['id'],family=path['meta']['family'],cost=r['expected_modeled_cost'],lb=r['expected_cost_lower_bound'],ebci=r['expected_mean_daily_ebci_pct'],optimal=r['all_solver_optimal_status'],cash=r['expected_cash'],
       short=100*sum(1-z for z in [])/15)
if __name__=='__main__':
    P=ev.load();lim=int(sys.argv[1]) if len(sys.argv)>1 else 400
    with ProcessPoolExecutor(2) as e:res=list(e.map(go,P[:lim],chunksize=4))
    (HERE/'oracle.json').write_text(json.dumps(res));print(len(res),sum(r['optimal'] for r in res),sum(r['cost'] for r in res)/len(res))
