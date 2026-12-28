"""Rebuild the weekly port series from the public PortWatch service (needs internet; about 300 small requests).
Writes data/weekly_all_ports.csv and data/weekly_all_ports.json (input for run_detection.mjs)."""
import json,time,csv,datetime as D,urllib.request,urllib.parse
U='https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query?'
T0=D.date(2019,1,1);N=415
def series(port):
    w=[0]*N;off=0
    while True:
        q=dict(f='json',where=f"portid='{port}' AND date>=DATE '2019-01-01' AND date<=DATE '2026-12-14'",outFields='date,portcalls_cargo',orderByFields='date',returnGeometry='false',resultOffset=off,resultRecordCount=1000)
        for k in range(5):
            try:
                j=json.load(urllib.request.urlopen(U+urllib.parse.urlencode(q),timeout=60));assert 'error' not in j,j;break
            except Exception as e:
                if k==4: raise
                time.sleep(2*(k+1))
        for f in j['features']:
            d=f['attributes']['date'];d=D.date.fromisoformat(d[:10]) if isinstance(d,str) else (D.datetime(1970,1,1)+D.timedelta(milliseconds=d)).date()
            i=(d-T0).days//7
            if 0<=i<N:w[i]+=f['attributes']['portcalls_cargo'] or 0
        off+=len(j['features'])
        if not j.get('exceededTransferLimit') or not j['features']:return w
if __name__=='__main__':
    ids=[r['port_id'] for r in csv.DictReader(open('data/ports_location.csv'))];W={}
    for n,i in enumerate(ids,1):W[i]={'pc':series('port'+i.split('_')[1])};print(n,'of',len(ids),i,flush=True)
    json.dump(W,open('data/weekly_all_ports.json','w'))
    with open('data/weekly_all_ports.csv','w',newline='') as f:
        c=csv.writer(f);c.writerow(['start_date']+ids);[c.writerow([T0+D.timedelta(7*t)]+[W[i]['pc'][t] for i in ids]) for t in range(N)]
