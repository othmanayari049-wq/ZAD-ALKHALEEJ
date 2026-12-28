import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
from test_main import POL
mpl.rcParams.update({'font.family':'serif','font.serif':['TeX Gyre Termes','Times New Roman','DejaVu Serif'],'mathtext.fontset':'stix','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c2c2c2','axes.linewidth':.8,'xtick.color':'#444444','ytick.color':'#444444','axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'pdf.fonttype':42})
B_,O_,A_,INK,MUT='#257de0','#f47230','#00b894','#191919','#666666';J=lambda n:json.load(open(W+f'/out/{n}.json'))
def sv(f,n):f.savefig(W+f'/paper/figures/{n}.pdf',bbox_inches='tight',pad_inches=.02);f.savefig(W+f'/paper/figures/{n}.png',dpi=170,bbox_inches='tight');plt.close(f)
b=Bench('test');MA,EX,SE,SO,BO,MO=map(J,('main','extra','sens','stockouts','bound','more'))
# 1 ------------------------------------------------------------ data and one run
e=next(i for i,x in enumerate(b.E) if x['id']=='QAT_2026');cand=b.meta[(b.meta.e==e)&(b.meta.n==3)];_o0,_o1=[b.run('L',mode=2,**POL[x]) for x in('buffer','buffer+share')]
_v={i:abs((_o0[i,m.f,1]-_o1[i,m.f,1])/_o0[i,m.f,0]) for i,m in cand.iterrows()};_m=np.median(list(_v.values()));k=min(_v,key=lambda i:abs(_v[i]-_m));   # typical run: median share of sales saved for the firm hit
n,o,T=b.ns[k],b.off[k],b.T;g=b.meta.loc[k]
def one(q):
    p=P(n=n,T=T,warm=WARM,**{**{x:BASE[x] for x in BASE},**dict(mode=2),**{x:v for x,v in q.items()}});out=np.zeros((n,8));d=np.zeros((n,T,2));c=lambda x:np.ascontiguousarray(x[o:o+n*T]);import ctypes
    lib.sim(ctypes.byref(p),c(b.D),c(b.F),c(b.V),c(b.A),c(b.Z),c(b.cap['L']),out,d);return d
f=plt.figure(figsize=(6.9,4.9));gs=f.add_gridspec(2,2,hspace=.5,wspace=.26,height_ratios=[1,1])
a=f.add_subplot(gs[0,0]);X=b.D[o:o+n*T].reshape(n,T)[:,WARM:];wk=X[:,:364].reshape(n,52,7).mean(2)
for i,c in zip(range(3),(B_,O_,A_)):a.plot(np.arange(1,53),wk[i],color=c,lw=1.5,label=f'Firm {i+1}')
a.set_ylim(0);a.set_xlabel('Week of the test year');a.set_ylabel('Units a day');a.set_title('(a) Recorded demand, one food item');a.legend(ncol=3,fontsize=8,handlelength=1.2,columnspacing=.9,loc='lower left')
a=f.add_subplot(gs[0,1]);E=sorted(b.E,key=lambda x:len(x['path']));M=np.full((35,53),np.nan)
for i,x in enumerate(E):M[i,:len(x['path'])]=100*np.minimum(x['path'][:53],1)
im=a.imshow(M,aspect='auto',cmap=mpl.colors.LinearSegmentedColormap.from_list('b',['#0b3f78','#257de0','#a9cdf6','#eef5fd']),vmin=0,vmax=100,extent=(0,53,0,35),origin='lower',interpolation='nearest');cb=f.colorbar(im,ax=a,pad=.02,fraction=.05);cb.outline.set_visible(False);cb.set_label('Supply, % of normal',fontsize=8);a.set_xlabel('Weeks since the start');a.set_ylabel('Disruption');a.set_title('(b) The 35 recorded supply paths')
fi=int(g.f);A0=b.A[o:o+n*T].reshape(n,T);t=np.arange(HZN);u=int(g.u);L_=min(len(b.E[e]['path'])*7,HZN-u)
for j,(q,ti) in enumerate((('buffer','(c) Stock of the firm hit, Hamad Port path'),('d','(d) Unmet demand of the firm hit'))):
    a=f.add_subplot(gs[1,j]);a.axvspan(u,u+L_,color='#f2f2f2',lw=0)
    for nm,c,l in (('buffer',O_,'No sharing'),('buffer+share',B_,'Sharing')):
        d=one(POL[nm])[fi,WARM:];y=d[:,0]/A0[fi,WARM:] if j==0 else 100*pd.Series(d[:,1]).rolling(14,min_periods=1).sum()/pd.Series(b.D[o:o+n*T].reshape(n,T)[fi,WARM:]).rolling(14,min_periods=1).sum();a.plot(t,y,color=c,lw=1.4,label=l)
    a.set_xlabel('Day of the test year');a.set_ylabel('Days of demand' if j==0 else '% of demand, last 14 days');a.set_ylim(0);a.set_title(ti)
    if j==0:a.legend(fontsize=8,loc='upper right',handlelength=1.3)
    if j==0:a.text(u+L_/2,a.get_ylim()[1]*.60,'supply cut',ha='center',va='top',fontsize=8,color=MUT)
sv(f,'fig1')
# 2 ------------------------------------------------------------ main result
f,ax=plt.subplots(1,3,figsize=(6.9,2.75),gridspec_kw=dict(wspace=.3));NM=['plan','plan+share','buffer','buffer+share'];LB=['none\n\n','sharing\n\n','none\n\n','sharing\n\n']
for a,en,ti in zip(ax,'NLC',('(a) No disruption','(b) One firm hit','(c) All firms hit')):
    for x,nm in zip((0,1,2.4,3.4),NM):
        s=summ(b.run(en,mode=2,**POL[nm]));l,h,t_=100*COST['b']*s['lost'].mean(),100*s['hold'].mean(),100*COST['tau']*s['moved'].mean();y=0
        for v,c in((l,O_),(h,B_),(t_,A_)):a.bar(x,v,bottom=y,width=.8,color=c,edgecolor='white',linewidth=.8);y+=v
        q=MA['policies'][f'{en}|{nm}']['cost'];a.plot([x,x],q[1:],color=INK,lw=1);a.text(x,q[2]+.02*a.get_ylim()[1],f'{q[0]:.2f}' if q[0]<10 else f'{q[0]:.1f}',ha='center',va='bottom',fontsize=8)
    top=MA['policies'][f'{en}|plan']['cost'][2];a.set_ylim(0,top*1.12);a.set_xticks([0,1,2.4,3.4]);a.set_xticklabels(['No\nsharing','With\nsharing']*2,fontsize=7);a.set_title(ti);a.tick_params(axis='x',length=0)
    for x,l_ in((.5,'No safety stock'),(2.9,'Tuned stock')):a.text(x,-.25,l_,ha='center',transform=a.get_xaxis_transform(),fontsize=8,color=INK)
ax[0].set_ylabel('Cost, % of purchase cost');f.legend(handles=[mpl.patches.Patch(color=c,label=l) for c,l in((O_,'Lost sales'),(B_,'Holding stock'),(A_,'Transfers'))],loc='upper center',ncol=3,bbox_to_anchor=(.5,1.09),fontsize=8.5);sv(f,'fig2')
# 3 ------------------------------------------------------------ safety stock curve
f,ax=plt.subplots(1,3,figsize=(6.9,2.6),gridspec_kw=dict(wspace=.3));C=[q for q in EX['curve'] if q['k']<=20]
for a,en,ti in zip(ax,'NLC',('(a) No disruption','(b) One firm hit','(c) All firms hit')):
    x=[q['N']['stock'] for q in C]
    for kk,c,l in(('cost',O_,'No sharing'),('cost_s',B_,'Sharing')):
        a.plot(x,[q[en][kk][0] for q in C],color=c,lw=1.7,label=l);a.fill_between(x,[q[en][kk][1] for q in C],[q[en][kk][2] for q in C],color=c,alpha=.13,lw=0)
    z=next(q for q in C if q['k']==3.5)['N']['stock'];a.axvline(z,color=MUT,lw=.8,ls=(0,(4,3)));a.set_xscale('log');a.set_xticks([1,2,5,10,30]);a.set_xticklabels(['1','2','5','10','30']);a.minorticks_off();a.set_ylim(0);a.set_xlabel('Average stock, days of demand');a.set_title(ti)
ax[0].set_ylabel('Cost, % of purchase cost');ax[0].legend(fontsize=8,handlelength=1.3,loc='upper right');ax[0].text(z*1.06,ax[0].get_ylim()[1]*.55,'tuned',fontsize=8,color=MUT);sv(f,'fig3')
# 4 ------------------------------------------------------------ rule
F=pd.read_csv(W+'/out/fluid.csv');f,(a,c)=plt.subplots(1,2,figsize=(6.9,2.65),gridspec_kw=dict(wspace=.28));q=F.groupby('kap')[['fluid','rec','gap']].mean();x=np.arange(len(q))
a.bar(x-.2,q.fluid,width=.36,color='#a9cdf6',label='Spare supply rule');a.bar(x+.2,q.rec,width=.36,color=B_,label='Simulated');a.axhline(q.gap.iloc[0],color=MUT,lw=.9,ls=(0,(4,3)));a.text(-.45,q.gap.iloc[0]+1.5,'supply gap',fontsize=8,color=MUT);a.set_xticks(x);a.set_xticklabels([f'{100*(k-1):.0f}%' for k in q.index]);a.set_xlabel('Spare supply of each partner, % of its demand');a.set_ylabel('Sales saved, days of demand');a.set_ylim(0,92);a.legend(fontsize=8,ncol=2,loc='upper left',handlelength=1.1,columnspacing=1);a.set_title('(a) What sharing saves')
D=[('2–4 weeks',MO['dur_short']),('5–13 weeks',MO['dur_mid']),('over 13 weeks',MO['dur_long'])];x=np.arange(3)
c.bar(x-.2,[v[1] for _,v in D],width=.36,color=O_,label='No sharing');c.bar(x+.2,[v[2] for _,v in D],width=.36,color=B_,label='Sharing')
for i,(_,v) in enumerate(D):
    c.text(i-.2,v[1]+.08,f'{v[1]:.2f}',ha='center',fontsize=8);c.text(i+.2,v[2]+.08,f'{v[2]:.2f}',ha='center',fontsize=8)
c.set_xticks(x);c.set_xticklabels([f'{l}\n({v[0]} cases)' for l,v in D]);c.set_ylabel('Cost, % of purchase cost');c.legend(fontsize=8,loc='upper left',handlelength=1.1);c.set_ylim(0,7);c.set_title('(b) By length of the disruption');sv(f,'fig4')
# 5 ------------------------------------------------------------ real stockouts
f,(a,c)=plt.subplots(1,2,figsize=(6.9,2.6),gridspec_kw=dict(wspace=.28));x=np.arange(3);ob=[100*SO['overall'][str(i)] for i in(1,2,3)];ind=[100*SO['independent'][str(i)] for i in(1,2,3)]
a.bar(x-.2,ob,width=.36,color=B_,label='Recorded');a.bar(x+.2,ind,width=.36,color='#c9c9c9',label='If shops ran out independently')
for i in range(3):a.text(i-.2,ob[i]+1.5,f'{ob[i]:.0f}',ha='center',fontsize=8);a.text(i+.2,ind[i]+1.5,f'{ind[i]:.0f}',ha='center',fontsize=8)
a.set_xticks(x);a.set_xticklabels(['1','2','3']);a.set_xlabel('Other shops asked');a.set_ylabel('% of stockouts');a.set_ylim(0,122);a.set_yticks([0,25,50,75,100]);a.legend(fontsize=8,loc='upper left',ncol=1,handlelength=1.1);a.set_title('(a) Another shop has the product')
v=[100*z['share'] for z in SO['by_spread']];c.bar(np.arange(5),v,width=.7,color=[B_]*4+[O_])
for i,z in enumerate(v):c.text(i,z+.7,f'{z:.0f}',ha='center',fontsize=8)
c.set_xticks(range(5));c.set_xticklabels(['up to\n10%','10–25%','25–50%','50–75%','over\n75%']);c.set_xlabel('Share of the city\'s shops without the product');c.set_ylabel('% of stockouts');c.set_title('(b) How widespread stockouts are');sv(f,'fig5')
# 6 ------------------------------------------------------------ sensitivity
S=[s for s in SE];f,a=plt.subplots(figsize=(6.9,5.6));y=np.arange(len(S))[::-1]
for en,col,l,mk in(('L',B_,'One firm hit','o'),('N',A_,'No disruption','s'),('C',O_,'All firms hit','D')):a.plot([s['env'][en]['rel'] for s in S],y,mk,color=col,ms=5,label=l,mec='white',mew=.5)
a.axvline(0,color=MUT,lw=.8);a.set_yticks(y);a.set_yticklabels([s['name'] for s in S],fontsize=8);a.set_xlabel('Change in cost from sharing, with tuned safety stock (%)');a.grid(axis='y',color='#efefef',lw=.7);a.set_axisbelow(True);a.set_ylim(-.7,len(S)-.3);a.legend(ncol=3,fontsize=8.5,loc='lower center',bbox_to_anchor=(.4,1.0));sv(f,'fig6')
