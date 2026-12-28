import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,numpy as np,pandas as pd,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
from matplotlib.path import Path;from matplotlib.patches import PathPatch,FancyBboxPatch,Rectangle,FancyArrowPatch
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda n:json.load(open(W+f'/out/{n}.json'))
mpl.rcParams.update({'font.family':'serif','font.serif':['TeX Gyre Termes','Times New Roman','DejaVu Serif'],'mathtext.fontset':'stix','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c2c2c2','axes.linewidth':.8,'xtick.color':'#444444','ytick.color':'#444444','axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'pdf.fonttype':42})
B_,O_,A_,INK,MUT='#257de0','#f47230','#00b894','#191919','#666666';FD,MA,BO,MO=map(J,('figdata','main','bound','more'))
def sv(f,n):f.savefig(W+f'/paper/figures/{n}.pdf',bbox_inches='tight',pad_inches=.02);f.savefig(W+f'/paper/figures/{n}.png',dpi=170,bbox_inches='tight');plt.close(f)
SEQ=mpl.colors.LinearSegmentedColormap.from_list('b',['#eef5fd','#a9cdf6','#257de0','#0b3f78'])
# concept ------------------------------------------------------------------
f,ax=plt.subplots(1,3,figsize=(6.9,2.75),gridspec_kw=dict(wspace=.06))
def arrow(a,p,q,c,lw,ls='-',rad=0,ms=9):a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=ms,color=c,lw=lw,ls=ls,connectionstyle=f'arc3,rad={rad}',shrinkA=0,shrinkB=0,zorder=3))
for a,ti,cut in zip(ax,('(a) No disruption','(b) One firm hit','(c) All firms hit'),((0,0,0),(1,0,0),(1,1,1))):
    a.set_xlim(0,3);a.set_ylim(-.12,3.1);a.axis('off');a.set_title(ti,x=.03)
    for i in range(3):
        x=.5+i;h=cut[i];a.add_patch(FancyBboxPatch((x-.36,2.52),.72,.36,boxstyle='round,pad=0,rounding_size=.06',fc='#fdebe1' if h else '#f3f3f1',ec=O_ if h else '#a8a8a4',lw=1));a.text(x,2.7,'Supplier',ha='center',va='center',fontsize=7)
        a.add_patch(FancyBboxPatch((x-.36,1.12),.72,.52,boxstyle='round,pad=0,rounding_size=.06',fc='white',ec='#7a7a7a',lw=1,zorder=2));a.text(x-.09,1.38,f'Firm {i+1}',ha='center',va='center',fontsize=7,zorder=4)
        lv={0:.6,1:.12}[h] if cut!=(1,0,0) or h else .45;a.add_patch(Rectangle((x+.22,1.19),.08,.38,fc='#eeeeec',ec='none',zorder=3));a.add_patch(Rectangle((x+.22,1.19),.08,.38*lv,fc=O_ if h else A_,ec='none',zorder=4))
        arrow(a,(x,2.5),(x,1.67),O_ if h else '#7a7a7a',1.0 if h else (2.6 if cut==(1,0,0) else 1.5),(0,(3,2)) if h else '-',ms=8 if h else 10)
        arrow(a,(x,1.1),(x,.5),'#7a7a7a',1.0 if (h and sum(cut)==3) else 1.5,(0,(3,2)) if (h and sum(cut)==3) else '-');a.text(x,.33,'Customers',ha='center',va='center',fontsize=7.5)
    if cut==(0,0,0):
        arrow(a,(.88,1.45),(1.12,1.45),B_,1.1,ms=7);arrow(a,(2.12,1.31),(1.88,1.31),B_,1.1,ms=7);t='Small transfers smooth\nordinary variation'
    elif cut==(1,0,0):
        arrow(a,(1.13,1.38),(.88,1.38),B_,2.2,ms=8);arrow(a,(2.4,1.1),(.62,1.1),B_,2.2,rad=-.28,ms=10);t='Partners buy more\nand pass it on'
    else:t='No partner has\nanything to spare'
    a.text(1.5,.02,t,ha='center',va='center',fontsize=8,color=INK,style='italic')
