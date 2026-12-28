"""Real distributor orders (SupplyGraph): variability and delivery delay, beside the M5 demand used here."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from core import *
import json
P=R+'SupplyGraph/Raw Dataset/Homogenoeus/Temporal Data/Weight/';o=pd.read_csv(P+'Sales Order .csv',index_col=0);d=pd.read_csv(P+'Delivery to Distributor.csv',index_col=0);o.index=pd.to_datetime(o.index);d.index=pd.to_datetime(d.index)
z=(o==0).mean();keep=z[(z<.35)].index;print(len(keep),'products; days',len(o),o.index.is_monotonic_increasing,(o.index.to_series().diff().dt.days.value_counts()).to_dict());print('zero days by weekday',((o[keep].sum(1)==0).groupby(o.index.dayofweek).mean()).round(2).to_dict())
cv=lambda x,k:(lambda y:float(y.std()/y.mean()))(np.asarray(x)[:len(x)//k*k].reshape(-1,k).sum(1));res={}
for k in(1,7,14):res[f'orders_cv_{k}']=[float(np.percentile([cv(o[c],k) for c in keep],q)) for q in(25,50,75)]
X=np.concatenate([g['X'][:,365:] for g in groups()])
for k in(1,7,14):res[f'm5_cv_{k}']=[float(np.percentile([cv(x,k) for x in X],q)) for q in(25,50,75)]
bk=(o[keep].cumsum()-d[keep].cumsum());dl=(bk.clip(lower=0).mean()/o[keep].mean());res['delay_days']=[float(dl.quantile(q)) for q in(.25,.5,.75)];f=d[keep].sum()/o[keep].sum();res['fill']=[float(f.quantile(q)) for q in(.25,.5,.75)];res['products']=len(keep);res['same_day_fill']=float((np.minimum(o[keep],d[keep]).sum()/o[keep].sum()).median())
wk=o[keep].resample('7D').sum().iloc[:-1];cc=wk.corr().to_numpy();res['corr_products_weekly']=float(np.median(cc[np.triu_indices(len(keep),1)]))
rho=[];
for g in groups():
    x=g['X'][:,365:];x=x[:,:x.shape[1]//7*7].reshape(len(x),-1,7).sum(2);lx=np.log(x+1);lx=lx-pd.DataFrame(lx.T).rolling(9,center=True,min_periods=5).mean().to_numpy().T;c=np.corrcoef(lx);rho.append(c[np.triu_indices(len(x),1)].mean())
res['m5_store_corr_weekly']=[float(np.percentile(rho,q)) for q in(25,50,75)]
json.dump(res,open(W+'/out/orders.json','w'),indent=1);print(json.dumps(res,indent=1))
