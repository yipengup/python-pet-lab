# 萌芽岛 · 进阶小镇

六关进阶课程的完整参考实现，使用 Python 标准库。初级 petworld 不受影响。
从项目根目录打开 `practice/ADVANCED.html` 阅读离线课程；教学网站入口为 `/advanced.html`。

## 先开始自己的第一关

在包含 environment.yml 和 practice 文件夹的项目根目录、激活 python-pet-lab 环境后：

```sh
python -m practice.advanced workshop --stage time
python -m unittest exercises.advanced_time.test_time -v
```

初始出现 NotImplementedError 是预期结果。编辑 `exercises/advanced_time/rules.py` 中的
`advance_time`，根据手册需求实现，再运行相同测试。不要直接复制答案覆盖自己的练习。
通过后运行 `python -m exercises.advanced_time serve --port 8012`，打开 http://127.0.0.1:8012。

后续 stage 为 shop、explore、personality、api、release。各自生成 `exercises/advanced_<stage>`，
是独立练习副本：当前关目标函数留空，其他关提供参考基础。生成器拒绝覆盖已有目录，保留你的代码。
不会自动把上一关的改动合并到下一关。最后可在 release 副本中整合自己的设计。
`python -m unittest exercises.advanced_shop.test_shop -v` 等命令只验证当前关；
`python -m unittest discover -s exercises/advanced_shop -t . -v` 验证该副本的全部行为。

## 需要对照时再启动完整参考小镇

```sh
python -m practice.advanced init --name 小芽 --personality gentle
python -m practice.advanced serve
```

打开 http://127.0.0.1:8011，保留终端，Ctrl+C 停止。默认参考存档为
`practice/advanced/data/town.sqlite3`，练习副本存档则在各自目录下的 `data/town.sqlite3`。
与初级 8010 小镇、网页学习进度相互独立。重复 init 不会覆盖伙伴。
体验其他性格时，在子命令前指定新数据库，例如：

```sh
python -m practice.advanced --db practice/advanced/data/curious.sqlite3 init --personality curious
python -m practice.advanced --db practice/advanced/data/curious.sqlite3 serve --port 8013
```

每满 30 分钟，温柔/好奇伙伴饥饿 +5，悠闲 +3，所有伙伴体力 −2；
最多产生 24 小时的变化，余量保留，刷新与重启不会重复结算。
不会死亡或丢失伙伴，随时可以休息恢复。每次读取状态或执行行动时按需结算，无后台定时线程。
不必真正等待，测试传入固定 now。纯规则以外不要修改系统时间或真实存档来测试。

## 验证参考实现

```sh
python -m unittest discover -s practice/advanced -t . -v
```

测试使用临时数据库和受控随机数，不会碰个人存档。无需安装 pytest、Node 或 pip 依赖。

## 接口与文件

- rules.py：时间、道具、探索、性格的纯规则。
- store.py：SQLite 状态与日记；时间结算和行动在同一个事务内完成，失败整体回滚。
- server.py：GET /health、/api/pet、/api/events、/api/catalog；POST /api/actions。
- index.html：独立网页，图标内嵌；错误使用 error.code 和 error.message。
- __main__.py：启动与练习生成入口。

POST 示例为 `{"action":"buy","item":"berry"}`，或 `{"action":"explore"}`。
时间以 Unix 整数秒保存，日记在页面上转为本地时间。
服务固定监听本机地址，是教学项目；面向公网需要另行实现认证、部署配置和生产服务。
项目不会自动提交代码或学习进度。生成副本及离线课程也包含在毕业源码 ZIP 中。
