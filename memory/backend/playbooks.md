# 服务端可复用打法（P）

### P-001 Sublime Text 插件无 GUI 单测
- 适用: 开发/验收 Sublime Text 3/4 Python 插件，且当前环境没有可自动化的 ST GUI
- 步骤:
  0. 先确认 ST 版本与插件宿主版本：看进程 `plugin_host-X.Y`；不要假设是 3.8（本机 Build 4215 为 Python 3.14），代码保持保守兼容
  1. 测试里构造 `sublime` / `sublime_plugin` 的 `types.ModuleType` stub：`Region`（begin/end/empty）、`status_message`、`TextCommand.__init__`
  2. 注入 `sys.modules`，把包根加入 `sys.path`，再导入插件模块
  3. 用 FakeView 实现 `sel/substr/size/replace`，覆盖整文件、首个非空选区、异常不改 buffer、状态消息
  4. 抽象基类不要以 `Command` 结尾，否则 ST 会把它注册成可调用命令
  5. GUI 只保留手动冒烟清单（命令面板出现、Console 无异常、一次 undo）
- 验证: 64 个用例 + 真机 ST Build 4215 冒烟（一次 undo、选区、非法输入/溢出不改 buffer、SQL 幂等）通过；宿主实测 Python 3.14，代码保持 3.8 兼容
- 来源: task:20261212-json-sql-format · 2026-12-12

### P-002 编辑器命令：语法优先、内容兜底
- 适用: 一个命令需要按当前文件语法或内容选择实现（JSON / SQL，未来扩展 XML、YAML）
- 步骤:
  1. 先用 `view.match_selector(0, "source.json")` / `"source.sql"` 做 scope 判定（前缀匹配，`source.json.comments` 也能命中）
  2. 再用 `view.settings().get("syntax", "").lower()` 含 `json`/`sql` 兜底
  3. 都没有时，对**实际要处理的文本**（选区优先，否则整 buffer）做内容检测：纯空白 → NothingToFormat；`{`/`[` 开头 → JSON（非法也交给 JSON 报错）；`json.loads` 成功（含标量）→ JSON；SQL 分词含关键字 → SQL；否则抛带消息的自定义异常
  4. 把待处理文本传给 `_get_transform(source)`，复用选区/替换/错误处理，不复制逻辑
  5. 状态栏优先用异常消息，空消息回退通用文案
  6. 测试 stub 给 FakeView 补 `match_selector` 与 `settings`
- 验证: 75 tests + 真机 ST Plain Text JSON/SQL/随机文本
- 来源: task:20261212-format-document · 2026-12-12；20261212-temp-buffer-detect 补充内容兜底

### P-003 rusqlite 执行带 PRAGMA 的 migration
- 适用: Rust + rusqlite 项目初始化 SQLite schema
- 步骤:
  1. migration 文件保留 `PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;`
  2. `conn.execute_batch(include_str!("../migrations/001_init.sql"))` 一次执行
  3. 连接建立时再单独执行 `PRAGMA foreign_keys=ON`（PRAGMA 是 per-connection）
  4. 用 `meta.schema_version` 记录版本，migration 用 `CREATE TABLE IF NOT EXISTS`
- 验证: `cargo test`；`sqlite3 db 'PRAGMA journal_mode'` 为 `wal`
- 来源: task:20261212-v0-cli · 2026-12-12

### P-004 clap 全局参数放在子命令后面
- 适用: Rust clap CLI 的 `--json`/`--db` 这类全局开关
- 步骤:
  1. `#[arg(long, global = true)]` 声明
  2. 集成测试同时覆盖 `cs --json today` 与 `cs today --json`
  3. 子命令位置参数之后也要能解析（如 `cs decide D-X a --json`）
- 验证: `tests/cli.rs` 中 decide/audit/report 使用尾置 `--json` 通过
- 来源: task:20261212-v0-cli · 2026-12-12

### P-005 项目 onboarding 模板：status 与 state.summary 必写
- 适用: 用 CLI 注册新项目 / 生成 project.json
- 步骤:
  1. 先看 `cs project add --help`：没有 `--status`，status 只从 `--file` 读取，缺省 active
  2. active 项目必须写非空 `state.summary`，否则 doctor 报错
  3. 模板同时写 `status`、`phase`、`autonomy`、`risk_caps`、`envelope`、`state.summary`
  4. 注册后跑 `cs doctor --json`，有 error 原样报告
- 验证: 临时 DB 正常 add + doctor ok；无 summary 的 active 项目被 doctor 报错
- 来源: task:20261212-portfolio-onboarding · 2026-12-12

### P-006 上报模板改动要同时走查 0 卡与 1–3 卡
- 适用: 给 agent 协议 / CLI 写 JSON 上报模板
- 步骤:
  1. 0 卡 status-only 用 stdin dry-run：`cs report --file - --dry-run --json`，payload 只需 `project_id/status/summary/decisions:[]`
  2. 1–3 卡用完整模板 dry-run，再实际写入
  3. 临时 DB 用 `PORTFOLIO_DB` 隔离，结束后清理
  4. 验证 `doctor` 无 error、`decisions` open→decided 链路
- 验证: 0 卡 `would_accept=[]`；1 卡 `accepted`；doctor errors=[]
- 来源: task:20261212-team-reporting · 2026-12-12

### P-007 本地 HTTP facade 复用 CLI
- 适用: 本地单用户 cockpit / 薄 HTTP 层
- 步骤:
  1. serve 内用 `current_exe` 调当前 binary 的 `--json` 子命令
  2. 显式透传 `--db`，避免 `PORTFOLIO_DB` 干扰
  3. 解析 stdout JSON；错误映射 HTTP status；不复制业务校验/事务
  4. 页面写操作只允许当次展示的批内 decision
- 验证: 65 tests；HTTP 200/400/403/409；CLI 与页面语义一致
- 来源: task:20261212-portfolio-cockpit · 2026-12-12

### P-008 本地 server 随机端口与 CSRF
- 适用: 支持 `--port 0` 的本地 server
- 步骤:
  1. bind 后用实际端口做 Host 白名单与 URL 输出
  2. 启动期生成 CSRF token，一次性 replace 注入静态 HTML
  3. POST 校验 `X-CSRF-Token`；Host 只允许 127.0.0.1/localhost
- 验证: port 0 测试；`Host: evil.example` 403；缺 token 403
- 来源: task:20261212-portfolio-cockpit · 2026-12-12

### P-009 从 state_json 派生只读字段集中兜底
- 适用: 查询层从 JSON state 派生 agents/计数/时间
- 步骤:
  1. `filter(is_array)` 后再取/计数
  2. 缺失分别回落 `current_work=null`、`agents=[]`、`reported_at=null`、`agents_running=0`
  3. 前端只消费稳定形状，不各自处理 null/非数组
- 验证: today 默认值与 agents_running 测试；71 tests
- 来源: task:20261212-cockpit-project-data · 2026-12-12

### P-010 时间敏感功能用入口 env 注入时钟
- 适用: 测试需要固定 now 的 CLI
- 步骤:
  1. 在 `now()` 入口读 `PORTFOLIO_NOW`（RFC3339）；未设置走真实时钟
  2. 业务函数不层层传 now；窗口判断暴露纯函数单独测
  3. 测试按 case 设 env；不改变生产默认行为
- 验证: due before/decision/audit/after 组合；82 tests
- 来源: task:20261213-m1-reminders · 2026-12-13

## 模板

### P-011 <名称>
- 适用:
- 步骤:
- 验证:
- 来源:
