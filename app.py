"""Local static server. Learner Python is never executed by this server."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parent / "web"


class Handler(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(404, "Directory listing disabled")

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description="Python 宠物闯关实验室")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    handler = partial(Handler, directory=str(WEB_ROOT))
    try:
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            print(f"打开浏览器访问 http://127.0.0.1:{args.port}", flush=True)
            print("按 Ctrl+C 停止游戏服务。", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        print("\n下次见，小岛会等你回来。")
    except OSError as exc:
        parser.exit(1, f"无法启动：{exc}。可以尝试 python app.py --port 8001\n")


if __name__ == "__main__":
    main()
