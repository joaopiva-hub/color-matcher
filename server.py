"""Interface local: escolha 4 cores, veja os modelos do Snapmaker Space que as usam.
Uso: python server.py  -> abre http://127.0.0.1:8765"""
import json, os, sys, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import db
from colors import match_profile

HERE = os.path.dirname(os.path.abspath(__file__))

def search(colors, limit=60, min_score=0):
    c = db.conn()
    out = []
    for mid, url, title, profiles in db.all_models(c):
        best = None
        for p in profiles:
            m = match_profile(p, colors)
            if m and (best is None or m['score'] > best['score']):
                best = m
        if best and best['score'] >= min_score:
            out.append({'id': mid, 'url': url, 'title': title, **best})
    out.sort(key=lambda r: -r['score'])
    return out[:limit], len(list(db.all_models(c)))

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, body, ctype):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(200); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/':
            return self._send(open(os.path.join(HERE, 'ui.html'), 'rb').read(), 'text/html; charset=utf-8')
        if u.path == '/api/search':
            q = parse_qs(u.query)
            cols = [x for x in q.get('c', [''])[0].split(',') if len(x) == 7 and x[0] == '#'][:4]
            if not cols:
                return self._send('{"results":[],"indexed":0}', 'application/json')
            res, n = search(cols, int(q.get('limit', ['60'])[0]), float(q.get('min', ['0'])[0]))
            return self._send(json.dumps({'results': res, 'indexed': n}), 'application/json')
        self.send_response(404); self.end_headers()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8765))
    srv = HTTPServer(('127.0.0.1', port), H)
    print(f'http://127.0.0.1:{port}  (Ctrl+C para sair)')
    if '--no-browser' not in sys.argv:
        webbrowser.open(f'http://127.0.0.1:{port}')
    srv.serve_forever()
