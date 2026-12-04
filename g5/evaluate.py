"""Evaluate unchanged frozen G4 policies; resume atomic per-path output. No tuning."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import sys,json,hashlib,gzip,traceback,time,random,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'g4'))
from controller import Data,Planner,State,run,report,req,TOL,H,num
from development import POLICIES,compare
OUT=ROOT/'g5/results';OUT.mkdir(exist_ok=True)
EVAL_SHA=['13414879cf5979a3f21bb308913a61c20278fa1b','6a8fbc969db186227ae3d446d77fae99966970a6','52b12266ab7a34ce5a822d1d240d986e420d286d','c9bcaf39ab6c88592073c836effd7c83781d2b7f','90af3d557a40a281b09c921cd8dbc80b91f1f5f0','fe785baabf4261238dce16caf4e6bb99d9843848','f2145cd10af4f2a25f4b3798a9d4d451d3c0d910','fe6e6e61e4f46fe89bc7a334bfb8a856c4d40276','74ab6002ec1f4ac127a76a20222145dea5ef7648','661c00c9043dccb0c52c2ec3c316dea0f8c8db03']
def load():
    f=json.loads((ROOT/'g4/POLICY_FREEZE.json').read_text());a=f['sha256']|f['data_sha256'];assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in a.items());paths=[]
    for i,h in enumerate(EVAL_SHA,1):
        b=(ROOT/f'data/g1/evaluation/eval_{i:02}.json').read_bytes();assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==h;paths+=json.loads(b)
    assert len(paths)==400 and len({p['meta']['id'] for p in paths})==400 and all(p['meta']['split']=='evaluation' and len(p['days'])==H for p in paths)
    return paths
def evaluate(path):
    d=Data(ROOT/'data/g1');P=Planner(d);sid=path['meta']['id'];res={'meta':path['meta'],'policies':{},'errors':{}};logs={};t=time.perf_counter()
    for name,(opts,guard) in POLICIES.items():
        try:
            S,_,r=run(d,P,path,opts,guard);assert len(S.audit)==H
            log=json.loads(json.dumps(S.audit));R=State(d,path['meta'].get('overrides'))
            for row,rec in zip(path['days'],log):
                R.observe(row);a={k:{tuple(x.split('/')):v for x,v in rec[k].items()} for k in ('orders','transfers')};req(name!='no_share' or not a['transfers'],'no share');R.execute(a,P)
                for k in ('cash','stock','served','demand'):
                    actual=R.audit[-1][k];req(actual.keys()==rec[k].keys() and all(abs(v-rec[k][j])<TOL for j,v in actual.items()),'replay '+k)
                g=rec.get('projected_protection')
                if g: req(g['max_service_deficit']<TOL and abs(sum(g['settlement'].values()))<TOL and all(g['projected_cost'][i]-g['settlement'][i]<=g['reference_cost'][i]+TOL and abs(g['settlement'][i])<=num(d.f[i],'settlementCap')+TOL for i in d.f),'projected guard')
            rr=report(R);req(all(abs(rr[k]-r[k])<TOL for k in ('cost','cash','mean_daily_ebci','normalized_shortage_pct')),'aggregate replay')
            r.update(demand={i+'_'+k:S.dem[i,k] for i,k in d.it},daily_ebci=[x['ebci'] for x in log],replayed_days=H,projected_guard_records=sum(bool(x.get('projected_protection')) for x in log))
            res['policies'][name]=r;logs[name]=log
        except Exception:res['errors'][name]=traceback.format_exc()
    if 'no_share' in res['policies']:
        for n in ('cooperative','guarded'):
            if n in res['policies']:
                try:res['policies'][n]['comparison']=compare(res['policies']['no_share'],res['policies'][n],d,path['meta'].get('overrides',{}))
                except Exception:res['errors'][n+'_comparison']=traceback.format_exc()
    res['wall_seconds']=time.perf_counter()-t
    dest=OUT/f'{sid}.json.gz';tmp=OUT/f'{sid}.tmp'
    with gzip.open(tmp,'wt',compresslevel=3) as f:json.dump({'summary':res,'logs':logs},f,separators=(',',':'))
    tmp.replace(dest);return sid,res['wall_seconds'],list(res['errors'])
def main():
    a=argparse.ArgumentParser();a.add_argument('--workers',type=int,default=4);a.add_argument('--limit',type=int,default=400);args=a.parse_args();paths=load();random.Random(712026).shuffle(paths);paths=paths[:args.limit];paths=[p for p in paths if not (OUT/(p['meta']['id']+'.json.gz')).exists()];print('verified freeze and 10 evaluation blobs; remaining',len(paths),flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as e:
        for f in as_completed([e.submit(evaluate,p) for p in paths]): print(*f.result(),flush=True)
if __name__=='__main__':main()
