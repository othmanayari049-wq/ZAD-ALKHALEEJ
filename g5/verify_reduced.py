"""Independent arithmetic enumeration of reduced integer fixtures; no G2/G3 imports."""
import itertools,json
from pathlib import Path
cases=[('eligible',2,15,5,100,2,True,6.5),('same_day',2,15,5,100,1,True,60.5),('reserve',2,8,5,100,2,True,33.5),('short_life',12,0,5,100,2,True,65.5),('zero_settlement',2,15,5,0,2,True,60.5),('disabled_right',2,15,5,100,2,False,60.5)]
rows=[]
for name,old,long,reserve,cap,day,right,target in cases:
    feasible=[]
    for x,q,b in itertools.product(range(7),range(7),range(cap+1)):
        if x>min(long,max(0,long-reserve)) or (x and (not right or day!=2)) or q>x or b<x or b>10*q:continue
        feasible.append((.5*max(old-1,0)+x+10*(6-q),x,q,b))
    val,x,q,b=min(feasible);assert abs(val-target)<1e-9;rows.append(dict(case=name,cost=val,transfer=x,fulfilled=q,settlement=b));print(name,val,x,q,b)
# Fractional tail: exact breakpoints in eta.
cvar=min(eta+(.95*max(1-eta,0)+.05*max(11-eta,0))/.1 for eta in (1,11));assert abs(cvar-6)<1e-9;print('CVaR',cvar)
(Path(__file__).parent/'reduced_verification.json').write_text(json.dumps(dict(status='PASS',method='Independent integer enumeration of reduced integer cases; not MATLAB execution',cases=rows,cvar=cvar),indent=2)+'\n')
