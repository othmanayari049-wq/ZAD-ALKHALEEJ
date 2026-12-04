"""Fixed analysis protocol. 10,000 scenario-paired percentile bootstrap resamples."""
import gzip,json,csv,random,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'g5/results';FIG=ROOT/'g5/figures';FIG.mkdir(exist_ok=True)
NAMES=['no_share','cooperative','guarded']; LABEL=['No sharing','Physical sharing','Guarded sharing']; COLORS=['#52677a','#b7a17d','#75263d']; METRICS=['cost','cash','mean_daily_ebci','normalized_shortage_pct']; SKU={'rice':'kg','sugar':'kg','oil':'L','flour':'kg','milk':'L'}
def csvwrite(name,rows):
    if not rows:return
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def cvar(a,alpha=.9):
    a=np.sort(np.asarray(a),axis=-1)[...,::-1];n=a.shape[-1];m=(1-alpha)*n;k=int(np.floor(m+1e-10));frac=max(0,m-k);return (a[...,:k].sum(axis=-1)+(frac*a[...,k] if frac>1e-10 else 0))/m

def main():
    allrows=[json.load(gzip.open(p,'rt'))['summary'] for p in sorted(OUT.glob('E*.json.gz'))];byid={r['meta']['id']:r for r in allrows};order=[f'E{i:03}' for i in range(1,401)];random.Random(712026).shuffle(order)
    prefix=[]
    for k in order:
        if k not in byid:break
        prefix.append(byid[k])
    # If incomplete, fixed shuffled prefix avoids preferentially reporting faster-to-solve cases.
    selected=allrows if len(allrows)==400 else prefix
    good=[r for r in selected if not r['errors'] and all(n in r['policies'] for n in NAMES)]
    n=len(good);assert n>0,'no paired complete records';rng=np.random.default_rng(541026);ids=rng.integers(0,n,size=(10000,n));summary={'attempted_records':len(allrows),'fixed_prefix_attempted':len(selected),'complete_paired':n,'target':400,'failed_ids':[{'id':r['meta']['id'],'errors':r['errors']} for r in allrows if r['errors']],'incomplete':len(allrows)!=400 or n!=400,'bootstrap_seed':541026,'bootstrap_resamples':10000,'interval':'paired percentile, 95%; conditional on assumed synthetic scenario distribution, not real-world uncertainty','policies':{},'paired':{},'family':[],'commodities':[],'firm':[],'protection':{}}
    def interval(x):return [float(z) for z in np.quantile(x,[.025,.975])]
    def arr(p,k):return np.array([r['policies'][p][k] for r in good],float)
    for p in NAMES:
        summary['policies'][p]={k:float(arr(p,k).mean()) for k in METRICS};summary['policies'][p].update(cvar90=float(cvar(arr(p,'normalized_shortage_pct'))),cvar95=float(cvar(arr(p,'normalized_shortage_pct'),.95)),fallback_days=int(arr(p,'fallback').sum()),replayed_days=int(arr(p,'replayed_days').sum()),projected_guard_records=int(arr(p,'projected_guard_records').sum()),zero_worst_day=int((arr(p,'worst_daily_ebci')<=1e-8).sum()))
    for p in NAMES[1:]:
        pair={}
        for k in METRICS:
            a,b=arr('no_share',k),arr(p,k);delta=b-a;pair[k]={'difference':float(delta.mean()),'ci95':interval(delta[ids].mean(1)),'relative_pct':float(delta.mean()/a.mean()*100) if a.mean()!=0 else None,'n_positive':int((delta>2e-4).sum()),'n_negative':int((delta< -2e-4).sum()),'n_tied':int((abs(delta)<=2e-4).sum())}
        a,b=arr('no_share','normalized_shortage_pct'),arr(p,'normalized_shortage_pct');pair['cvar90']={'difference':float(cvar(b)-cvar(a)),'ci95':interval(cvar(b[ids])-cvar(a[ids]))};summary['paired'][p]=pair
        comparisons=[r['policies'][p]['comparison'] for r in good];summary['protection'][p]={'financial_feasible':sum(c['ex_post_financial_feasible'] for c in comparisons),'all_firm_sku_service_protected':sum(c['horizon_company_sku_no_worse'] for c in comparisons),'joint_protected':sum(c['ex_post_financial_feasible'] and c['horizon_company_sku_no_worse'] for c in comparisons),'expected_gross_settlement_conditional':float(np.mean([sum(max(0,v) for v in c['settlement'].values()) for c in comparisons if c['settlement'] is not None])) if any(c['settlement'] is not None for c in comparisons) else None,'max_absolute_settlement':max((abs(v) for c in comparisons if c['settlement'] is not None for v in c['settlement'].values()),default=0.)}
    for family in sorted({r['meta']['family'] for r in good}):
        g=[r for r in good if r['meta']['family']==family]
        for p in NAMES:summary['family'].append(dict(family=family,n=len(g),policy=p,**{k:float(np.mean([r['policies'][p][k] for r in g])) for k in METRICS}))
    for p in NAMES:
        for k,u in SKU.items():
            ds=np.array([sum(v for key,v in r['policies'][p]['demand'].items() if key.endswith('_'+k)) for r in good]);qs=np.array([sum(v for key,v in r['policies'][p]['fulfilled'].items() if key.endswith('_'+k)) for r in good]);short=ds-qs
            summary['commodities'].append(dict(policy=p,sku=k,unit=u,mean_demand=float(ds.mean()),mean_fulfilled=float(qs.mean()),mean_shortage=float(short.mean()),fulfillment_pct=float(qs.sum()/ds.sum()*100),mean_transfer=float(np.mean([r['policies'][p]['transfer'][k] for r in good])),mean_expiry=float(np.mean([r['policies'][p]['waste'][k] for r in good])),mean_terminal=float(np.mean([r['policies'][p]['terminal'][k] for r in good]))))
        for i in 'ABC':
            vals=[r['policies'][p] for r in good];summary['firm'].append(dict(policy=p,company=i,mean_cost=float(np.mean([r['firm_cost'][i] for r in vals])),mean_normalized_shortage_pct=float(np.mean([100*np.mean([1-r['fulfilled'][i+'_'+k]/r['demand'][i+'_'+k] for k in SKU]) for r in vals])),service_no_worse=(None if p=='no_share' else sum(all(r['comparison']['service_deficits'][i+'_'+k]<=2e-4 for k in SKU) for r in vals))))
    rows=[]
    for r in allrows:
        for p,v in r['policies'].items():rows.append(dict(id=r['meta']['id'],family=r['meta']['family'],included_in_paired=r in good,policy=p,**{k:v[k] for k in METRICS},fallback=v['fallback'],replayed_days=v['replayed_days'],financial_feasible=v.get('comparison',{}).get('ex_post_financial_feasible'),all_service_protected=v.get('comparison',{}).get('horizon_company_sku_no_worse')))
    csvwrite('paired_scenarios.csv',rows)
    for key in ['family','commodities','firm']:csvwrite(key+'.csv',summary[key])
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.dpi':300,'font.family':'DejaVu Sans'})
    sub=f'Synthetic held-out scenarios | paired n={n} of 400'+(' (partial)' if summary['incomplete'] else '')
    def save(fig,name):fig.tight_layout();fig.savefig(FIG/(name+'.png'),bbox_inches='tight');fig.savefig(FIG/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    for key,title,unit in [('cost','Modeled economic cost','QAR'),('mean_daily_ebci','Daily basket continuity','percentage points'),('cash','Cash expenditure','QAR'),('normalized_shortage_pct','Horizon normalized shortage','percentage points')]:
        fig,ax=plt.subplots(figsize=(7.4,3.8));d=summary['paired']['guarded'][key];delta=arr('guarded',key)-arr('no_share',key);ax.hist(delta,bins=25,color=COLORS[2],alpha=.83,edgecolor='white');ax.axvline(0,color='#222',ls='--',lw=1);ax.axvline(d['difference'],color='#bd8e35',lw=2,label='Mean paired difference');ax.set(xlabel=f'Guarded minus no-sharing ({unit})',ylabel='Scenario count',title=title);ax.legend(frameon=False);fig.text(.5,.005,sub,ha='center',fontsize=8);save(fig,key+'_paired')
    fig,ax=plt.subplots(figsize=(7.4,4.2));x=np.arange(5);w=.24
    for j,p in enumerate(NAMES):ax.bar(x+(j-1)*w,[r['fulfillment_pct'] for r in summary['commodities'] if r['policy']==p],w,label=LABEL[j],color=COLORS[j])
    ax.set_xticks(x,list(SKU));ax.set_ylabel('Expected fulfillment (%)');ax.set_ylim(0,100);ax.legend(frameon=False,ncol=3,loc='lower center');ax.set_title('Commodity-level fulfillment');fig.text(.5,.005,sub,ha='center',fontsize=8);save(fig,'commodity_fulfillment')
    fig,ax=plt.subplots(figsize=(7.4,4));
    for j,p in enumerate(NAMES):z=np.sort(arr(p,'normalized_shortage_pct'));ax.step(z,np.arange(1,n+1)/n,where='post',label=LABEL[j],color=COLORS[j]);ax.set(xlabel='Normalized shortage (%)',ylabel='Empirical cumulative probability',title='Distribution of horizon shortage');ax.legend(frameon=False)
    fig.text(.5,.005,sub,ha='center',fontsize=8);save(fig,'shortage_ecdf')
    print(json.dumps({k:summary[k] for k in ['attempted_records','fixed_prefix_attempted','complete_paired','policies','paired','protection']},indent=2))
if __name__=='__main__':main()
