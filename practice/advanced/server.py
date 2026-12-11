"""Same-origin teaching API, bound to loopback by the CLI."""
import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .rules import ITEMS, PERSONALITIES, RuleError
from .store import act, events, get_pet, init_db

LOGGER = logging.getLogger(__name__)


def parse_action(payload):
    # workshop:api:start
    if not isinstance(payload, dict) or type(payload.get("action")) is not str:
        raise RuleError("请求需要文字类型的 action")
    action = payload["action"]
    if action not in ("buy", "use", "rest", "play", "explore"):
        raise RuleError("未知行动")
    allowed = {"action", "item"} if action in ("buy", "use") else {"action"}
    if set(payload) - allowed:
        raise RuleError("请求包含多余字段")
    if action in ("buy", "use"):
        if type(payload.get("item")) is not str or payload["item"] not in ITEMS:
            raise RuleError("请选择 berry 或 mushroom")
    return {"action": action, "item": payload.get("item")}
    # workshop:api:end


def create_server(path, port=8011, clock=None):
    init_db(path, now=clock() if clock else None)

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
            if self.path in ("/", "/index.html"):
                body = Path(__file__).with_name("index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == "/health":
                self.reply(200, {"status": "ready", "course": "advanced"})
                return
            if self.path == "/api/catalog":
                self.reply(200, {"items": ITEMS, "personalities": {key: value.label for key, value in PERSONALITIES.items()}})
                return
            if self.path == "/api/events":
                self.reply(200, events(path))
                return
            if self.path == "/api/pet":
                try:
                    self.reply(200, get_pet(path, now=clock() if clock else None))
                except Exception:
                    LOGGER.exception("Read failed")
                    self.reply(500, {"error": {"code": "internal_error", "message": "读取失败，请查看终端日志"}})
                return
            self.reply(404, {"error": {"code": "not_found", "message": "没有这条路线"}})

        def do_POST(self):
            if self.path != "/api/actions":
                self.reply(404, {"error": {"code": "not_found", "message": "没有这条路线"}})
                return
            if self.headers.get_content_type() != "application/json":
                self.reply(415, {"error": {"code": "content_type", "message": "请发送 application/json"}})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    self.reply(413, {"error": {"code": "body_size", "message": "请求需要 1～4096 字节"}})
                    return
                command = parse_action(json.loads(self.rfile.read(length)))
                result = act(path, **command, now=clock() if clock else None)
                self.reply(200, result)
            except (ValueError, UnicodeDecodeError) as error:
                self.reply(400, {"error": {"code": "invalid_action", "message": str(error)}})
            except Exception:
                LOGGER.exception("Action failed")
                self.reply(500, {"error": {"code": "internal_error", "message": "行动失败，请查看终端日志"}})

        def log_message(self, format, *args):
            LOGGER.info(format, *args)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
