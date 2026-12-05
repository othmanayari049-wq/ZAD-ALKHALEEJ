"""Verify every imported numeric replay record directly against its original CSV."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
M=json.loads((HERE/'matlab_replays.json').read_text(encoding='utf-8'))
series={x['id']:x['policies'] for x in M['series']}
count=0
for src in M['sources']:
    raw=(HERE/'replay_sources'/src['file']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==src['sha256']
    data=list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    assert len(data)==src['rows']
    for r in data:
        day=int(r['Day']); records=[]
        if src['file']=='ZAD_G8_DailyResults.csv':
            for p in ['Independent','Nimah']:
                records.append((series['G8.1 / Fixed replenishment'][p][day-1],
                   [float(r[p+'_EBCI_pct']),float(r['B_RiceStock_'+p+'_kg']),float(r['B_RiceShortage_'+p+'_kg']),float(r['RiceDispatched_kg']) if p=='Nimah' else 0,float(r['RiceReceived_kg']) if p=='Nimah' else 0,None]))
        elif src['file']=='ZAD_G8_2_DailyResults.csv':
            for p in ['Independent','Cooperative','Guarded']:
                records.append((series['G8.2 / Adaptive procurement'][p][day-1],[float(r[p+'_'+k]) for k in ['EBCI_pct','BRice_kg','BRiceShort_kg','RiceDispatch_kg','RiceReceived_kg','DailyCost_QAR']]))
        else:
            records.append((series['G8.3 / '+r['Scenario']][r['Policy']][day-1],[float(r[k]) for k in ['EBCI_pct','B_RiceStock_kg','B_RiceShortage_kg','RiceDispatch_kg','RiceReceipt_kg','Cost_QAR']]))
        for row,values in records:
            assert row['day']==day
            assert [row[k] for k in ['ebci','stock','short','dispatch','receipt','cost']]==values
            count+=1
assert count==780 and len(series)==9
print('PASS: 9 experiment replays, 780 policy-days; all original CSV hashes and numerical values match')
