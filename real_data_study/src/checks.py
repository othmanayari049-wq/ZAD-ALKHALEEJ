"""Checks of the simulator: (1) independent re-implementation in plain Python; (2) forecast uses past data only; (3) a rolling deterministic plan (linear programme) against the k=0 plan rule."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from scipy.optimize import linprog
import scipy.sparse as sp
def slow(D,F,A,G,cap,q,warm=WARM,V=None):
    n,T=D.shape;L,Lt=q['L'],q['Lt'];I=np.zeros(n);due=[dict() for _ in range(n)];mu=A[:,0].copy();O=np.zeros((n,8))
    tgt=lambda i,t:F[i,t]+q['B']*(G[i,t] if q['mode'] else A[i,t])
    for i in range(n):I[i]=tgt(i,0)
    for t in range(T):
        for i in range(n):I[i]+=due[i].pop(t,0.)
        lost=np.maximum(D[:,t]-I,0);I=np.maximum(I-D[:,t],0);on=t>=warm
        if on:
            for i in range(n):
                sp_=sum(max(I[j]-q['r']*A[j,t],0) for j in range(n) if j!=i);O[i,6]+=min(sp_,lost[i])
        if q['share']==2 and lost.sum()>0 and I.sum()>0:
            m=min(lost.sum(),I.sum());g=m*I/I.sum();b=m*lost/lost.sum();I=I-g;lost=lost-b
            if on:O[:,3]+=g;O[:,4]+=b
        if on:O[:,0]+=D[:,t];O[:,1]+=lost;O[:,7]+=lost>1e-9
        if q['share']==1:
            cov=np.array([(I[i]+sum(v for d,v in due[i].items() if d<=t+Lt))/(A[i,t]+1e-9) for i in range(n)])
            order=sorted(range(n),key=lambda i:cov[i]);sent=set();rec=set()
            for j in order:
                need=(q['a']+Lt-cov[j])*A[j,t]
                if need<=0 or j in sent:continue
                for i in order[::-1]:
                    if need<=1e-9 or i==j or i in rec:continue
                    s=I[i]-q['r']*A[i,t]
                    if s<=0 or lost[i]>1e-9:continue
                    x=min(s,need);I[i]-=x;sent.add(i);rec.add(j);due[j][t+Lt]=due[j].get(t+Lt,0)+x;need-=x
                    if on:O[i,3]+=x;O[j,4]+=x
        for i in range(n):
            c=cap[i,t];
            if c<0:mu[i]=A[i,t]
            x=tgt(i,t)-I[i]-sum(due[i].values())
            if q['mode']==2 and t>=7:
                y=I[i]
                for s in range(1,L+1):
                    f=V[i,t+s-7*int(np.ceil(s/7))];y+=due[i].get(t+s,0.)
                    if s<L:y=max(y-f,0)
                x=f+q['B']*G[i,t]-y
            x=min(x,q['kap']*A[i,t] if c<0 else c*mu[i])
            if x>0:due[i][t+L]=due[i].get(t+L,0)+x
            if on:O[i,2]+=I[i]+0
    return O
def lpplan(I0,arr,fc,cap,h,b,L):
    """first order of a deterministic plan over len(fc) days"""
    H=len(fc);A=[];nq=max(H-L,1)              # variables: orders q_0..; stock I_1..H ; lost l_1..H
    c=np.r_[np.full(nq,1e-7),np.full(H,h),np.full(H,b)];M=sp.lil_matrix((H,nq+2*H));rhs=np.zeros(H)
    for d in range(H):                        # day t+1+d: I_d = I_{d-1}+arr+q(d+1-L) - (D-l)
        M[d,nq+d]=1
        if d:M[d,nq+d-1]=-1
        if 0<=d+1-L<nq:M[d,d+1-L]=-1
        M[d,nq+H+d]=-1;rhs[d]=arr[d]-fc[d]+(I0 if d==0 else 0)
    r=linprog(c,A_eq=M.tocsr(),b_eq=rhs,bounds=[(0,cap)]*nq+[(0,None)]*H+[(0,f) for f in fc],method='highs');return r.x[0]
if __name__=='__main__':
    b=Bench('tune');T=b.T;rng=np.random.default_rng(1);mx=0
    for k in rng.choice(len(b.off),12,False):
        n,o=b.ns[k],b.off[k];cut=lambda x:x[o:o+n*T].reshape(n,T)
        for env in 'NLC':
            for q in(dict(mode=1,B=0.),dict(mode=1,B=2.5,share=1,a=2.,r=1.),dict(mode=0,B=3.,share=1,a=1.,r=2.,Lt=2),dict(mode=1,B=1.,share=2),dict(mode=2,B=2.),dict(mode=2,B=3.,share=1,a=2.,r=1.)):
                w={**BASE,**q};o1=slow(cut(b.D),cut(b.F),cut(b.A),cut(b.Z),cut(b.cap[env]),w,V=cut(b.V));o2=b.run(env,**q)[k][:n]
                e=np.abs(o1[:,[0,1,3,4,6,7]]-o2[:,[0,1,3,4,6,7]]).max();mx=max(mx,e)
                if q.get('share')!=1:mx=max(mx,np.abs(o1[:,2]-o2[:,2]).max())
    print('largest gap between the two simulators, units:',mx)
    g=b.G[0]['X'];F,A,Z,V=forecast(g,7);h=g.copy();h[:,901:]=0;F2,A2,Z2,V2=forecast(h,7);print('future data changes the forecast?',not(np.allclose(F[:,:901],F2[:,:901],equal_nan=True) and np.allclose(Z[:,:901],Z2[:,:901],equal_nan=True)))
    # rolling plan versus k=0, normal conditions, single firms
    c1=c0=0;same=0;tot=0
    for k in rng.choice(len(b.off),6,False):
        n,o=b.ns[k],b.off[k];gi,_,_,t0,_,_=b.meta.iloc[k];X=b.G[gi]['X'];i=0;st=t0-WARM;L=7;I=None;due={}
        A_=forecast(X,7)[1];FF=forecast(X,7)[0]
        s8=lambda t,kk:np.mean([X[i,t+kk-7*int(np.ceil(kk/7))-7*m] for m in range(8)])
        for t in range(st,st+200):
            if I is None:I=FF[i,t]
            I+=due.pop(t,0.);I=max(I-X[i,t],0)
            fc=np.array([s8(t,kk) for kk in range(1,15)]);ar=np.array([due.get(t+kk,0.) for kk in range(1,15)]);cap=1.5*A_[i,t]
            q=lpplan(I,ar,fc,cap,COST['h'],COST['b'],L);y=I
            for s in range(1,L):y=max(y+ar[s-1]-fc[s-1],0)
            r=min(max(fc[L-1]-y-ar[L-1],0),cap);tot+=1;same+=abs(q-r)<1e-3*max(1,cap);c1+=q;c0+=r
            if q>1e-9:due[t+L]=q
    print('rolling 14-day plan orders the same as the k=0 plan rule on',same,'of',tot,'days; mean order',c1/tot,c0/tot)
