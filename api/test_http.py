"""Four HTTP smoke checks against an ephemeral local server."""
import json, threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from app import Handler

def run():
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        assert b'ScopeLens AI' in urllib.request.urlopen(base,timeout=10).read()
        assert len(json.load(urllib.request.urlopen(base+'/samples',timeout=10)))==3
        r=urllib.request.Request(base+'/analyze',data=b'{"text":"The system must be secure."}',headers={'Content-Type':'application/json'})
        assert json.load(urllib.request.urlopen(r,timeout=10))['ambiguities'][0]['term']=='secure'
        try:
            urllib.request.urlopen(urllib.request.Request(base+'/analyze',data=b'{"text":""}',headers={'Content-Type':'application/json'}),timeout=10)
        except urllib.error.HTTPError as e: assert e.code==400
        else: raise AssertionError('Blank input accepted')
        print('HTTP smoke checks: 4 passed')
    finally:
        server.shutdown(); server.server_close(); t.join()
if __name__=='__main__': run()
