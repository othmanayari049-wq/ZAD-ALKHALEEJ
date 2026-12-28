import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json,scipy.sparse as sp
from scipy.optimize import linprog
from concurrent.futures import ProcessPoolExecutor
"""Perfect information: least cost over the evaluated year when demand and supply are known from the first day of the warm-up. Same start as the k* policy."""
K=json.load(open(W+'/out/frozen.json'))['k'];L=7
def lp(a):
    D,F,A,G,cap,share=a;n,T=D.shape;mu=A[:,0].copy();U=np.zeros((n,T))
    for t in range(T):
        for i in range(n):
            if cap[i,t]<0:mu[i]=A[i,t];U[i,t]=1.5*A[i,t]
            else:U[i,t]=cap[i,t]*mu[i]
    N=n*T;pr=[(i,j) for i in range(n) for j in range(n) if i!=j] if share else [];nv=3*N+len(pr)*T;ix=lambda i,t:i*T+t   # q, I, l, y
    on=(np.arange(T)>=WARM).astype(float);c=np.zeros(nv)
    for i in range(n):c[N+i*T:N+(i+1)*T]=COST['h']*on+1e-9;c[2*N+i*T:2*N+(i+1)*T]=COST['b']*on+1e-6
    r,k,v=[],[],[];rhs=D.ravel()*-1.
    def add(a,b_,x):r.append(a);k.append(b_);v.append(x)
    t=np.arange(T)
    for i in range(n):
        add(i*T+t,N+i*T+t,np.ones(T));add(i*T+t[1:],N+i*T+t[:-1],-np.ones(T-1));add(i*T+t,2*N+i*T+t,-np.ones(T));add(i*T+t[L:],i*T+t[:-L],-np.ones(T-L));rhs[i*T]+=F[i,0]+K*G[i,0]
    for m,(i,j) in enumerate(pr):
        o=3*N+m*T;c[o:o+T]=COST['tau']*on+COST['h']*on+1e-9;add(i*T+t,o+t,np.ones(T));add(j*T+t[1:],o+t[:-1],-np.ones(T-1))
    M=sp.csr_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(k))),(N,nv));ub=np.concatenate([U.ravel(),np.full(N,np.inf),D.ravel(),np.full(len(pr)*T,np.inf)])
    z=linprog(c,A_eq=M,b_eq=rhs,bounds=np.c_[np.zeros(nv),ub],method='highs-ipm');assert z.status==0,z.message
    q=z.x;I=q[N:2*N].reshape(n,T)[:,WARM:].sum();l=q[2*N:3*N].reshape(n,T)[:,WARM:].sum();y=q[3*N:].reshape(-1,T)[:,WARM:].sum() if share else 0.;d=D[:,WARM:].sum()
    return 100*(COST['h']*(I+y)+COST['b']*l+COST['tau']*y)/d,100*l/d
if __name__=='__main__':
    b=Bench('test');pick=np.random.default_rng(3).choice(len(b.off),120,False);cut=lambda x,i:x[b.off[i]:b.off[i]+b.ns[i]*b.T].reshape(b.ns[i],b.T);P=json.load(open(W+'/out/frozen.json'));o={}
    with ProcessPoolExecutor(2) as ex:
        for e in 'NLC':
            r=[np.array(list(ex.map(lp,[(cut(b.D,i),cut(b.F,i),cut(b.A,i),cut(b.Z,i),cut(b.cap[e],i),s) for i in pick],chunksize=4))) for s in(0,1)]
            x=100*summ(b.run(e,mode=2,B=K))['cost'][pick];y=100*summ(b.run(e,mode=2,B=K,share=1,a=P['ar1'][0],r=P['ar1'][1]))['cost'][pick];p=100*summ(b.run(e,mode=2,B=0.))['cost'][pick]
            assert (r[0][:,0]<=x+1e-6).all() and (r[1][:,0]<=y+1e-6).all() and (r[1][:,0]<=r[0][:,0]+1e-6).all()
            o[e]=dict(plan=p.mean(),rule=x.mean(),best=r[0][:,0].mean(),rule_share=y.mean(),best_share=r[1][:,0].mean(),lost_best=r[0][:,1].mean(),lost_best_share=r[1][:,1].mean());print(e,o[e],flush=True)
    json.dump(o,open(W+'/out/bound.json','w'),indent=1)