f.legend(handles=[mpl.lines.Line2D([],[],color='#7a7a7a',lw=1.5,label='Normal flow'),mpl.lines.Line2D([],[],color=O_,lw=1.1,ls=(0,(3,2)),label='Reduced supply'),mpl.lines.Line2D([],[],color=B_,lw=2.2,label='Transfer between firms'),mpl.patches.Patch(color=A_,label='Stock')],loc='upper center',ncol=4,fontsize=8,bbox_to_anchor=(.5,1.09),handlelength=1.7);sv(f,'fig_concept')
# map ------------------------------------------------------------------------
T=json.load(open(W+'/data/land-50m.json'));sc,tl=T['transform']['scale'],T['transform']['translate'];arcs=[np.cumsum(np.array(x),0)*sc+tl for x in T['arcs']]
ring=lambda ix:np.concatenate([(arcs[i] if i>=0 else arcs[~i][::-1])[(1 if j else 0):] for j,i in enumerate(ix)]);polys=[]
for g in T['objects']['land']['geometries']:
    for p in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):
        rs=[ring(x) for x in p]
        if rs[0][:,1].max()<-58:continue
        if np.abs(np.diff(rs[0][:,0])).max()>180:
            un=[np.c_[np.unwrap(x[:,0],period=360),x[:,1]] for x in rs];polys+=[un]+[[np.c_[x[:,0]+k,x[:,1]] for x in un] for k in(-360,360)]
        else:polys.append(rs)
def ee(lon,lat):
    lo,la=np.radians(lon),np.radians(lat);A1,A2,A3,A4=1.340264,-.081106,.000893,.003796;t=np.arcsin(np.sqrt(3)/2*np.sin(la));t2=t*t;t6=t2**3
    return 2*np.sqrt(3)*lo*np.cos(t)/(3*(9*A4*t6*t2+7*A3*t6+3*A2*t2+A1)),t*(A4*t6*t2+A3*t6+A2*t2+A1)
d=pd.read_csv(W+'/data/disruptions_named.csv');L=pd.read_csv(W+'/data/ports_location.csv').set_index('port_id');nn=L.groupby(L.index.str[:3]).size();d['s']=pd.to_datetime(d.start);d['e']=d.s+pd.to_timedelta(7*d.weeks,'D')
kind=[]
for r in d.itertuples():
    k=nn[r.code]-1;q=d[(d.code==r.code)&(d.port_id!=r.port_id)&(d.s<r.e)&(d.e>r.s)].port_id.nunique();kind.append('none' if k==0 else 'local' if q==0 else 'shared')
d['kind']=kind;cnt=d.kind.value_counts().to_dict();print(cnt);assert cnt['local']==MO['local']['alone'] and cnt['local']+cnt['shared']==MO['local']['n']
f=plt.figure(figsize=(6.9,3.5));a=f.add_axes([0,0,1,.95])
for p in polys:
    V=[];C=[]
    for q_ in p:X=np.c_[ee(q_[:,0],q_[:,1])];V.append(X);C+=[Path.MOVETO]+[Path.LINETO]*(len(X)-2)+[Path.CLOSEPOLY]
    a.add_patch(PathPatch(Path(np.concatenate(V),C),fc='#e9e9e6',ec='#d0d0cc',lw=.25,zorder=1))
x,y=ee(L.lon.values,L.lat.values);a.scatter(x,y,s=4,color='#8a8a8a',lw=0,zorder=2);sz=lambda w:16+85*np.log(w/2)/np.log(62);ST=dict(local=(B_,'o'),shared=(O_,'D'),none=('#8a8a8a','s'))
for r in d.sort_values('weeks',ascending=False).itertuples():
    X,Y=ee(np.array([L.lon[r.port_id]]),np.array([L.lat[r.port_id]]));c,m=ST[r.kind];a.scatter(X,Y,s=sz(r.weeks)*(.8 if m=='D' else 1),marker=m,color=c,alpha=.8,ec='white',lw=.6,zorder=3)
