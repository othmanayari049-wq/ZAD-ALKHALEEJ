"""G8.8 ZAD-ALKHALEEJ local dashboard, using the unchanged G6 solver API."""
import argparse, csv, hashlib, json, sys, webbrowser
from pathlib import Path
from http.server import ThreadingHTTPServer
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'g6'))
from serve import Handler, verify_freeze

def prepare():
    count=verify_freeze()
    bundle=json.loads((ROOT/'g6/bundle.json').read_text(encoding='utf-8'))
    hashes={}
    for key,name in [('summary','summary.json'),('audit','independent_audit.json'),('supplement','supplement.json')]:
        path=ROOT/'g5/results'/name
        raw=path.read_bytes()
        if bundle['evidence'][key]!=json.loads(raw):
            raise SystemExit('Stale evidence: run python g6/build.py before launch.')
        hashes[name]=hashlib.sha256(raw).hexdigest()
    if bundle['evidence']['freeze']!=count: raise SystemExit('Freeze count mismatch')
    bundle['evidence']['source']='Current local G5 result files; archived and locally reproduced values may differ.'
    bundle['evidence']['hashes']=hashes
    with (HERE/'stress_summary.csv').open(newline='',encoding='utf-8-sig') as f:
        bundle['stress']=list(csv.DictReader(f))
    return (HERE/'dashboard.html').read_text(encoding='utf-8').replace('/*__MATLAB__*/',(HERE/'matlab_replays.json').read_text(encoding='utf-8')).replace('/*__BUNDLE__*/',json.dumps(bundle,allow_nan=False,separators=(',',':')).replace('</','<\\/')).encode('utf-8')

class Dashboard(Handler):
    def do_GET(self):
        if self.path=='/': self.reply(200,self.server.dashboard,'text/html; charset=utf-8')
        elif self.path=='/favicon.ico': self.reply(200,(HERE/'logo.svg').read_bytes(),'image/svg+xml')
        else: super().do_GET()

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8771);p.add_argument('--no-browser',action='store_true');a=p.parse_args()
    html=prepare();server=ThreadingHTTPServer(('127.0.0.1',a.port),Dashboard);server.dashboard=html
    url=f'http://127.0.0.1:{a.port}/'; print('ZAD G8.8 ZAD-ALKHALEEJ command center:',url,flush=True)
    if not a.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
