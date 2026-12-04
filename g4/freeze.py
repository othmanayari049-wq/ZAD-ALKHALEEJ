"""Freeze tested policy and benchmark sources, input hashes and evaluation plan; no holdout read."""
import json,hashlib,platform,sys
from pathlib import Path
import numpy,scipy
ROOT=Path(__file__).resolve().parents[1]
FILES=['g4/controller.py','g4/cgpo.py','g4/development.py','g4/test_g4.py','g4/freeze.py','g4/replay.py','g2/baseline.py','g3/cooperative.py','g2/requirements.txt']
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r={'version':'G4-MPC-1.0','scope':'synthetic development freeze; not operational validation','lookahead_days':14,'forecast':'current observed demand, quotes and access persist','policy':['no_share','cooperative','guarded'],'transfer_rule':'today only, long-life, own service first, end reserve, same quotas','primary_holdout_comparison':'guarded vs no_share; cooperative diagnostic','terminal':'original G1 soft target; terminal sensitivity deferred','cgpo':'benchmark only; greedy or exact preferred at K<=3','evaluation':'400 evaluation paths, paired identical exogenous draws; no tuning after reading outcomes. Report all outcomes, failure/fallback, economic, CVaR90, EBCI, per-company service/settlement and bootstrap paired differences.','holdout_read_by_g4':False,'versions':{'python':platform.python_version(),'numpy':numpy.__version__,'scipy':scipy.__version__},'sha256':{p:hashfile(ROOT/p) for p in FILES},'data_sha256':{str(p.relative_to(ROOT)):hashfile(p) for p in sorted((ROOT/'data/g1').glob('*')) if p.is_file()}}
    (ROOT/'g4/POLICY_FREEZE.json').write_text(json.dumps(r,indent=2)+'\n');print('Frozen',len(r['sha256']),'source/reference files and',len(r['data_sha256']),'inputs')
if __name__=='__main__':main()
