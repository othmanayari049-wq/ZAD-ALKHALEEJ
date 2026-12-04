"""CGPO candidate search versus exact enumeration, greedy, beam, same MPC objective."""
import itertools,time,json,copy,argparse
from pathlib import Path
from controller import ROOT,Data,Planner,State,OPTIONS,req
K=3
class Evaluator:
    def __init__(self,objective):self.objective=objective;self.cache={};self.times={}
    def __call__(self,S):
        S=frozenset(S)
        if S not in self.cache:
            t=time.perf_counter();self.cache[S]=float(self.objective(S));self.times[S]=time.perf_counter()-t
        return self.cache[S]
    def best(self):return min(self.cache,key=lambda S:(self.cache[S],len(S),tuple(sorted(S))))

def exact(e,opts=OPTIONS,k=K):
    for j in range(k+1):
        for S in itertools.combinations(opts,j):e(S)
    return e.best()
def greedy(e,opts=OPTIONS,k=K):
    S=frozenset();e(S)
    for _ in range(k):
        children=[S|{i} for i in opts if i not in S]
        if not children:break
        S=min(children,key=lambda a:(e(a),tuple(sorted(a))))
    return e.best()
def beam(e,opts=OPTIONS,k=K,width=2):
    frontier=[frozenset()];e(frontier[0])
    for _ in range(k):
        children={S|{i} for S in frontier for i in opts if i not in S}
        if not children:break
        frontier=sorted(children,key=lambda S:(e(S),tuple(sorted(S))))[:width]
    return e.best()
def cgpo(e,opts=OPTIONS,k=K,width=2):
    # V=-cost, gamma = joint gain - sum of separate gains. Rank by joint gain + 0.5 gamma.
    b=e(());single={i:b-e((i,)) for i in opts}
    if k<2:return e.best()
    pair=[]
    for i,j in itertools.combinations(opts,2):
        S=frozenset((i,j));gain=b-e(S);gamma=gain-single[i]-single[j];pair.append((gain+0.5*gamma,S,gamma))
    frontier=[s for _,s,_ in sorted(pair,key=lambda x:(-x[0],tuple(sorted(x[1]))))[:width]]
    for _ in range(2,k):
        children={S|{i} for S in frontier for i in opts if i not in S}
        if not children:break
        frontier=sorted(children,key=lambda S:(e(S),tuple(sorted(S))))[:width]
    return e.best()
METHODS={'exact':exact,'greedy':greedy,'beam2':beam,'cgpo2':cgpo}

def snapshots(d,p,results):
    paths={x['meta']['id']:x for x in d.paths('planning')}
    for sid,day in [('P01',5),('P04',12),('P04',19),('P12',12),('P12',19)]:
        s=State(d);audit=json.loads((results/f'{sid}_no_share_daily.json').read_text())
        for row,rec in zip(paths[sid]['days'],audit):
            s.observe(row)
            if row[0]==day:yield sid,day,s;break
            s.execute({'orders':{tuple(k.split('/')):v for k,v in rec['orders'].items()},'transfers':{tuple(k.split('/')):v for k,v in rec['transfers'].items()}},p)

def benchmark(out):
    d=Data(ROOT/'data/g1');p=Planner(d);records=[]
    for sid,day,s in snapshots(d,p,out):
        def f(opts):
            a=p.solve(s,tuple(sorted(opts)));q=copy.deepcopy(s);q.execute(a,p);return a['objective']
        optimum=None
        for name,algorithm in METHODS.items():
            e=Evaluator(f);start=time.perf_counter();S=algorithm(e);elapsed=time.perf_counter()-start;val=e(S)
            if name=='exact':optimum=val
            req(val>=optimum-1e-4,'heuristic below exact');rec=dict(scenario=sid,day=day,method=name,portfolio=sorted(S),objective=val,absolute_gap=max(0,val-optimum),relative_gap_pct=max(0,val-optimum)/max(abs(optimum),1)*100,solver_calls=len(e.cache),wall_seconds=elapsed);records.append(rec);print(rec,flush=True)
        (out/'cgpo_benchmark.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,default=ROOT/'g4/results');benchmark(a.parse_args().out)
