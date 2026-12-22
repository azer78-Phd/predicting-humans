"""Backup for a room without internet: serves the deck and carries the votes over the local Wi-Fi.
Usage: python local_server.py   (Python 3.8+, nothing to install). Phones must be on the same network."""
import json, os, queue, socket, threading, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
PORT = int(os.environ.get('PORT', 8765)); HERE = os.path.dirname(os.path.abspath(__file__)); subs = []; lock = threading.Lock()

def my_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try: s.connect(('192.0.2.1', 80)); return s.getsockname()[0]      # no packet is sent
    except OSError: return '127.0.0.1'
    finally: s.close()

class H(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def __init__(self, *a, **k): super().__init__(*a, directory=HERE, **k)
    def log_message(self, *a): pass
    def reply(self, body, code=200, kind='application/json'):
        b = body.encode(); self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path.endswith('/live/ping'): return self.reply(json.dumps({'live': 'predicting-humans', 'url': f'http://{my_ip()}:{PORT}/'}))
        if u.path.endswith('/live/sub'): return self.stream(set(parse_qs(u.query).get('t', [])))
        if u.path == '/': self.path = '/index.html'
        return super().do_GET()
    def stream(self, topics):
        q = queue.Queue(500)
        with lock: subs.append((topics, q))
        self.send_response(200); self.send_header('Content-Type', 'text/event-stream'); self.send_header('Cache-Control', 'no-store'); self.send_header('Connection', 'close'); self.end_headers()
        try:
            self.wfile.write(b': hello\n\n'); self.wfile.flush()
            while True:
                try: d = q.get(timeout=10)
                except queue.Empty: d = b': keep\n\n'
                self.wfile.write(d); self.wfile.flush()
        except OSError: pass
        finally:
            with lock: subs[:] = [x for x in subs if x[1] is not q]
            self.close_connection = True
    def do_POST(self):
        u = urlparse(self.path); n = int(self.headers.get('Content-Length', 0))
        if not u.path.endswith('/live/pub') or n > 4000: return self.reply('{}', 400)
        t = parse_qs(u.query).get('t', [''])[0]
        try: o = json.loads(self.rfile.read(n))
        except ValueError: return self.reply('{}', 400)
        d = ('data: ' + json.dumps({'t': t, 'o': o}) + '\n\n').encode()
        with lock: L = [q for ts, q in subs if t in ts]
        for q in L:
            try: q.put_nowait(d)
            except queue.Full: pass
        self.reply('{}')

class S(ThreadingHTTPServer): daemon_threads = True; request_queue_size = 256
if __name__ == '__main__':
    print(f'Deck:   http://localhost:{PORT}/\nPhones: http://{my_ip()}:{PORT}/join.html\nStop with Ctrl+C.')
    if not os.environ.get('NO_BROWSER'): threading.Timer(.8, lambda: webbrowser.open(f'http://localhost:{PORT}/')).start()
    try: S(('0.0.0.0', PORT), H).serve_forever()
    except KeyboardInterrupt: pass
