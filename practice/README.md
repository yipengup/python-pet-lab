# 萌芽小镇 · 本地实战

这是 Python 闯关实验室的毕业参考作品：使用 Python 标准库实现宠物养成、命令行、HTTP API、网页界面和 SQLite 存档。建议先完成网页练习，再通过修改项目巩固所学。

## 第一次下载？从这里开始

这是一份已经能运行的参考作品。先启动、体验，再自己改一条规则，不需要立即重写整个项目。

**先解压 ZIP，从解压根目录打开 `practice/START_HERE.html`。** 这是随包提供的离线手册，包含完整操作步骤、文件示例、预期输出和失败时的排查方法。已经启动教学网站时，也可从网页中的“第一次实战从这里开始”进入同一套指引。

推荐顺序：首次启动 → JSON 文件存档实验 → 修改一次喂食规则 → 其余实验。

```text
解压目录/
├── README.md
├── environment.yml
└── practice/
    ├── START_HERE.html
    ├── examples/save_demo.py
    ├── petworld/
    └── tests/
```

终端要进入上面包含 `environment.yml` 的目录。Windows 打开 Miniconda / Anaconda Prompt，输入 `cd /d "你的解压目录"`；macOS / Linux 输入 `cd "你的解压目录"`。后续命令默认都从这里执行。JSON 小实验会单独说明何时进入 exercises 目录，以及怎样返回。

## 准备环境

下载完整仓库，或在教学游戏中下载毕业项目 ZIP 并解压。打开终端，进入同时包含 `environment.yml` 和 `practice/` 的目录。

首次使用需要安装 Miniconda 并创建环境；如果已为教学游戏创建过环境，跳过第一条命令：

```sh
conda env create -f environment.yml
conda activate python-pet-lab
```

Windows 请使用 Anaconda Prompt / Miniconda Prompt。每次打开新终端，都需要进入项目目录并激活环境。

## 启动与使用

```sh
python -m practice.petworld init --name 小芽
python -m practice.petworld show
python -m practice.petworld serve
```

终端应显示“打开 http://127.0.0.1:8010，按 Ctrl+C 停止”，一直等待是正常的，请保留该终端。打开 **http://127.0.0.1:8010**。可以喂食、玩耍和休息，页面会显示状态和最近的行动。

按 **Ctrl+C** 停止，再运行 `serve`，状态仍会保留。默认数据库为 `practice/data/world.sqlite3`；重复执行 `init` 不会覆盖已有伙伴。教学游戏的浏览器存档与此数据库独立。

`python -m practice.petworld` 表示运行包里的 `__main__.py`；`init` 是初始化子命令，`--name 小芽` 是名字参数，`show` 用来打印状态。首次初始化时通常能看到体力 50、饥饿 60、莓果 5；已有数据库则显示已有状态。

也可以直接从命令行操作：

```sh
python -m practice.petworld act feed
python -m practice.petworld act play
python -m practice.petworld act rest
```

使用独立数据库时，将全局选项放在子命令之前，例如 `python -m practice.petworld --db practice/data/my-pet.sqlite3 init --name 小叶`。

## 第一次修改与实战顺序

先按离线手册中的“亲手修改一次喂食规则”完成一个明确目标：新增测试，把喂食降低饥饿值从 20 改为 10，再确认测试从失败变成通过。不要只读源码而不知道该改什么。

## 后续实战训练顺序

| 步骤 | 阅读与修改 | 验证目标 |
| --- | --- | --- |
| 1 | `practice/petworld/rules.py`：修改喂食或休息规则 | 数值不会越界，失败行动不修改状态 |
| 2 | `practice/tests/test_petworld.py`：为新规则增加测试 | 先看到失败，再修复使测试通过 |
| 3 | `practice/petworld/store.py`：理解参数化 SQL 与事务 | 重启后数据仍在，错误操作不写入事件 |
| 4 | `practice/petworld/__main__.py`：新增只读命令 | 能用 `--help` 理解命令及参数 |
| 5 | `practice/petworld/server.py` 和 `index.html` | 解释按钮如何触发请求、规则与数据库更新 |
| 6 | 整理启动说明，交给朋友独立运行 | 根据反馈修改，并记录代码版本 |

运行测试：

```sh
python -m unittest discover -s practice/tests -v
```

## 练习 HTTP 请求

保留正在运行的服务，另开已激活环境的终端：

```sh
python -m practice.petworld request
python -m practice.petworld request --action rest
```

| 接口 | 用途 |
| --- | --- |
| `GET /health` | 服务状态 |
| `GET /api/pet` | 宠物状态 |
| `GET /api/events` | 最近的行动记录 |
| `POST /api/actions` | 执行行动，JSON 示例：`{"action":"feed"}` |

行动支持 `feed`、`play`、`rest`。喂食消耗一颗莓果；休息恢复体力并获得一颗莓果。未知行动和错误请求返回错误，不修改状态或事件。

## 可选：容器部署演练

需要另外安装 Docker。在项目根目录执行：

```sh
docker build -f practice/Dockerfile -t python-pet-town .
docker volume create pet-town-data
docker run --rm -p 127.0.0.1:8010:8010 -v pet-town-data:/data python-pet-town
```

打开 **http://127.0.0.1:8010**。容器停止后，数据库仍保存在命名卷中。这是使用 Python 标准库 HTTP 服务器的教学应用；公开部署前需要配置适合的生产服务器、身份控制和 HTTPS。

## 毕业验收

- 他人按说明能够启动项目。
- 修改过至少一条规则，并为正常值和边界值增加测试。
- 名字包含单引号仍能保存；重复初始化不会覆盖伙伴。
- 错误请求不会修改状态；停止、重启后状态和事件仍在。
- 能解释从网页按钮、HTTP API、业务规则到数据库的完整流程。

程序不会自动提交代码到远程。个人数据库已配置 Git 忽略；提交前用 `git status` 和 `git diff` 检查范围，只提交自己的源码与文档。


## 初级通关后的六关远征

双击同目录的 `ADVANCED.html`，从独立练习副本开始。每关有需求、测试、分级提示和参考实现。
第一关命令为 `python -m practice.advanced workshop --stage time`；完整说明见 `advanced/README.md`。
初级小镇 8010、进阶参考小镇 8011、练习副本 8012 使用不同存档。
