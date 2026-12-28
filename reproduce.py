"""Rebuild every result of the earlier version (invented inputs). The current study is in real_data_study/. Works on Windows, macOS and Linux.

  python reproduce.py --check        recompute the main tables from saved results (seconds, needs only NumPy)
  python reproduce.py                full run from scratch (about 1 to 1.5 hours on 2 cores)
  python reproduce.py --skip-sensitivity   full run without Table 8 (saves about 15 minutes)

The two long steps save one file per scenario and resume if interrupted."""
import argparse,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STEPS=[('g5/evaluate.py','400 original scenarios x 3 MPC policies',['--workers','2']),('g5/analyze.py','original-sample summary',[]),('g5/independent_audit.py','independent ledger, original sample',[]),
('g9_confirm/confirm.py','1,000 fresh scenarios x 3 MPC policies',[]),('g9_confirm/oracle.py','perfect-information bound',[]),('g9_confirm/rule.py','order-up-to rule: tune, then run',[]),('g9_confirm/rule_share.py','rule-based sharing: tune, then run',[]),
('g9_confirm/audit_rule.py','ledger and bound check, rule',[]),('g9_confirm/audit_confirm.py','independent ledger, fresh sample',[]),
('g9_confirm/sens.py','sensitivity, MPC (Table 8)',[]),('g9_confirm/sens_sum.py','sensitivity summary',[]),('g9_confirm/sens_rule.py','sensitivity, rule (Table 8)',[]),
('g9_confirm/stats.py','Tables 4, 5, 7',[]),('g9_confirm/diagnose.py','Table 6',[]),('g9_confirm/cover.py','Figure 2 data',[]),('g9_confirm/figs.py','Figures 1 to 3',[]),('g9_confirm/export_csv.py','per-scenario table',[]),('earlier_version/paper/check_paper.py','compare with the manuscript',[])]
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('--check',action='store_true');a.add_argument('--skip-sensitivity',action='store_true');o=a.parse_args()
todo=STEPS[-1:] if o.check else [s for s in STEPS if not(o.skip_sensitivity and 'sens' in s[0])]
for i,(f,what,args) in enumerate(todo,1):
    print(f'\n[{i}/{len(todo)}] {what}  ({f})',flush=True);t=time.time()
    if subprocess.run([sys.executable,str(ROOT/f),*args],cwd=ROOT).returncode:sys.exit(f'Stopped: {f} failed')
    print(f'    done in {time.time()-t:.0f} s',flush=True)
