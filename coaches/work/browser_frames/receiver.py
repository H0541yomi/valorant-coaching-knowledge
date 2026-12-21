"""Throwaway local receiver for browser frame capture: serves per-video frame times and the next video id, and saves POSTed JPEG data URLs to files (CORS and private-network headers on)."""
import base64, http.server, json, re, sys, urllib.parse
from pathlib import Path
OUT, JOBS = sys.argv[1], json.load(open(sys.argv[2]))
TIMES = {job['id']: job['times'] for job in JOBS}
ORDER = [job['id'] for job in JOBS]
ATTEMPTS = {}
class Handler(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path); query = urllib.parse.parse_qs(parsed.query)
        video = query.get('id', [''])[0]
        if parsed.path in ('/d.js', '/loop.js'): body = open(str(Path(__file__).with_name('driver.js' if parsed.path == '/d.js' else 'loop_driver.js'))).read()
        elif parsed.path == '/times':
            import os
            body = json.dumps([t for t in TIMES.get(video, []) if not os.path.exists('%s/%s_%d.jpg' % (OUT, video, t))][:12])
        elif parsed.path == '/next':
            import os
            missing = lambda x: [t for t in TIMES[x] if not os.path.exists('%s/%s_%d.jpg' % (OUT, x, t))]
            ATTEMPTS[video] = ATTEMPTS.get(video, 0) + 1
            if video in ORDER and missing(video) and ATTEMPTS[video] < 4: body = video
            else:
                later = [x for x in ORDER[ORDER.index(video) + 1:] if missing(x) and ATTEMPTS.get(x, 0) < 3] if video in ORDER else [x for x in ORDER if any(not os.path.exists('%s/%s_%d.jpg' % (OUT, x, t)) for t in TIMES[x])]
                body = later[0] if later else 'DONE'
        else: body = ''
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(body.encode())
    def do_POST(self):
        name = re.sub(r'[^A-Za-z0-9_.-]', '', self.path.strip('/'))
        body = self.rfile.read(int(self.headers['Content-Length']))
        open(OUT + '/' + name + '.jpg', 'wb').write(base64.b64decode(body.split(b',', 1)[1]))
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *args): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
