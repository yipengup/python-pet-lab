# 萌芽岛 · Python 闯关实验室

通过编写 Python 孵化和照顾森林伙伴，从第一行代码逐步走向自己的本地应用。面向零基础学习者，包含 **10 章、50 个网页关卡**，以及配套实战手册和毕业参考项目。

## 下载与启动

1. 安装 [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install)。
2. 在 [GitHub 仓库](https://github.com/yipengup/python-pet-lab) 点击 **Code → Download ZIP**，解压。
3. Windows 打开 **Anaconda Prompt / Miniconda Prompt**，进入解压后包含 `environment.yml` 的目录：

```bat
cd /d "你的项目目录"
```

macOS、Linux 在已初始化 Conda 的终端中使用 `cd "你的项目目录"`。

首次使用，逐行执行：

```sh
conda env create -f environment.yml
conda activate python-pet-lab
python app.py
```

打开 **http://127.0.0.1:8000** 开始学习，保留命令窗口。首次运行网页代码需要联网下载 Python 运行时，请确保能够访问 `cdn.jsdelivr.net`。无需安装 Node.js 或额外的 pip 依赖。

以后启动，只需进入项目目录后执行：

```sh
conda activate python-pet-lab
python app.py
```

按 **Ctrl+C** 停止服务。8000 端口被占用时，可用 `python app.py --port 8001`，然后访问对应端口。更新项目后，请重启服务并在网页按 **Ctrl+F5** 刷新。

## 学习路线

| 章节 | 学习内容 |
| --- | --- |
| 1. 神秘的蛋 | 输出、变量、数字 |
| 2. 第一次相处 | 输入、字符串、类型转换 |
| 3. 学会照顾 | 条件判断与布尔值 |
| 4. 一起生活 | 循环、累加与退出条件 |
| 5. 掌握技能 | 函数、参数、返回值与作用域 |
| 6. 收拾行囊 | 列表、字典与推导式 |
| 7. 留下记忆 | 文件、JSON、异常与生成器 |
| 8. 宠物世界 | 模块、类、组合与类型标注 |
| 9. 走出游戏 | 本地环境、命令行、测试、日志与 Git |
| 10. 建造小镇 | HTTP、SQLite、API 与部署演练 |

每关提供剧情、目标、知识卡、提示和自由实验。建议先自己尝试，再逐级查看提示；修改输入，观察同一段程序如何处理不同情况。

使用 `input()` 的关卡，需要在代码下面的“准备回答”中填写内容，再运行。网页文件练习每次使用新的临时目录，配套文件会重建，不会直接读写你电脑上的文件。

通关进度、回答和代码草稿保存在当前浏览器，可用右上角“导出存档 / 导入存档”备份和迁移。不同浏览器、地址或端口的进度独立，不会自动上传 GitHub。

## 本地实战

**第一次下载后不知道怎么开始？先解压，从项目根目录打开 `practice/START_HERE.html`。** 离线手册会带你确认目录、准备环境、运行作品、完成第一次修改，并逐步验证 JSON 存档实验。

网页练习后，从关卡中的“打开实战手册”继续，或直接阅读 [本地实战说明](practice/README.md)。完整参考作品位于 `practice/`，包含宠物规则、命令行、HTTP API、网页界面、SQLite 持久化和测试。

在项目根目录、同一个 Conda 环境中执行：

```sh
python -m practice.petworld init --name 小芽
python -m practice.petworld serve
```

打开 **http://127.0.0.1:8010** 体验毕业应用。教学游戏与毕业应用相互独立，学习存档不会自动导入。

游戏内也可点击“下载毕业项目”，获得可独立运行的源码 ZIP，内附环境配置、说明和测试。

实战修改保存在本地，程序不会自动提交或推送代码。个人数据库位于 `practice/data/`，已配置 Git 忽略。网页通关只代表当前练习通过；本地实战需要亲自完成运行、测试、持久化与交付验收。


## 初级通关后：进阶实战

教学主页点击“进阶实战 · 六关远征”，或访问 **http://127.0.0.1:8000/advanced.html**。
离线打开 `practice/ADVANCED.html` 也可完整阅读。六关依次练习时间与状态、商店事务、
随机探索、性格组合、API 校验和作品交付；每关有需求、验收、分级提示及折叠参考答案。

在项目根目录、已激活的 Conda 环境中，先生成自己的第一关：

```sh
python -m practice.advanced workshop --stage time
python -m unittest exercises.advanced_time.test_time -v
```

初始测试出现 NotImplementedError 是预期起点。编辑 `exercises/advanced_time/rules.py` 的
`advance_time`，通过后运行 `python -m exercises.advanced_time serve --port 8012` 体验自己的实现。
各关使用独立副本，生成器不会覆盖已有练习；手动学习记录与初级进度独立。
完整参考小镇使用 `python -m practice.advanced serve`，端口 **8011**，与初级存档分开。
进阶手册、参考实现及生成器均包含在“下载毕业项目”的 ZIP 中，详见 [进阶说明](practice/advanced/README.md)。
