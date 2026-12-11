import argparse
import logging
from pathlib import Path
from .rules import PERSONALITIES
from .server import create_server
from .store import get_pet, init_db


def make_workshop(stage):
    """Copy an independent exercise; never overwrite an existing attempt."""
    source = Path(__file__).resolve().parent
    target = Path.cwd() / "exercises" / ("advanced_" + stage)
    if target.exists():
        raise ValueError(f"目录已存在，保留你的练习：{target}")
    files = {}
    for path in source.iterdir():
        if path.suffix not in (".py", ".html", ".md"):
            continue
        text = path.read_text(encoding="utf-8")
        if path.name == "index.html":
            text = text.replace("进阶实战 · 独立参考小镇", "进阶实战 · 你的 " + stage + " 练习")
            text = text.replace("这是完整参考实现。练习副本请用 8012 端口打开。", "这里使用你当前练习副本的规则与独立存档。")
        text = text.replace("from practice.advanced.", f"from exercises.advanced_{stage}.")
        start = f"# workshop:{stage}:start"
        lines = text.splitlines(keepends=True)
        output, skipping = [], False
        for line in lines:
            if line.strip() == start:
                indent = line[:len(line) - len(line.lstrip())]
                output.append(indent + f'raise NotImplementedError("请实现 {stage} 关的这一段规则")' + "\n")
                skipping = True
            elif line.strip() == f"# workshop:{stage}:end":
                skipping = False
            elif not skipping:
                output.append(line)
        files[path.name] = "".join(output)
    target.mkdir(parents=True)
    for name, text in files.items():
        (target / name).write_text(text, encoding="utf-8")
    print(f"已创建：{target}")
    module = f"exercises.advanced_{stage}"
    test = "test_" + stage if stage != "release" else "test_release"
    print(f"先运行测试：python -m unittest {module}.{test} -v")
    print(f"网页启动：python -m {module} serve --port 8012")
    print("前五关初始测试失败是预期结果；按进阶手册实现后再次运行。")


def main():
    parser = argparse.ArgumentParser(description="萌芽岛进阶小镇：六关实战参考与独立练习")
    parser.add_argument("--db", type=Path, default=Path(__file__).resolve().parent / "data" / "town.sqlite3")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="创建独立进阶存档；已有存档不覆盖")
    init.add_argument("--name", default="小芽")
    init.add_argument("--personality", choices=PERSONALITIES, default="gentle")
    commands.add_parser("show", help="结算经过的时间并查看状态")
    serve = commands.add_parser("serve", help="启动进阶参考小镇")
    serve.add_argument("--port", type=int, default=8011)
    workshop = commands.add_parser("workshop", help="在当前项目根目录生成独立练习副本")
    workshop.add_argument("--stage", choices=("time", "shop", "explore", "personality", "api", "release"), default="time")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        if args.command == "workshop":
            make_workshop(args.stage)
            return
        init_db(args.db, getattr(args, "name", "小芽"), getattr(args, "personality", "gentle"))
        if args.command == "serve":
            with create_server(args.db, args.port) as server:
                print(f"打开 http://127.0.0.1:{server.server_port}，按 Ctrl+C 停止", flush=True)
                server.serve_forever()
        else:
            import json
            print(json.dumps(get_pet(args.db), ensure_ascii=False, indent=2))
    except KeyboardInterrupt:
        print("小镇已停止，下次回来会结算离线时间。")
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
