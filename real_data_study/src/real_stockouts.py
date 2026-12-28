"""Real stockouts in 898 fresh food shops (FreshRetailNet-50K, CC BY 4.0). When a shop has none of a product at a given hour, does another shop of the same city that sells it have it?"""
import numpy as np,pandas as pd,pyarrow.parquet as pq,json
W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)));f=pq.ParquetFile(W+'/raw/frn/train.parquet');rng=np.random.default_rng(4);A={}
hrs=list(range(8,22));days={}
for rb in f.iter_batches(batch_size=100000,columns=['city_id','store_id','product_id','dt','hours_stock_status']):
    d=rb.to_pydict() if False else None
    c=rb.column('city_id').to_numpy();s=rb.column('store_id').to_numpy();p=rb.column('product_id').to_numpy();dt=np.array(rb.column('dt').to_pylist());h=np.array(rb.column('hours_stock_status').flatten()).reshape(-1,24).astype(np.int8)
    for q in np.unique(dt):days.setdefault(q,len(days))
    A.setdefault('x',[]).append(np.c_[c,s,p,[days[q] for q in dt]].astype(np.int32));A.setdefault('h',[]).append(h[:,hrs])
x=np.concatenate(A['x']);h=np.concatenate(A['h']);print(x.shape,h.mean(0).round(3),'share of store-product-hours out of stock 8-21h',h.mean())
o=np.lexsort((x[:,1],x[:,3],x[:,2],x[:,0]));x=x[o];h=h[o];key=x[:,0].astype(np.int64)*10**7+x[:,2]*1000+x[:,3];st=np.r_[0,np.nonzero(np.diff(key))[0]+1,len(key)]
R=[]
for a,z in zip(st[:-1],st[1:]):
    n=z-a
    if n<4:continue
    H=h[a:z].astype(int);k=H.sum(0);R.append(np.c_[np.full(len(hrs),x[a,0]),np.full(len(hrs),x[a,2]),np.full(len(hrs),x[a,3]),hrs,np.full(len(hrs),n),k])
R=np.concatenate(R);C=pd.DataFrame(R,columns=['city','prod','day','hour','n','k']);C=C[C.k>0]
# with m random partners: chance that at least one has stock = 1 - C(k-1,m)/C(n-1,m)
for m in(1,2,3):
    q=np.ones(len(C))
    for j in range(m):q=q*np.maximum(C.k-1-j,0)/(C.n-1-j)
    C[f'av{m}']=1-q
C['frac']=C.k/C.n;w=C.k;av=lambda s,c:float(np.average(s[c],weights=s.k));out=dict(obs=int(w.sum()),city_products=int(C[['city','prod']].drop_duplicates().shape[0]),cities=int(C.city.nunique()),overall={m:av(C,f'av{m}') for m in(1,2,3)},hour={int(t):av(g,'av3') for t,g in C.groupby('hour')})
# benchmark if stockouts were independent between shops: same products and hours, rate of the product-city-hour over 90 days
C['cut']=pd.cut(C.frac,[0,.1,.25,.5,.75,1.]);out['by_spread']=[dict(bin=str(i),share=float(g.k.sum()/w.sum()),**{f'av{m}':av(g,f'av{m}') for m in(1,2,3)}) for i,g in C.groupby('cut',observed=True)]
al=pd.DataFrame(R,columns=['city','prod','day','hour','n','k']);al['r']=al.groupby(['city','prod','hour']).k.transform('sum')/al.groupby(['city','prod','hour']).n.transform('sum');u=al[al.k>0];out['independent']={m:float(np.average(1-u.r**m,weights=u.k)) for m in(1,2,3)}
g=C.groupby('city')[['k']].sum();ci=[];cs=C.city.unique();T={c:(float((C[C.city==c].av3*C[C.city==c].k).sum()),float(C[C.city==c].k.sum())) for c in cs}
for _ in range(4000):
    s=rng.choice(cs,len(cs));ci.append(sum(T[c][0] for c in s)/sum(T[c][1] for c in s))
out['ci3']=np.percentile(ci,[2.5,97.5]).tolist();out['by_city']={int(c):T[c][0]/T[c][1] for c in cs};mo=C[C.hour<=12];out['morning']={m:av(mo,f'av{m}') for m in(1,2,3)}
json.dump(out,open(W+'/out/stockouts.json','w'),indent=1);print(json.dumps(out,indent=1)[:3500])
