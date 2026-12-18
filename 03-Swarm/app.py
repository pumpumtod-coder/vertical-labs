from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, socket, os
from redis import Redis, RedisError

db = Redis(host=os.getenv("REDIS_HOST", "db"), socket_connect_timeout=2, socket_timeout=2)
class Web(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/health"):
            self.send_error(404)
            return
        try:
            if self.path == "/health":
                data = {"ok": db.ping()}
            else:
                result = db.incr("visits")
                data = {"project": "Клуб «Вертикаль»", "replica": socket.gethostname(), "visits": result}
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(200)
        except RedisError:
            body = b'{"error":"redis unavailable"}'
            self.send_response(503)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0",8000), Web).serve_forever()
