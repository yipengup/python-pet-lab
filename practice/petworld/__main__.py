import argparse
import json
import logging
import os
from pathlib import Path
from urllib.request import Request, urlopen
from .store import init_db, get_pet, act
from .server import create_server


def main():
    parser = argparse.ArgumentParser(description="萌芽小镇：你的本地 Python 毕业项目")
    parser.add_argument("--db", default=os.environ.get("PET_DB", str(Path(__file__).resolve().parents[1] / "data" / "world.sqlite3")))
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="创建数据库，已有伙伴不会被覆盖")
    init.add_argument("--name", default="小芽")
    commands.add_parser("show", help="查看本地数据库里的伙伴")
    action = commands.add_parser("act", help="在本地数据库执行行动")
    action.add_argument("action", choices=["feed","play","rest"])
    serve = commands.add_parser("serve", help="启动 HTTP 服务")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8010")))
    client = commands.add_parser("request", help="向已启动的 HTTP 服务发送请求")
    client.add_argument("--url", default="http://127.0.0.1:8010")
    client.add_argument("--action", choices=["feed","play","rest"])
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        if args.command == "request":
            url = args.url.rstrip("/")
            request = Request(url+"/api/pet") if not args.action else Request(url+"/api/actions", data=json.dumps({"action":args.action}).encode(), headers={"Content-Type":"application/json"})
            with urlopen(request, timeout=10) as response:
                print(response.read().decode("utf-8"))
            return
        init_db(args.db, getattr(args, "name", "小芽"))
        if args.command == "serve":
            with create_server(args.db,args.host,args.port) as server:
                print(f"打开 http://{args.host}:{server.server_port}，按 Ctrl+C 停止", flush=True)
                server.serve_forever()
        else:
            result = act(args.db,args.action) if args.command == "act" else get_pet(args.db)
            print(json.dumps(result,ensure_ascii=False,indent=2))
    except KeyboardInterrupt:
        print("小镇已停止，数据仍保存在数据库中。")
    except (ValueError, OSError) as error:
        parser.exit(1,f"{error}\n")


if __name__ == "__main__":
    main()
