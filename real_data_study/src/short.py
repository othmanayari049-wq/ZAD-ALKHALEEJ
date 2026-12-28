"""Main result without short disruptions, where false alarms of the detection rule are most likely. Exploratory."""
import os,json,pandas as pd
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));r=pd.read_csv(W+'/out/per_run.csv.gz');d=pd.read_csv(W+'/data/disruptions_named.csv');d['disruption']=d.port_id+'@'+d.start;r=r.merge(d[['disruption','weeks']],on='disruption');O={}
for mn in(5,8):
    O[str(mn)]={'n':int(r[r.weeks>=mn].disruption.nunique())}
    for e in 'LC':x=r[(r.weeks>=mn)&(r.environment==e)];a,b=[float(x[x.policy==p].cost.mean()) for p in('buffer','buffer+share')];O[str(mn)][e]=[a,b,100*(b/a-1)]
json.dump(O,open(W+'/out/short.json','w'),indent=1);print(O)
