"""Run with python app.py; local demo only, no accounts or outbound API calls."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from engine import model
from intelligence import inspect, compare
from data import SAMPLES

class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind='application/json'):
        if isinstance(body,str): body=body.encode('utf-8')
        self.send_response(status); self.send_header('Content-Type',kind+'; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=='/': self.send(200,Path(__file__).with_name('index.html').read_bytes(),'text/html')
        elif self.path=='/samples': self.send(200,json.dumps(SAMPLES))
        else: self.send(404,'{"error":"Not found"}')
    def do_POST(self):
        if self.path not in ('/analyze','/compare'): return self.send(404,'{"error":"Not found"}')
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=100000: raise ValueError('Invalid request size')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict): raise ValueError('Expected JSON object')
            result=inspect(data.get('text')) if self.path=='/analyze' else compare(data.get('before'),data.get('after'))
            self.send(200,json.dumps(result,ensure_ascii=False))
        except (ValueError,UnicodeError) as e: self.send(400,json.dumps({'error':str(e)}))
        except Exception: self.send(500,'{"error":"Analysis failed"}')
    def log_message(self, fmt,*args): pass # no request logs in demo

if __name__=='__main__':
    model(); server=ThreadingHTTPServer(('127.0.0.1',8501),Handler)
    print('ScopeLens running at http://127.0.0.1:8501 (Ctrl+C to stop)',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()
