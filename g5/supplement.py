"""Independent settlement feasibility, guard ablation and scenario-paired intervals."""
import gzip,json,random,csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'g5/results';FIG=ROOT/'g5/figures'
summary=json.loads((OUT/'summary.json').read_text());allr={}
for f in sorted(OUT.glob('E*.json.gz')):
    r=json.load(gzip.open(f,'rt'))['summary'];allr[r['meta']['id']]=r
order=[f'E{i:03}' for i in range(1,401)];random.Random(712026).shuffle(order);selected=order[:summary['fixed_prefix_attempted']] if summary['incomplete'] else sorted(allr);good=[allr[k] for k in selected if not allr[k]['errors'] and len(allr[k]['policies'])==3];assert len(good)==summary['complete_paired'];n=len(good)
rng=np.random.default_rng(541026);ix=rng.integers(0,n,size=(10000,n));caps={r['id']:float(r['settlementCap']) for r in csv.DictReader((ROOT/'data/g1/companies.csv').open())};errors=[];checks=0
for r in good:
    a=r['policies']['no_share']
    for p in ['cooperative','guarded']:
        b=r['policies'][p];delta={i:b['firm_cost'][i]-a['firm_cost'][i] for i in caps};lo={i:max(-caps[i],delta[i]) for i in caps};feas=all(lo[i]<=caps[i]+2e-4 for i in caps) and sum(lo.values())<=2e-4;c=b['comparison'];checks+=1
        if feas!=c['ex_post_financial_feasible']:errors.append([r['meta']['id'],p,'feasibility discrepancy',delta])
        if c['settlement'] is not None:
            z=c['settlement']
            if not (abs(sum(z.values()))<2e-4 and all(abs(z[i])<=caps[i]+2e-4 and delta[i]<=z[i]+2e-4 for i in caps)):errors.append([r['meta']['id'],p,'invalid settlement',z])

def boot(x):return [float(z) for z in np.quantile(np.asarray(x)[ix].mean(1),[.025,.975])]
def value(p,k):return np.array([r['policies'][p][k] for r in good])
abl={}
for k in ['cost','cash','mean_daily_ebci','normalized_shortage_pct']:
    d=value('guarded',k)-value('cooperative',k);abl[k]=dict(mean=float(d.mean()),ci95=boot(d),changed_paths=int((abs(d)>2e-4).sum()))
props={}
for p in ['cooperative','guarded']:
    comps=[r['policies'][p]['comparison'] for r in good];props[p]={}
    for k in ['ex_post_financial_feasible','horizon_company_sku_no_worse']:
        v=np.array([c[k] for c in comps],float);props[p][k]=dict(rate_pct=float(v.mean()*100),ci95_pct=[x*100 for x in boot(v)])
    v=np.array([c['ex_post_financial_feasible'] and c['horizon_company_sku_no_worse'] for c in comps],float);props[p]['both']=dict(rate_pct=float(v.mean()*100),ci95_pct=[x*100 for x in boot(v)])
report=dict(n=n,settlement_checks=checks,settlement_errors=errors,guard_minus_physical_ablation=abl,protection_rates=props);(OUT/'supplement.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
# Two primary endpoints, separate physical units; error bars are paired bootstrap intervals.
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'})
fig,axes=plt.subplots(1,2,figsize=(9,3.5))
for ax,k,label in zip(axes,['cost','mean_daily_ebci'],['Economic cost difference (QAR)','Daily EBCI difference (pp)']):
    for j,p in enumerate(['cooperative','guarded']):
        d=summary['paired'][p][k];m=d['difference'];lo,hi=d['ci95'];ax.errorbar(m,j,xerr=[[m-lo],[hi-m]],fmt='o',capsize=4,color=['#947746','#75263d'][j],markersize=7)
    ax.axvline(0,color='#666',ls='--',lw=1);ax.set_yticks([0,1],['Physical','Guarded']);ax.set_xlabel(label);ax.set_ylim(-.6,1.6);ax.grid(axis='x',alpha=.15)
fig.suptitle('Paired policy effects vs no sharing (95% bootstrap intervals)',fontweight='bold');fig.text(.5,.01,f'Synthetic evaluation | n={n}/400'+(' | partial sample' if summary['incomplete'] else ''),ha='center',fontsize=9);fig.tight_layout(rect=[0,.055,1,.9]);fig.savefig(FIG/'paired_confidence_intervals.png',dpi=300,bbox_inches='tight');fig.savefig(FIG/'paired_confidence_intervals.svg',bbox_inches='tight');plt.close(fig)
# Sensitivity is development only; signed savings (positive is favorable).
s=json.loads((ROOT/'g5/sensitivity.json').read_text());variants=['look7','look21','reserve_half','reserve_double'];labels=['7-day horizon','21-day horizon','Half reserve','Double reserve'];fig,axes=plt.subplots(1,2,figsize=(9.5,4.3));x=np.arange(4);w=.23
for j,sid in enumerate(['P01','P04','P12']):
    rows=[next(r for r in s if r['variant']==v and r['scenario']==sid) for v in variants]
    for ax,k in zip(axes,['cost_saving','ebci_gain']):ax.bar(x+(j-1)*w,[r[k] for r in rows],w,label=sid,color=['#52677a','#b7a17d','#75263d'][j])
for ax,label in zip(axes,['Economic savings (QAR)','EBCI gain (pp)']):ax.axhline(0,color='#666',lw=1);ax.set_xticks(x,labels,rotation=25,ha='right');ax.set_ylabel(label);ax.grid(axis='y',alpha=.12)
axes[1].legend(frameon=False);fig.suptitle('Development-only sensitivity: matched policies',fontweight='bold');fig.tight_layout();fig.savefig(FIG/'sensitivity.png',dpi=300,bbox_inches='tight');fig.savefig(FIG/'sensitivity.svg',bbox_inches='tight');plt.close(fig)
