import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[v]='1'
import sys,json,gzip,copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/'g9_confirm'
for x in ('g5','g4','g3','g2'):sys.path.insert(0,str(ROOT/x))
import evaluate as ev
from controller import Data,Planner,State,OPTIONS,run,report,num,H
from law import sample
def decomp(d,S):
    """Economic cost split from the executed state."""
    sh=sum((S.dem[i,k]-S.served[i,k])*num(d.p[k],'shortage') for i,k in d.it)
    te=sum(max(0,num(it,'terminal_stock_target_native')-S.stock(i,k))*num(it,'terminal_shortfall_penalty_qar_per_unit') for (i,k),it in d.it.items())
    ca=sum(S.cash.values());return dict(cash=ca,shortage=sh,terminal=te,holding=sum(S.cost.values())-ca-sh-te)
