"""Local-only HTTP server; standard library plus frozen solver dependencies."""
import argparse, json, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from engine import custom_path, simulate, verify_freeze
HERE=Path(__file__).resolve().parent
LOCK=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,kind='application/json; charset=utf-8'):
        if not isinstance(data,bytes):data=json.dumps(data,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=='/':self.reply(200,(HERE/'ZAD_Research_Demo.html').read_bytes(),'text/html; charset=utf-8')
        elif self.path=='/api/health':self.reply(200,{'status':'ready','freeze':verify_freeze(),'mode':'local synthetic solver'})
        else:self.reply(404,{'error':'Not found'})
    def do_POST(self):
        if self.path!='/api/simulate':return self.reply(404,{'error':'Not found'})
        if self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}'):return self.reply(403,{'error':'Local origin required'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=4096:raise ValueError('Invalid request size')
            cfg=json.loads(self.rfile.read(n));path=custom_path(cfg)
        except (ValueError,TypeError,UnicodeError) as e:return self.reply(400,{'error':str(e)})
        if not LOCK.acquire(blocking=False):return self.reply(429,{'error':'Another simulation is running'})
        try:self.reply(200,simulate(path))
        except Exception as e:self.reply(500,{'error':'Simulation rejected: '+str(e)})
        finally:LOCK.release()
def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');a=p.parse_args();verify_freeze()
    if not (HERE/'ZAD_Research_Demo.html').exists():raise SystemExit('First run python g6/build.py, or use the complete G6 ZIP.')
    url=f'http://127.0.0.1:{a.port}';server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);print('ZAD local simulation:',url,flush=True)
    if not a.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
if __name__=='__main__':main()