a.set_aspect('equal');a.set_xlim(-2.68,2.7);a.set_ylim(-.93,1.28);a.axis('off')
H=[mpl.lines.Line2D([],[],marker=ST[k][1],ls='',color=ST[k][0],ms=5.5 if k!='shared' else 5,label=l) for k,l in(('local',f"No other port of the country down ({cnt['local']})"),('shared',f"Others down too ({cnt['shared']})"),('none',f"No other tracked port ({cnt['none']})"))]
f.legend(handles=H,loc='upper center',ncol=3,fontsize=8,handletextpad=.2,columnspacing=1.2,bbox_to_anchor=(.5,.99))
a.legend(handles=[plt.scatter([],[],s=sz(w),color='#b9b9b5',label=f'{w} weeks') for w in(4,13,52)],loc='lower left',fontsize=7.5,title='Length',title_fontsize=7.5,labelspacing=.75,bbox_to_anchor=(.03,.08));sv(f,'fig_map')
# rule -----------------------------------------------------------------------
f,(a,c)=plt.subplots(1,2,figsize=(6.9,2.85),gridspec_kw=dict(wspace=.36));u=np.linspace(.005,1,300);X,Y=np.meshgrid(u,np.linspace(0,1.2,300));Z=100*np.minimum(1,Y/X)
cs=a.contourf(X*100,Y*100,Z,levels=[0,20,40,60,80,99.99,100.01],colors=['#fbe3d6','#f3efe9','#d7e7fa','#a9cdf6','#6fa9ec','#257de0']);
for cc in(cs.collections if hasattr(cs,'collections') else [cs]):cc.set_edgecolor('face')
a.plot([0,100],[0,100],color=INK,lw=1.2)
a.text(36,97,'gap fully covered,\nany length',color='white',ha='center',va='center',fontsize=8.5)
for lv,xx in((80,.80),(60,.80),(40,.80),(20,.80)):a.text(100*xx,lv*xx-1.0,f'{lv}%',fontsize=7.5,ha='center',va='bottom',color=INK)
a.plot([50],[50],'o',color='white',mec=INK,ms=6,zorder=5);a.annotate('2 partners, 25% each,\ncut of one half',(50,50),(3,66),fontsize=7.5,ha='left',va='center',color='white',arrowprops=dict(arrowstyle='-',color='white',lw=.8,shrinkB=3))
a.set_xlabel('Supply lost by the firm hit, % of its demand');a.set_ylabel('Spare supply of all partners, %');a.set_title('(a) Share of the gap that partners can fill');a.set_xlim(0,100);a.set_ylim(0,120)
C=FD['cuts'];S=100*np.array(C['S']);c.plot(S,C['units'],color=B_,lw=1.8);c.plot(S,C['avg'],color=A_,lw=1.8,ls=(0,(5,2)));c.plot(S,C['worst'],color=O_,lw=1.8,ls=(0,(1.5,1.2)))
c.set_xlabel('Spare supply of all partners, %');c.set_ylabel('% covered');c.set_ylim(0,103);c.set_xlim(0,100);c.set_title(f"(b) The {C['n']} recorded disruptions");c.legend(['Missing supply filled (% of all)','Average week covered (% of cases)','Worst week covered (% of cases)'],fontsize=8,loc='upper left',handlelength=1.9);c.set_ylim(0,128);c.set_yticks([0,25,50,75,100]);sv(f,'fig_rulemap')
# every disruption ------------------------------------------------------------
r=pd.read_csv(W+'/out/per_run.csv.gz');m=r[r.policy.isin(['buffer','buffer+share'])].groupby(['environment','policy','disruption']).cost.mean();te=d[d['sample']=='test'].copy();te['key']=te.port_id+'@'+te.start;te['v']=[m['L','buffer',k] for k in te.key];te=te.sort_values('v');assert len(te)==35
CS={};yy=np.arange(35);f,ax=plt.subplots(1,2,figsize=(6.9,5.9),sharey=True,gridspec_kw=dict(wspace=.06))
for a,en,ti in zip(ax,'LC',('(a) One firm hit','(b) All firms hit')):
    p,q=[np.array([m[en,z,k] for k in te.key]) for z in('buffer','buffer+share')];a.hlines(yy,q,p,color='#c9c9c5',lw=2.2,zorder=1);a.plot(p,yy,'D',color=O_,ms=4.6,mec='white',mew=.5,label='No sharing',zorder=3);a.plot(q,yy,'o',color=B_,ms=5.4 if en=='L' else 7.6,mec='white',mew=.5,label='Sharing',zorder=2 if en=='C' else 4);a.set_title(ti);a.set_xlabel('Cost, % of purchase cost');a.set_xlim(0);a.grid(axis='y',color='#f1f1ef',lw=.6);a.set_axisbelow(True);a.tick_params(axis='y',length=0)
    CS[en]=[int((q<p).sum()),float((100*(1-q/p)).min()),float((100*(1-q/p)).max()),float((p-q).max())]
    print(en,'disruptions with lower mean cost under sharing',(q<p).sum(),'range of saving %',(100*(1-q/p)).min().round(0),(100*(1-q/p)).max().round(0))
