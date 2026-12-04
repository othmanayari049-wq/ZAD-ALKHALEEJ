"""Regression tests for observation boundary, execution, fallback and portfolio search."""
import copy,json,math
from controller import *
from cgpo import Evaluator,exact,greedy,beam,cgpo

def same(a,b):
    for key in ('orders','transfers'):
        req(set(a[key])==set(b[key]),'different action keys');req(all(abs(a[key][k]-b[key][k])<TOL for k in a[key]),'different actions')
def main():
    d=Data(ROOT/'data/g1');P=Planner(d);paths=d.paths('planning');p=paths[0];q=copy.deepcopy(p);q['meta']['id']='redacted';q['days'][0][-1]='unknown';q['days'][4:]=[list(x) for x in paths[-1]['days'][4:]]
    a,b=State(d),State(d)
    for x,y in zip(p['days'][:4],q['days'][:4]):a,aa=step(a,P,x,OPTIONS,True);b,bb=step(b,P,y,OPTIONS,True);same(aa,bb)
    print('PASS hidden node labels / altered future suffix: identical first four guarded actions')
    # Physical verifier rejects illegal and unfunded procurement before acceptance.
    s=State(d);s.observe(p['days'][0]);bad=dict(orders={('A','R','rice'):1e6},transfers={})
    try:copy.deepcopy(s).execute(bad,P);raise AssertionError('accepted bad order')
    except ValueError:pass
    print('PASS illegal shared quota/individual order rejected')
    bad=dict(orders={},transfers={('B','A','rice'):1e6})
    try:copy.deepcopy(s).execute(bad,P);raise AssertionError('accepted bad transfer')
    except ValueError:pass
    print('PASS illegal dispatch rejected')
    base=P.solve(s,OPTIONS[:2]);guard=P.solve(s,OPTIONS,reference=base);req(guard['projected_protection'] is not None,'guard missing');req(guard['objective']<=base['objective']+TOL,'guard cost');print('PASS same-state forecast protection and settlement')
    class Reject(Planner):
        def solve(self,S,options=OPTIONS,look=LOOK,reference=None):
            if reference is not None:raise RuntimeError('injected cooperative solver failure')
            return super().solve(S,options,look,reference)
    z,act=step(State(d),Reject(d),p['days'][0],OPTIONS,True);req(z.fallback==1 and not act['transfers'],'fallback');same(act,base);print('PASS injected failure uses verified independent fallback')
    # Constructed complementarity example: two individually weak options together beat greedy.
    opts=('a','b','c','d');values={'a':4,'b':0,'c':0,'d':1}
    def f(S):return 100-sum(values[x] for x in S)-(10 if {'b','c'}<=S else 0)
    e=Evaluator(f);x=exact(e,opts,2);g=Evaluator(f);y=greedy(g,opts,2);h=Evaluator(f);z=cgpo(h,opts,2);req(e(x)==h(z)<g(y),'pair synergy');print('PASS illustrative pair synergy: exact/CGPO',e(x),'greedy',g(y))
    # Pure third-order synergy can defeat limited pair expansion. No guarantee claimed.
    opts=('a','b','c','d','e');f=lambda S:100-(20 if {'c','d','e'}<=S else 0)-(3 if 'a' in S else 0)-(2 if 'b' in S else 0)
    e=Evaluator(f);x=exact(e,opts,3);h=Evaluator(f);z=cgpo(h,opts,3);req(e(x)<h(z),'higher order counterexample');print('PASS higher-order counterexample: exact',e(x),'CGPO',h(z))
    print('7/7 G4 checks passed')
if __name__=='__main__':main()
