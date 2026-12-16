# 服务端可复用打法（P）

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

### P-007 本地 HTTP facade 复用 CLI
- 适用: 本地单用户 cockpit / 薄 HTTP 层
- 步骤:
  1. serve 内用 `current_exe` 调当前 binary 的 `--json` 子命令
  2. 显式透传存储定位参数（如 `--db`），不让环境变量覆盖调用者意图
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

### P-012 pnpm 12 的构建脚本批准
- 适用: pnpm 12 新项目安装依赖时出现 `ERR_PNPM_IGNORED_BUILDS`，或 esbuild 等需要 postinstall 的依赖没有执行
- 步骤:
  1. 确认被忽略的脚本确实来自需要的依赖（如 esbuild）
  2. 用 `pnpm approve-builds <pkg> --yes`，或把 `allowBuilds` 写进 `pnpm-workspace.yaml`（pnpm 12 不读 package.json 的 `pnpm` 字段）
  3. 提交 `pnpm-workspace.yaml`，用 `pnpm install --frozen-lockfile` 复核
- 验证: 新环境安装不再报忽略构建脚本，build/test 可复现
- 来源: task:20261216-quote-you-di · 2026-12-16

### P-013 唯一键幂等写入用原子 INSERT
- 适用: 候补邮箱、订阅等「重复提交应幂等」的唯一键写入
- 步骤:
  1. 先校验并规范化唯一键（如 trim + lowercase）
  2. 用 `INSERT OR IGNORE` 等单语句写入，让数据库 UNIQUE 约束兜底
  3. 用 `.changes > 0` 区分 201 新建与 200 已存在，不再先 SELECT 后 INSERT
- 验证: 首次 201、同键大小写/空格变体 200、重启后重复仍 200、表里只有一行
- 来源: task:20261216-quote-you-di · 2026-12-16

## 已下沉到项目知识（保留编号，勿复用）

- P-001 → `sublime-formatters/.team/knowledge/testing-playbook.md` SF-001（Sublime 插件无 GUI 单测）
- P-002 → `sublime-formatters/.team/knowledge/testing-playbook.md` SF-002（编辑器命令：语法优先、内容兜底）
- P-005 → `portfolio/.team/knowledge/backend-conventions.md` PB-005（onboarding 模板字段）
- P-006 → `portfolio/.team/knowledge/backend-conventions.md` PB-006（上报模板 0 卡与 1–3 卡走查）
- P-009 → `portfolio/.team/knowledge/backend-conventions.md` PB-007（state_json 派生字段兜底）
- P-010 → `portfolio/.team/knowledge/backend-conventions.md` PB-008（入口 env 注入时钟）

## 模板

### P-011 <名称>
- 适用:
- 步骤:
- 验证:
- 来源:
