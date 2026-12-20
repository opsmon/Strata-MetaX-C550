"""Read-only text metrics for the internal monitoring network."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import Request,urlopen,ProxyHandler,HTTPRedirectHandler,build_opener
from pathlib import Path
import os
key=Path('/run/secrets/qwen-local').read_text().strip()
class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
local=build_opener(ProxyHandler({}),LocalOnly())
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path!='/metrics':return self.send_error(404)
        try:
            req=Request('http://127.0.0.1:8001/metrics?format=prometheus',headers={'Authorization':'Bearer '+key})
            with local.open(req,timeout=3) as res: body=res.read(2097152)
            if b'vllm:generation_tokens_total{' not in body:raise ValueError
        except Exception:
            return self.send_error(503)
        self.send_response(200)
        self.send_header('Content-Type','text/plain; version=0.0.4; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*args):pass
ThreadingHTTPServer(('0.0.0.0',8000),Handler).serve_forever()
