"""Recompute the paper's main tables from g9_confirm/per_scenario.csv and check them against main.tex.
Needs only NumPy (no solver). Run from anywhere: python earlier_version/paper/check_paper.py"""
import csv,re,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
rows=list(csv.DictReader((ROOT/'g9_confirm/per_scenario.csv').open()))
tex=(HERE/'main.tex').read_text(encoding='utf8').replace('$-$','-').replace('$+$','+').replace('\\%','%')
def col(s,o,h,k):return np.array([float(r[k]) for r in rows if (r['sample'],r['ordering'],r['sharing'])==(s,o,h)])
def cvar(a,al=.9):
    a=np.sort(a,axis=-1)[...,::-1];n=a.shape[-1];return a[...,:round((1-al)*n)].mean(-1)
bad=[];n=0
def need(s,what):
    global n;n+=1
    if s not in tex:bad.append((what,s))
K=[('cost_qar',0),('cash_qar',0),('ebci_pct',2),('shortage_pct',2)];ids=np.random.default_rng(20261225).integers(0,1000,(10000,1000))
print('Fresh sample, n = 1,000');print(f"{'ordering':9}{'sharing':11}{'cost':>10}{'cash':>10}{'EBCI':>8}{'short':>7}{'CVaR90':>8}")
for o,h in(('MPC','none'),('MPC','physical'),('MPC','guarded'),('rule','none'),('rule','threshold')):
    v=[col('fresh',o,h,k).mean() for k,_ in K];c=cvar(col('fresh',o,h,'shortage_pct'));t=[f'{v[0]:,.0f}',f'{v[1]:,.0f}',f'{v[2]:.2f}',f'{v[3]:.2f}',f'{c:.2f}'];[need(x,f'Table 4 {o}/{h}') for x in t]
    print(f'{o:9}{h:11}{t[0]:>10}{t[1]:>10}{t[2]:>8}{t[3]:>7}{t[4]:>8}')
for o,h in(('MPC','guarded'),('rule','threshold')):
    for k,d in K+[('cvar',2)]:
        if k=='cvar':a,b=(col('fresh',o,x,'shortage_pct') for x in('none',h));m=cvar(b)-cvar(a);bs=cvar(b[ids])-cvar(a[ids])
        else:z=col('fresh',o,h,k)-col('fresh',o,'none',k);m=z.mean();bs=z[ids].mean(1)
        lo,hi=np.quantile(bs,[.025,.975]);s=f'{m:+,.{d}f} [{lo:+,.{d}f}, {hi:+,.{d}f}]';need(s,f'Table 5 {o} {k}');print(f'  effect of sharing, {o:5}{k:13}{s}')
    f=col('fresh',o,h,'payment_feasible');q=col('fresh',o,h,'no_pair_worse')
    for lab,x in(('payment',f),('service',q),('both',f*q)):
        lo,hi=np.quantile(x[ids].mean(1),[.025,.975])*100;need(f'{x.mean()*100:.1f}% [{lo:.1f}, {hi:.1f}]',f'Table 7 {o} {lab}')
z=col('fresh','rule','none','cost_qar')-col('fresh','MPC','none','cost_qar');need(f'{-z.mean():,.0f}','ordering effect');need(f"{-100*z.mean()/col('fresh','MPC','none','cost_qar').mean():.1f}%",'ordering effect %')
print(f'\n{n-len(bad)} of {n} values recomputed from the data match the manuscript');[print('MISMATCH',b) for b in bad];sys.exit(bool(bad))
