"""Download the monthly import records of Argentina (public converted copy of the files of ARCA), check each file against its published checksum and keep foods (chapters 02-22)."""
import os;W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json,requests,io,hashlib,time,pandas as pd
from concurrent.futures import ThreadPoolExecutor
B='https://huggingface.co/datasets/alexbozz1/arca-importaciones-argentina/resolve/main/'
D=W+'/raw/co/arca/';os.makedirs(D,exist_ok=True)
T=[d for d in requests.get('https://huggingface.co/api/datasets/alexbozz1/arca-importaciones-argentina/tree/main?recursive=true').json() if '/items/' in d['path'] and d['path'].endswith('.parquet')]
def f(d):
    m=d['path'][-14:-8];o=D+f'food_{m}.parquet'
    if os.path.exists(o):return m,'have'
    for k in range(8):
        try:
            r=requests.get(B+d['path'],timeout=300)
            if r.status_code==200 and hashlib.sha256(r.content).hexdigest()==d['lfs']['oid']:
                x=pd.read_parquet(io.BytesIO(r.content));n=len(x);x=x[x.ncm.str[:2].between('02','22')];x.to_parquet(o);return m,n,len(x),d['lfs']['oid']
            e=r.status_code
        except Exception as ex:e=repr(ex)[:100]
        time.sleep(5*(k+1))
    return m,'FAIL',e
with ThreadPoolExecutor(4) as p:
    R=list(p.map(f,T))
for r in R:print(*r)
