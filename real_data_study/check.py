"""Quick check, no raw data needed (about 20 seconds).
1. Recompute the primary contrasts (means, intervals, p-values) from out/per_run.csv.gz and compare with out/main.json.
2. Fill the paper's numbers again from out/ and compare with paper/main.tex."""
import json,os,re,subprocess,sys
import numpy as np,pandas as pd
W=os.path.dirname(os.path.abspath(__file__));d=pd.read_csv(W+'/out/per_run.csv.gz');M=json.load(open(W+'/out/main.json'))['contrasts'];bad=0;P=[]
C={'ordering':('buffer','plan'),'sharing, no safety stock':('plan+share','plan'),'sharing, tuned safety stock':('buffer+share','buffer'),'re-optimised design':('joint','buffer')}
for e in 'NLC':
    q={k:g.reset_index(drop=True) for k,g in d[d.environment==e].groupby('policy')}
    for n,(a,b) in C.items():
        x=(q[a].cost-q[b].cost).to_numpy();i=pd.factorize(q[a].item)[0];c=pd.factorize(q[a].country)[0];I,K=i.max()+1,c.max()+1;S=np.zeros((I,K));N=np.zeros((I,K));np.add.at(S,(i,c),x);np.add.at(N,(i,c),1);g=np.random.default_rng(5);R=np.empty(10000)
        for t in range(10000):w=np.bincount(g.integers(I,size=I),minlength=I);v=np.bincount(g.integers(K,size=K),minlength=K);R[t]=w@S@v/(w@N@v)
        r=[x.mean(),*np.percentile(R,[2.5,97.5])];ok=np.allclose(r,M[f'{e}|{n}']['cost'],atol=1e-6);bad+=not ok;P.append((f'{e}|{n}',min(1,2*min((1+(R<=0).sum())/10001,(1+(R>=0).sum())/10001))));print('ok ' if ok else 'BAD',e,n.ljust(30),'%+.2f [%.2f, %.2f]'%tuple(r))
m=0
for j,(k,p) in enumerate(sorted(P,key=lambda z:z[1])):
    m=max(m,(len(P)-j)*p);ok=abs(min(1,m)-M[k]['p_holm'])<1e-9;bad+=not ok
print('p-values checked');t=open(W+'/paper/main.tex').read();subprocess.run([sys.executable,W+'/src/paper.py'],check=True);same=open(W+'/paper/main.tex').read()==t;bad+=not same
print('numbers in the paper match the result files' if same else 'BAD: paper and results differ');v=pd.read_csv(W+'/out/revision.csv')
assert len(v)==15 and (v.lower<=v.saving).all() and (v.saving<=v.upper).all()
assert np.allclose(v.saving,100*(1-v.sharing/v.alone))
for z in v[v.groups==127].itertuples():
    assert f'{z.saving:.1f} [{z.lower:.1f}, {z.upper:.1f}]' in t
for n,f,count,p,lo,hi in json.load(open(W+'/out/revision_customs.json')):
    assert np.isclose(count/n,p) and f'{count}/{n}' in t
print('Revision table and customs counts checked')
sys.exit(bad>0)