ax[0].set_yticks(yy);ax[0].set_yticklabels([f"{t.port}, {t.s:%b %Y} ({t.weeks} wk)" for t in te.itertuples()],fontsize=7);ax[0].set_ylim(-.8,34.8);ax[0].legend(fontsize=8.5,loc='lower right');sv(f,'fig_cases')
json.dump(CS,open(W+'/out/cases.json','w'))
# firms -----------------------------------------------------------------------
f,(a,c)=plt.subplots(1,2,figsize=(6.9,2.65),gridspec_kw=dict(wspace=.28));F=FD['firm'];q=F['q']
a.plot(F['partner'],q,color=A_,lw=1.8,label='Partners');a.plot(F['hit'],q,color=B_,lw=1.8,label='Firm that is hit');a.axvline(0,color=MUT,lw=.8);a.set_xlim(-22,2.5);a.set_ylim(0,102);a.set_xlabel('Change in cost, points of purchase cost');a.set_ylabel('% of firms at or below');a.set_title('(a) All firms, premium of 5%');a.legend(fontsize=8,loc='upper left',handlelength=1.3)
w=FD['premium'];x=100*np.array(w['pr']);c.axvspan(5,20,color='#f2f2f0',lw=0);c.plot(x,w['partner'],color=A_,lw=1.8,marker='s',ms=3.2);c.plot(x,w['hit'],color=B_,lw=1.8,marker='o',ms=3.2);c.set_xlabel('Premium paid to partners, % of price');c.set_ylabel('% of firms worse off');c.set_ylim(0,40);c.set_xlim(-1,51);c.set_title('(b) Who ends the year worse off');c.text(12.5,37.5,'5 to 20%',ha='center',fontsize=8,color=MUT);sv(f,'fig_firms')
# foresight -------------------------------------------------------------------
f,ax=plt.subplots(1,3,figsize=(6.9,2.5),gridspec_kw=dict(wspace=.32))
for a,en,ti in zip(ax,'NLC',('(a) No disruption','(b) One firm hit','(c) All firms hit')):
    v=[BO[en][k] for k in('rule','rule_share','best','best_share')]
    for x,h,cc in zip((0,1,2.4,3.4),v,(O_,B_,O_,B_)):a.bar(x,h,width=.8,color=cc,alpha=1 if x<2 else .5);a.text(x,h+.02*max(v),f'{h:.2f}',ha='center',va='bottom',fontsize=8)
    a.set_xticks([.5,2.9]);a.set_xticklabels(['Tuned\npolicy','Perfect\nforesight']);a.tick_params(axis='x',length=0);a.set_ylim(0,max(v)*1.14);a.set_title(ti)
