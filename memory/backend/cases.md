# 服务端失败案例（C）

### C-001 JSON 重复 key 被静默覆盖
- 现象: 格式化后对象只剩最后一个重复 key，数据静默丢失
- 根因: `json.loads` 默认后者覆盖前者
- 正确做法: `object_pairs_hook` 检测重复并抛 `ValueError`，命令层捕获后不改 buffer
- 预防: 严格 JSON 入口显式设置 `object_pairs_hook`
- 来源: task:20261212-json-sql-format · 2026-12-12

### C-002 Python json 接受非标准常量
- 现象: `NaN` / `Infinity` / `-Infinity` 被原样输出，产生非法 JSON
- 根因: `json.loads` 默认 `parse_constant` 把三者转成 nan/inf
- 正确做法: `parse_constant` 抛 `ValueError`；命令层捕获提示且不改 buffer
- 预防: 严格 JSON 入口显式设置 `parse_constant`；数值溢出见 C-003 / R-009
- 来源: task:20261212-json-sql-format · 2026-12-12

### C-003 合法数字字面量溢出成 Infinity
- 现象: `1e999` 是合法 JSON 数字，但格式化后输出 `Infinity`（非法 JSON）
- 根因: `json.loads` 把 `1e999` 解析为 inf；`parse_constant` 只拦字面量 `NaN`/`Infinity`，不拦数值溢出
- 正确做法: `parse_float` 回调中 `float(value)` 后 `math.isfinite` 校验，非有限抛 `ValueError("Number out of range: <lexeme>")`
- 预防: R-009
- 来源: task:20261212-json-overflow · 2026-12-12

### C-004 SQLite LIKE 匹配 JSON 日期失败
- 现象: `cs audit --close` 统计当天已决策数为 0，实际当天有 decided 卡
- 根因: JSON 文本里 `decided_at` 前还有 `{`/`"`，用 `"decided_at":"2026-12-12%` 这种前缀锚定 LIKE 匹配不到
- 正确做法: 用 `json_extract(decided_json, '$.decided_at') LIKE '%2026-12-12%'`，至少用 `%date%` 两侧通配
- 预防: JSON 列的时间/状态过滤优先 `json_extract`，不要写前缀锚定的 LIKE
- 来源: task:20261212-v0-cli · 2026-12-12

### C-005 重复 audit close
- 现象: 第二次 `cs audit --close` 返回 `{"ok":false,"error":"audit already closed ..."}`，exit 1
- 根因: 每天只允许一个 daily audit；已存在时 CLI 拒绝
- 正确做法: 先 `cs audit --json` 看 `closed`/`audit`；已关闭直接展示，不重复写；错误原样报告
- 预防: R-014
- 来源: task:20261212-portfolio-skill · 2026-12-12

### C-006 语义变更让旧测试 fixture 失效
- 现象: demo L1 不再计入上限后，原「1 real L1 + demo L1」fixture 不再触发违规
- 根因: 规则语义变化，fixture 仍按旧语义构造
- 正确做法: 改 fixture 为 2 个 real L1，保留原断言意图；不要删除/弱化断言；在 handoff 说明
- 预防: 语义变更时先找依赖旧语义的 fixture，按新语义重构数据
- 来源: task:20261212-project-lifecycle · 2026-12-12

### C-007 BSD mktemp 后缀不替换
- 现象: `mktemp /tmp/foo-XXXXXX.db` 生成字面 `XXXXXX` 文件名
- 根因: macOS BSD mktemp 只替换结尾的 X；带后缀模板不展开
- 正确做法: `TMP_DIR=$(mktemp -d /tmp/foo-XXXXXX)`，DB 放目录内；或 `mktemp /tmp/foo.XXXXXX`
- 预防: 走查脚本统一 `mktemp -d`
- 来源: task:20261212-portfolio-onboarding · 2026-12-12

### C-008 批次重排导致同批剩余卡消失
- 现象: 2 卡批决定第 1 张后，页面/peek 切到另一个项目，同批第 2 张消失
- 根因: peek 每次按优先级重新规划，没有先恢复当前 active/planned 批
- 正确做法: 先恢复 active 批（其次最新 planned）及剩余 open/deferred 卡；批 done 后才规划新批
- 预防: R-017
- 来源: task:20261212-portfolio-cockpit · 2026-12-12

### C-009 macOS 没有 /bin/true
- 现象: 用 `/bin/true` 替代 osascript，命令被当成不存在，走 unavailable 分支
- 根因: macOS 是 `/usr/bin/true`，`/bin/true` 不存在
- 正确做法: 测试桩用 `/usr/bin/true`；区分 NotFound（未安装）与执行失败
- 预防: 测试前先 `command -v` 确认桩路径
- 来源: task:20261213-m1-reminders · 2026-12-13

### C-010 cargo fmt 改动无关文件
- 现象: 在 non-fmt-clean 仓库直接 `cargo fmt`，改到 due.rs/notify.rs/render.rs 等无关文件
- 根因: fmt 作用于全仓库
- 正确做法: 只格式化本次改动文件，或 fmt 后对无关文件 `git checkout --`；提交前 `git diff --stat` 复核范围
- 预防: 交付前检查 diff 是否只含本次范围
- 来源: task:20261213-m2-agent-reporting · 2026-12-13

### C-011 提醒去重键换算法后旧 key 不再匹配
- 现象: 通知去重键从「日期+窗口+kind」改为「日期+kind+集合 hash」，升级后旧 `notify.last_key` 不匹配，可能在首轮多提醒一次
- 根因: 去重键语义变化，旧状态无法映射到新集合
- 正确做法: 在升级说明标注一次性的重复提醒；hash 输入必须排序+去重，保证同集合稳定、集合变化即变
- 预防: 变更去重键时先想清楚旧状态迁移，并在升级说明标注一次性重复提醒；hash 输入排序+去重
- 来源: task:20261213-v11-decision-quality · 2026-12-13

### C-012 macOS 临时目录 canonicalize 后路径变化
- 现象: 测试用 `TempDir` 的原路径比较 workspace，实际存的是 `/private/var/...`，断言失败
- 根因: macOS 的 `/var` 是 `/private/var` 的符号链接；`canonicalize` 会解析真实路径
- 正确做法: 契约明确存储 canonical 路径；测试用 `canonicalize` 后的值比较；不要把原始路径写进断言
- 预防: 涉及路径相等时先 canonicalize 两侧
- 来源: task:20261213-m3-real-project · 2026-12-13
