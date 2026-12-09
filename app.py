"""Local static server. Learner Python is never executed by this server."""
import argparse
import io
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parent / "web"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] == "/downloads/practice.zip":
            buffer = io.BytesIO()
            project = WEB_ROOT.parent
            with zipfile.ZipFile(buffer,"w",zipfile.ZIP_DEFLATED) as archive:
                for path in sorted((project/"practice").rglob("*")):
                    relative = path.relative_to(project)
                    if path.is_file() and path.suffix in (".py",".html",".md") and "data" not in relative.parts and "__pycache__" not in relative.parts:
                        archive.write(path,relative.as_posix())
                archive.write(project/"environment.yml","environment.yml")
                archive.write(project/"practice/README.md","README.md")
                archive.writestr(".gitignore","__pycache__/\npractice/data/\n*.sqlite3\nexercises/*.json\n")
                archive.write(project/"practice/Dockerfile","practice/Dockerfile")
                archive.writestr(".dockerignore","**/__pycache__/\npractice/data/\n")
            body = buffer.getvalue()
            self.send_response(200)
            self.send_header("Content-Type","application/zip")
            self.send_header("Content-Disposition",'attachment; filename="python-pet-town.zip"')
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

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
