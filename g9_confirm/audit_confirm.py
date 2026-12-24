from common import *
from rule import act
import independent_audit as ia
R=json.loads((HERE/'rule.json').read_text())['selected'];prm=(R['theta'],R['phi'],R['alt'],R['tau'])
def go(p):
    v=json.load(gzip.open(HERE/f"confirm/{p['meta']['id']}.json.gz",'rt'));n=sum(ia.audit(p,l,v['summary']['policies'][k],k) for k,l in v['logs'].items())
    d=Data(ROOT/'data/g1');P=Planner(d);S=State(d,{})
    for row in p['days']:S.observe(row);S.execute(act(S,d,*prm),P)
    return n,ia.audit(p,json.loads(json.dumps(S.audit)),report(S),'no_share'),sum(v['summary']['policies'][k]['fallback'] for k in v['logs'])
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:r=list(e.map(go,sample(1000,20261224,'C'),chunksize=20))
    print('MPC days',sum(x[0] for x in r),'rule days',sum(x[1] for x in r),'fallbacks',sum(x[2] for x in r))
