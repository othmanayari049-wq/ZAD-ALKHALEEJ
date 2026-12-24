import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,numpy as np
from pathlib import Path
H=Path(__file__).parent;S=json.load(open(H/'stats.json'));C=json.load(open(H/'cover.json'));F=H/'figures';F.mkdir(exist_ok=True)
BL,OR,GR='#257de0','#f47230','#6b6b6b';INK='#1f1f1f'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':INK,'axes.labelcolor':INK,'axes.edgecolor':'#b5b5b5','xtick.color':GR,'ytick.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','svg.fonttype':'none'})
def save(f,n):f.savefig(F/f'{n}.png',dpi=300,bbox_inches='tight',facecolor='white');f.savefig(F/f'{n}.pdf',bbox_inches='tight');plt.close(f)
# Fig 1
rows=[('mpc_share','original','MPC, original (n = 400)',BL,'white'),('mpc_share','confirm','MPC, fresh (n = 1,000)',BL,BL),('rule_share','original','Rule, original (n = 400)',OR,'white'),('rule_share','confirm','Rule, fresh (n = 1,000)',OR,OR)]
f,ax=plt.subplots(1,3,figsize=(7.6,2.6),sharey=True)
for a,(k,t,l,fmt) in zip(ax,[('cost','Economic cost','QAR per scenario','{:+,.0f}'),('mean_daily_ebci','Basket continuity (EBCI)','percentage points','{:+.2f}'),('cvar90','Tail shortage (CVaR90)','percentage points','{:+.2f}')]):
    a.axvline(0,color='#8a8a8a',lw=1)
    for j,(c,s,lab,col,fc) in enumerate(rows):
        r=S[s][c][k];y=3-j;a.plot([r['lo'],r['hi']],[y,y],color=col,lw=2,solid_capstyle='round');a.plot(r['diff'],y,'o',ms=7,mfc=fc,mec=col,mew=1.8);a.annotate(fmt.format(r['diff']).replace('-','\u2212'),(r['diff'],y),xytext=((0,7) if abs(r['diff'])>.06 else (7,-3)),textcoords='offset points',ha=('center' if abs(r['diff'])>.06 else 'left'),fontsize=8)
    a.set_title(t);a.set_xlabel(l);a.set_ylim(-.5,3.7);a.grid(axis='x',color='#e9e9e9',lw=.7);a.set_axisbelow(True);a.tick_params(length=0)
ax[0].set_yticks([3,2,1,0],[r[2] for r in rows]);f.tight_layout(w_pad=1.6);save(f,'fig1_sharing_effect')
# Fig 2
fams=[('local_B','Local (firm B)'),('normal','Normal'),('temporary','Temporary'),('demand_surge','Demand surge'),('prolonged','Prolonged'),('market_wide','Market-wide')]
f,ax=plt.subplots(1,2,figsize=(7.2,3.1),sharey=True)
for a,(k,t,l) in zip(ax,[('cost','Change in economic cost','QAR per scenario'),('mean_daily_ebci','Change in basket continuity (EBCI)','percentage points')]):
    a.axvline(0,color='#8a8a8a',lw=1)
    for j,(fm,lab) in enumerate(fams):
        for pol,col,dy,n in(('mpc',BL,.16,'MPC ordering'),('rule',OR,-.16,'Rule-based ordering')):
            m,lo,hi=S['confirm']['family'][fm][pol][k];y=5-j+dy;a.plot([lo,hi],[y,y],color=col,lw=2,solid_capstyle='round');a.plot(m,y,'o',ms=6,color=col,label=n if j==0 else None)
    a.set_title(t);a.set_xlabel(l);a.grid(axis='x',color='#e9e9e9',lw=.7);a.set_axisbelow(True);a.tick_params(length=0)
ax[0].set_yticks(range(5,-1,-1),[f"{l} (n = {S['confirm']['family'][k]['n']})" for k,l in fams]);h,l=ax[0].get_legend_handles_labels();f.legend(h,l,loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.55,1.06));f.tight_layout(w_pad=1.6);save(f,'fig2_families')
# Fig 3
f,ax=plt.subplots(figsize=(5.2,2.8));x=range(1,31)
for n,col,lab,dy in(('rule_no',OR,'Order-up-to rule',5),('mpc_no',BL,'MPC',8)):
    y=C[n]['cover'];ax.plot(x,y,color=col,lw=2);ax.annotate(lab,(14,y[13]),xytext=(0,dy),textcoords='offset points',ha='left')
ax.set_xlabel('Day');ax.set_ylabel('Closing stock (days of demand)');ax.set_ylim(0);ax.set_xlim(1,30);ax.grid(axis='y',color='#e9e9e9',lw=.7);ax.set_axisbelow(True);ax.tick_params(length=0);save(f,'fig3_cover')
