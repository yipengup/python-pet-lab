"""A small learning HTTP service. It never executes submitted Python code."""
import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .store import get_pet, events, act, init_db

LOGGER = logging.getLogger(__name__)


def create_server(path, host="127.0.0.1", port=8010):
    init_db(path)
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, value):
            body = json.dumps(value, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self.reply(200, {"status":"ready"})
            elif self.path == "/api/pet":
                self.reply(200, get_pet(path))
            elif self.path == "/api/events":
                self.reply(200, events(path))
            elif self.path in ("/", "/index.html"):
                body = Path(__file__).with_name("index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.reply(404, {"error":"没有这条路线"})

        def do_POST(self):
            if self.path != "/api/actions":
                self.reply(404, {"error":"没有这条路线"})
                return
            # Same-origin browser calls use JSON; reject cross-origin HTML form submissions.
            if self.headers.get_content_type() != "application/json":
                self.reply(415, {"error":"请发送 application/json"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    self.reply(413, {"error":"请求大小应为 1～4096 字节"})
                    return
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict) or type(payload.get("action")) is not str:
                    raise ValueError("缺少文字类型的 action")
                self.reply(200, act(path, payload["action"]))
            except (ValueError, UnicodeDecodeError) as error:
                self.reply(400, {"error":str(error)})
            except Exception:
                LOGGER.exception("Action failed")
                self.reply(500, {"error":"服务暂时无法处理行动"})

        def log_message(self, format, *args):
            LOGGER.info(format, *args)
    return ThreadingHTTPServer((host, port), Handler)
