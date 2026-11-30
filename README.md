# 萌芽岛 · Python 闯关实验室

从一颗蛋开始，通过亲手编写 Python，养育宠物、探索世界，最终独立完成一个可以部署的应用。面向第一次接触编程的人，不需要 Java 或其他语言基础。

> 当前版本：第一章原型，包含 5 个可玩的关卡。完整课程仍在建设中，尚无在线试玩地址。

## 第一次使用：照着做就可以

你需要一台电脑、能联网的浏览器，以及 Miniconda。Conda 会帮这个项目准备独立的 Python 环境，现在只需复制命令，不必先学习它。

### 1. 安装 Miniconda

如果已经安装，可以跳过。否则打开 [Miniconda 官方安装说明](https://www.anaconda.com/docs/getting-started/miniconda/install)，选择适合电脑系统的版本，按照提示安装。

Windows 安装后，在开始菜单搜索并打开 **Anaconda Prompt / Miniconda Prompt**，后面的命令都在这个窗口输入。macOS、Linux 使用完成 Conda 初始化的终端。

### 2. 打开项目文件夹

从 [GitHub 仓库](https://github.com/yipengup/python-pet-lab) 点击 **Code → Download ZIP**，解压到自己选择的目录。

Windows 示例：假设解压后的项目位于 `C:\Projects\Python\python-pet-lab`，在 Prompt 输入：

```bat
cd /d C:\Projects\Python\python-pet-lab
```

请将上面的路径替换成实际解压路径，确保这个目录中有 `environment.yml`。macOS、Linux 使用 `cd "你的实际项目路径"`。

### 3. 第一次准备环境

逐行输入，每一行按回车：

```sh
conda env create -f environment.yml
conda activate python-pet-lab
python app.py
```

第一条只需要在首次使用时执行，下载环境可能需要几分钟。如果询问是否继续，输入 `y` 并回车。第二条进入项目环境，第三条启动游戏。

### 4. 打开网页，开始冒险

在浏览器地址栏输入：**http://127.0.0.1:8000**

保留刚才的命令窗口。网页左边是伙伴和关卡，中间是代码编辑区，右边是任务与提示。先点击“运行代码”，再尝试修改引号里的文字。无需账号。

首次运行代码会联网下载 Python 浏览器运行时，可能需要稍等。请确保可以访问 `cdn.jsdelivr.net`。当前版本不保证离线可用；网页内 Python 与 Conda 的本地 Python 是两个独立运行环境。

### 5. 下次怎么打开？怎么关闭？

每次重新打开 Prompt 后，输入：

```bat
cd /d C:\Projects\Python\python-pet-lab
conda activate python-pet-lab
python app.py
```

其他电脑请换成实际路径，macOS、Linux 的 `cd` 不需要 `/d`。然后访问同一个网页地址即可。

结束时，在命令窗口按 **Ctrl+C**。学习进度和每关代码保存在当前浏览器；换电脑、换浏览器、换地址或端口不会自动同步。可以用网页右上角“导出存档”，以后“导入存档”继续。别把唯一存档放进 Git。

## 第一章体验升级

森林伙伴现在采用顶部横向场景，下方为关卡地图、代码编辑器和任务手册。点击场景右上角“收起场景”可切换为紧凑的伙伴状态栏，名字、心情和运行反馈仍然可见；展开/收起偏好会自动保存。

场景采用项目内原创 SVG 和 CSS 动画，无需新增依赖。蛋会轻轻晃动，孵化后的小精灵会呼吸、眨眼、摇耳朵；运行代码、出错、命名、早餐与身份卡都有对应反馈。点击伙伴可以摸摸它，完成身份卡挑战会获得小围巾。每关的纪念物会随通关点亮。

- `name`、`mood` 和 `berries` 的实际运行结果会反映到伙伴场景，并保存在个人存档中。莓果支持 0～999999，超过 12 颗只绘制前 12 颗，并标明实际数量，避免大量元素拖慢页面。
- “重看孵化”可重播演出；演出中的“跳过演出”立即返回待机，代码结果和进度不受影响。
- “减少动态”会关闭场景动画，并记住偏好；也尊重系统的减少动态设置。
- 已完成第一章的旧存档可以继续使用，纪念物和围巾按原有进度恢复，不需要重新通关。旧存档没有记录心情和莓果时，重新运行相关代码即可更新。
- 更新后如仍显示旧画面，可按 `Ctrl+F5` 强制刷新；不要清理浏览器存档。

## 第一章能学到什么？

| 关卡 | 你做的事 | 知识 |
| --- | --- | --- |
| 蛋里的声音 | 向宠物问好 | 输出、字符串、引号 |
| 一个特别的名字 | 为伙伴起名 | 变量、赋值、注释 |
| 莓果早餐 | 计算早餐数量 | 数字、加法 |
| 今天的心情 | 自己编写两行代码 | 独立应用变量与输出 |
| 第一张身份卡 | 组合制作伙伴资料 | 综合挑战 |

学习节奏：先运行 → 改一改 → 读知识卡 → 独立挑战。卡住时先点提示，再考虑参考答案。每关有自由实验；通过关卡不代表已经掌握，试着解释自己的每行代码。

## 常见问题

- **提示 conda 不是命令**：Windows 请改用开始菜单里的 Anaconda Prompt / Miniconda Prompt；安装后需重新打开窗口。
- **环境已经存在**：直接 `conda activate python-pet-lab`；依赖变更后执行 `conda env update -f environment.yml --prune`。
- **conda 启动脚本无法运行**：可用 Miniconda 安装目录下的 `python.exe` 执行 `-m conda run -n python-pet-lab --no-capture-output python app.py`。例如默认 Windows 安装路径为 `%USERPROFILE%\miniconda3\python.exe`；请按自己的安装位置调整。
- **网页打不开**：确认命令窗口还在运行，并访问 `http://127.0.0.1:8000`，不要双击 `index.html`。
- **8000 端口被占用**：执行 `python app.py --port 8001`，访问 `http://127.0.0.1:8001`。不同端口有独立的浏览器存档，请先导出再导入。
- **Python 加载失败**：检查网络能否访问 `cdn.jsdelivr.net`，再点运行。游戏默认给运行时最多 120 秒加载时间。
- **代码一直运行**：点击“停止”。每次代码执行上限 10 秒，输出上限 12000 字符，修改后可重试。
- **出现红色或英文错误**：看错误最后一行和 `adventure.py` 的行号，再参考中文提示；错误是学习材料，不会扣分。

## 从入门到实战的计划

当前只完成第一章。后续按顺序建设：互动与输入 → 条件判断 → 循环 → 函数 → 背包与字典 → 文件存档与异常 → 模块与类 → 本地工程与测试 → Web、数据库与部署。后期让学习者逐步实现游戏自身的功能，并可带走代码。

暂不提供账号、联机、付费、排行榜和服务器执行用户代码。

## 给开发者与贡献者

启动只依赖 Python 标准库，无需 Node.js 或 pip。Python 环境由 `environment.yml` 管理；前端运行时固定使用 [Pyodide 0.27.7](https://pyodide.org/en/0.27.7/usage/webworker.html)，通过 CDN 加载并运行于独立 Web Worker。

```text
app.py                  本地网页服务，仅绑定 127.0.0.1
environment.yml         Conda 环境
web/index.html          游戏页面
web/style.css           响应式布局与宠物场景
web/app.js              交互、进度、导入导出
web/stage.mjs           伙伴场景与动画控制
web/world.svg           原创森林插画
web/worker.js           真实 Python 执行与运行限额
web/checker.py          教学验收逻辑
web/lessons.json        剧情、目标、示例、提示与参考解法
tests/test_project.py   课程验收与 HTTP 检查
docs/DESIGN.md          产品边界和后续路线
```

项目使用 Python 3.11。`environment.yml` 用于跨平台创建环境；`conda-win-64.lock.txt` 记录本次 Windows x64 环境的精确依赖。需要复现时可用 `conda create -n python-pet-lab --file conda-win-64.lock.txt`，无需修改全局 Conda 设置。

运行检查：

```sh
python -m unittest discover -s tests -v
```

开发者如已安装 Node.js，还可执行场景状态检查（学习者无需安装 Node.js）：

```sh
node --test tests/test_stage.mjs
```

新增课程时，让每关聚焦少量知识，包含目标、知识卡、逐级提示、参考解法和迁移挑战；增加对应验收与测试。验收用于教学反馈，不是防作弊系统。

服务端不执行用户代码，也不接收学习存档。Worker 隔离有助于停止循环、保护页面响应，但不等于恶意代码安全沙箱；Python 可访问浏览器提供的部分能力。不要在其中运行来历不明的代码。公开托管前应另行评估同源数据隔离、资源限制和 CDN 依赖；当前不适合存放账号令牌或敏感信息。

项目未附开源许可证，公开复用许可仍需项目所有者确定。欢迎通过 GitHub Issue 反馈学习过程中遇到的问题。

## 本次验证（2026-11-30）

已在项目 Conda Python 3.11 环境通过 6 项单元及 HTTP 测试，前端 JavaScript 通过语法检查。浏览器实测通过：第一关真实 Python 输出与孵化、第二关命名、NameError 中文解释、无限循环 10 秒自动终止、刷新后恢复进度与代码。导入导出提供了实现和格式校验，尚未完成浏览器端往返测试；移动端布局尚待设备实测。

### 第一章体验升级验证

升级后通过 7 项 Python/HTTP 检查与 4 项 Node.js 场景状态检查。浏览器验证了实际 Python 驱动的孵化、5/7 颗莓果变化、身份卡与围巾解锁、中文错误反馈、停止运行后恢复互动、重看/跳过演出、减少动态偏好、刷新后的宠物资料恢复，以及 390px 宽度下的布局检查。手机真机和不同浏览器仍需后续试玩反馈。