ax[0].set_ylabel('Cost, % of purchase cost');f.legend(handles=[mpl.patches.Patch(color=O_,label='No sharing'),mpl.patches.Patch(color=B_,label='Sharing')],loc='upper center',ncol=2,fontsize=8.5,bbox_to_anchor=(.5,1.1));sv(f,'fig_foresight')
# supplement ------------------------------------------------------------------
f,ax=plt.subplots(1,3,figsize=(6.9,2.5),sharey=True,gridspec_kw=dict(wspace=.12))
for a,en,ti in zip(ax,'NLC',('(a) No disruption','(b) One firm hit','(c) All firms hit')):
    for nm,cc,l,ls in(('plan','#9a9a9a','No safety stock',(0,(4,2))),('buffer',O_,'Tuned stock','-'),('buffer+share',B_,'Tuned stock, sharing','-')):v=np.sort(r[(r.environment==en)&(r.policy==nm)].lost);a.plot(v,100*np.arange(1,len(v)+1)/len(v),color=cc,lw=1.6,ls=ls,label=l)
    a.set_xlabel('Lost sales of the group, %');a.set_title(ti);a.set_xlim(0);a.set_ylim(0,102)
ax[0].set_ylabel('% of runs at or below');f.legend(*ax[0].get_legend_handles_labels(),loc='upper center',ncol=3,fontsize=8.5,bbox_to_anchor=(.5,1.1));sv(f,'figS_runs')
Z=J('frozen');U=FD['tune'];f,(a,c)=plt.subplots(1,2,figsize=(6.9,2.7),gridspec_kw=dict(wspace=.3));kk=[float(k) for k in Z['curve']];a.plot(kk,[100*v for v in Z['curve'].values()],color=B_,lw=1.6,marker='o',ms=3.5);a.plot([Z['k']],[100*Z['curve']['3.5']],'o',color=O_,ms=7,zorder=5);a.annotate('chosen',(Z['k'],100*Z['curve']['3.5']),(4.2,2.6),fontsize=8,arrowprops=dict(arrowstyle='-',color=MUT,lw=.7));a.set_xlabel('Safety stock $k$');a.set_ylabel('Expected cost, %');a.set_ylim(0);a.set_title('(a) Ordering, no sharing')
M=np.array(U['cost']);im=c.imshow(M,cmap=SEQ.reversed(),aspect='auto',origin='lower');mid=(M.min()+M.max())/2
for i in range(M.shape[0]):
    for j in range(M.shape[1]):c.text(j,i,f'{M[i,j]:.3f}',ha='center',va='center',fontsize=7.5,color='white' if M[i,j]<mid else INK)
i,j=np.unravel_index(M.argmin(),M.shape);assert (U['a'][j],U['r'][i])==tuple(Z['ar1']);c.add_patch(Rectangle((j-.5,i-.5),1,1,fill=False,ec=O_,lw=2.2));c.set_xticks(range(6));c.set_xticklabels(U['a']);c.set_yticks(range(5));c.set_yticklabels(U['r']);c.set_xlabel('Days of cover that trigger a request, $a$');c.set_ylabel('Days a partner keeps, $r$');c.set_title('(b) Sharing, tuned safety stock: expected cost, %',fontsize=9);[s.set_visible(False) for s in c.spines.values()];c.tick_params(length=0);sv(f,'figS_tuning')
f,ax=plt.subplots(1,3,figsize=(6.9,2.4),sharey=True,gridspec_kw=dict(wspace=.12))
for a,(k,ti) in zip(ax,(('1','(a) Daily'),('7','(b) Weekly'),('14','(c) Two weeks'))):
    for nm,cc,l in(('stores',B_,'Store sales used here'),('orders',O_,'Recorded distributor orders')):v=FD['cv'][k][nm];a.plot(v,100*np.arange(1,len(v)+1)/len(v),color=cc,lw=1.7,label=l)
    a.set_xlabel('Coefficient of variation');a.set_title(ti);a.set_xlim(0);a.set_ylim(0,102)
ax[0].set_ylabel('% of series at or below');f.legend(*ax[0].get_legend_handles_labels(),loc='upper center',ncol=2,fontsize=8.5,bbox_to_anchor=(.5,1.11));sv(f,'figS_variability')
