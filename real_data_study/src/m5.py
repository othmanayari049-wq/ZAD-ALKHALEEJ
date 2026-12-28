"""Extract the food series from the M5 file sales_train_evaluation.csv."""
import pandas as pd,numpy as np,csv
import os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=W+'/raw/m5x/'
ids=[];rows=[]
with open(P+'sales_train_evaluation.csv') as h:
  r=csv.reader(h);hd=next(r);n=hd.index('d_1')
  for x in r:
    if x[hd.index('cat_id')]=='FOODS':ids.append(x[:n]);rows.append(np.array(x[n:],dtype=np.int16))
S=np.stack(rows);I=pd.DataFrame(ids,columns=hd[:n]);print(S.shape,I.head(2).T)
np.save(W+'/raw/m5_foods.npy',S);I.to_csv(W+'/raw/m5_foods_ids.csv',index=False)
