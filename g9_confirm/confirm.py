from common import *
ev.OUT=HERE/'confirm';ev.OUT.mkdir(exist_ok=True)
if __name__=='__main__':
    ev.load()   # verifies the policy freeze
    P=[p for p in sample(1000,20261224,'C') if not (ev.OUT/(p['meta']['id']+'.json.gz')).exists()]
    with ProcessPoolExecutor(2) as e:
        for r in e.map(ev.evaluate,P,chunksize=4):print(*r,flush=True)
