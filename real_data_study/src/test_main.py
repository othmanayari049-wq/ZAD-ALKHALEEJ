import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
import json
Z=json.load(open(W+'/out/frozen.json'));k=Z['k'];a0,r0=Z['ar0'];a1,r1=Z['ar1'];kj,aj,rj=Z['joint']
POL={'plan':dict(B=0.),'plan+share':dict(B=0.,share=1,a=a0,r=r0),'buffer':dict(B=k),'buffer+share':dict(B=k,share=1,a=a1,r=r1),'joint':dict(B=kj,share=1,a=aj,r=rj),'plan+pool':dict(B=0.,share=2),'buffer+pool':dict(B=k,share=2)}
def boot(b,x,B=10000,seed=5):
    """two-way: items and countries. x: runs x m. returns mean, lo, hi, p"""
    it=pd.factorize(np.array([b.G[g]['item'] for g in b.meta.g]))[0];co=pd.factorize(np.array([b.E[e]['id'][:3] for e in b.meta.e]))[0];x=np.atleast_2d(x.T).T
    I,C=it.max()+1,co.max()+1;S=np.zeros((I,C,x.shape[1]));N=np.zeros((I,C));np.add.at(S,(it,co),x);np.add.at(N,(it,co),1)
    g=np.random.default_rng(seed);R=np.empty((B,x.shape[1]))
    for q in range(B):
        w=np.bincount(g.integers(I,size=I),minlength=I);v=np.bincount(g.integers(C,size=C),minlength=C);R[q]=np.einsum('i,c,icm->m',w,v,S)/(w@N@v)
    p=np.minimum(1,2*np.minimum((1+(R<=0).sum(0))/(B+1),(1+(R>=0).sum(0))/(B+1)));return x.mean(0),*np.percentile(R,[2.5,97.5],axis=0),p
def holm(p):
    p=np.array(p);o=np.argsort(p);r=np.empty(len(p));m=0
    for i,j in enumerate(o):m=max(m,(len(p)-i)*p[j]);r[j]=min(1,m)
    return r
if __name__=='__main__':
    b=Bench('test');print('runs per environment',len(b.off));out=dict(n=len(b.off),policies={},contrasts={});S={}
    for e in 'NLC':
        for nm,q in POL.items():
            o=b.run(e,mode=2,**q);s=summ(o);S[e,nm]=s;s['cov']=np.array([o[...,6].sum()/max(o[...,1].sum(),1e-9)]);m,lo,hi,_=boot(b,np.c_[s['cost'],s['lost']]*100)
            out['policies'][f'{e}|{nm}']=dict(cost=[m[0],lo[0],hi[0]],lost=[m[1],lo[1],hi[1]],stock=float(s['stock'].mean()),moved=float(100*s['moved'].mean()),coverable=float(s['cov'][0]),hold=float(100*s['hold'].mean()))
            print(e,nm.ljust(13),'cost %.3f [%.3f,%.3f] lost %.2f cover %.1f moved %.1f coverable %.2f'%(m[0],lo[0],hi[0],m[1],s['stock'].mean(),100*s['moved'].mean(),s['cov'][0]))
    C=[('ordering','buffer','plan'),('sharing, no safety stock','plan+share','plan'),('sharing, tuned safety stock','buffer+share','buffer'),('re-optimised design','joint','buffer')];P=[]
    for e in 'NLC':
        for nm,x,y in C:
            d=100*np.c_[S[e,x]['cost']-S[e,y]['cost'],S[e,x]['lost']-S[e,y]['lost'],S[e,x]['stock']/100-S[e,y]['stock']/100];m,lo,hi,p=boot(b,d);P.append(p[0]);rel=100*d[:,0].mean()/(100*S[e,y]['cost'].mean())
            out['contrasts'][f'{e}|{nm}']=dict(cost=[m[0],lo[0],hi[0]],lost=[m[1],lo[1],hi[1]],stock=[m[2],lo[2],hi[2]],rel=rel,better=float((d[:,0]<-1e-9).mean()),worse=float((d[:,0]>1e-9).mean()))
    for (kk,v),q in zip(out['contrasts'].items(),holm(P)):v['p_holm']=float(q);print(kk,'cost %+.3f [%+.3f,%+.3f] (%.0f%%)'%(*v['cost'],v['rel']),'lost %+.2f'%v['lost'][0],'better %.2f worse %.2f p %.4f'%(v['better'],v['worse'],q))
    json.dump(out,open(W+'/out/main.json','w'),indent=1)
    w={e:None for e in 'NLC'}
