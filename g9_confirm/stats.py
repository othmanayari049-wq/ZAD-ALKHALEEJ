from common import *
import numpy as np
from analyze import cvar
from development import compare
KS=['cost','cash','mean_daily_ebci','normalized_shortage_pct'];B=10000
def load_mpc(folder):
    out={}
    for f in sorted(Path(folder).glob('*.json.gz')):
        s=json.load(gzip.open(f,'rt'))['summary'];assert not s['errors'];out[s['meta']['id']]=s
    return out
def test(a,b,ids):
    r={}
    for k in KS+['cvar90','cvar95']:
        if k.startswith('cvar'):
            al=.9 if k=='cvar90' else .95;x,y=a['normalized_shortage_pct'],b['normalized_shortage_pct'];m=float(cvar(y,al)-cvar(x,al));bs=cvar(y[ids],al)-cvar(x[ids],al)
        else:
            d=b[k]-a[k];m=float(d.mean());bs=d[ids].mean(1)
        p=min(1,2*min((np.sum(bs<=0)+1)/(B+1),(np.sum(bs>=0)+1)/(B+1)));r[k]=dict(diff=m,lo=float(np.quantile(bs,.025)),hi=float(np.quantile(bs,.975)),p=float(p))
    order=sorted([k for k in r if k!='cvar95'],key=lambda k:r[k]['p']);run_=0
    for j,k in enumerate(order):run_=max(run_,min(1,(5-j)*r[k]['p']));r[k]['holm']=run_
    r['wins']={k:[int((b[k]-a[k]<-2e-4).sum()),int((b[k]-a[k]>2e-4).sum())] for k in KS};return r
def main():
    RS=json.loads((HERE/'rule_share.json').read_text());O={r['id']:r for r in json.loads((HERE/'oracle.json').read_text())};out={}
    for nm,folder,seed in [('original',ROOT/'g5/results',541026),('confirm',HERE/'confirm',20261225)]:
        M=load_mpc(folder);ids_=list(M);n=len(ids_);fam=np.array([M[i]['meta']['family'] for i in ids_]);R={x['no']['id']:x for x in RS[nm]};assert set(R)==set(ids_)
        A={('mpc','no'):[M[i]['policies']['no_share'] for i in ids_],('mpc','phys'):[M[i]['policies']['cooperative'] for i in ids_],('mpc','yes'):[M[i]['policies']['guarded'] for i in ids_],('rule','no'):[R[i]['no'] for i in ids_],('rule','yes'):[R[i]['yes'] for i in ids_]}
        V={k:{m:np.array([r[m] for r in v]) for m in KS} for k,v in A.items()};ids=np.random.default_rng(seed).integers(0,n,(B,n));o=dict(n=n,families={f:int((fam==f).sum()) for f in sorted(set(fam))})
        o['levels']={'_'.join(k):{**{m:float(x.mean()) for m,x in v.items()},'cvar90':float(cvar(v['normalized_shortage_pct'])),'cvar95':float(cvar(v['normalized_shortage_pct'],.95)),'zero_day':int(sum(r['worst_daily_ebci']<=1e-8 for r in A[k]))} for k,v in V.items()}
        o['mpc_share']=test(V['mpc','no'],V['mpc','yes'],ids);o['rule_share']=test(V['rule','no'],V['rule','yes'],ids);o['ordering']=test(V['mpc','no'],V['rule','no'],ids);o['rule_vs_guarded']=test(V['mpc','yes'],V['rule','no'],ids);o['rule_share_vs_guarded']=test(V['mpc','yes'],V['rule','yes'],ids)
        # difference in sharing effects between ordering policies
        o['interaction']={m:(lambda d:[float(d.mean()),*[float(z) for z in np.quantile(d[ids].mean(1),[.025,.975])]])((V['rule','yes'][m]-V['rule','no'][m])-(V['mpc','yes'][m]-V['mpc','no'][m])) for m in KS}
        o['family']={}
        for f in ['normal','local_B','temporary','prolonged','demand_surge','market_wide']:
            z=np.where(fam==f)[0];bi=z[np.random.default_rng(7).integers(0,len(z),(B,len(z)))];o['family'][f]=dict(n=len(z))
            for pol in('mpc','rule'):
                o['family'][f][pol]={m:(lambda d:[float(d[z].mean()),*[float(q) for q in np.quantile(d[bi].mean(1),[.025,.975])]])(V[pol,'yes'][m]-V[pol,'no'][m]) for m in KS};o['family'][f][pol+'_level']={m:float(V[pol,'no'][m][z].mean()) for m in KS}
        o['particip']={}
        for pol,cs,pr in [('mpc',[M[i]['policies']['guarded']['comparison'] for i in ids_],('mpc','yes','no')),('rule',[R[i]['yes']['cmp'] for i in ids_],('rule','yes','no'))]:
            fi=np.array([c['ex_post_financial_feasible'] for c in cs]);se=np.array([c['horizon_company_sku_no_worse'] for c in cs]);q=lambda v:[float(100*v.mean()),*[float(100*u) for u in np.quantile(v[ids].mean(1),[.025,.975])]]
            fc={i:float(np.mean([y['firm_cost'][i]-x['firm_cost'][i] for x,y in zip(A[pol,'no'],A[pol,'yes'])])) for i in 'ABC'}
            defi={k:float(np.mean([c['service_deficits'][k]>2e-4 for c in cs])) for k in cs[0]['service_deficits']}
            tot=[sum(c['service_deficits'].values()) for c in cs]
            o['particip'][pol]=dict(fin=q(fi),svc=q(se),both=q(fi&se),firm_cost_change=fc,gross=float(np.mean([sum(max(0,v) for v in c['settlement'].values()) for c in cs if c['settlement'] is not None])),share_paths_worse_by_firm={i:float(np.mean([any(c['service_deficits'][i+'_'+k]>2e-4 for k in('rice','sugar','oil','flour','milk')) for c in cs])) for i in 'ABC'})
        if nm=='original':
            pi=np.array([O[i]['cost'] for i in ids_]);o['pi']=dict(cost=float(pi.mean()),ebci=float(np.mean([O[i]['ebci'] for i in ids_])),optimal=int(sum(O[i]['optimal'] for i in ids_)),min_gap_mpc=float((V['mpc','no']['cost']-pi).min()),min_gap_rule=float((V['rule','no']['cost']-pi).min()))
        out[nm]=o
    (HERE/'stats.json').write_text(json.dumps(out,indent=1));return out
if __name__=='__main__':
    o=main();print(json.dumps({n:{k:v for k,v in o[n].items() if k!='family'} for n in o},indent=0)[:9000])
