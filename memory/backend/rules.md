# 服务端硬规则（R）

### R-001 契约先行
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 新增或修改对外接口
- 规则: 先写清路径、入参出参、错误码、分页、幂等、鉴权，再写实现
- 反例: 先写代码，前端联调时才发现字段名和错误语义不一致
- 验证: 契约文件存在，前端可据此独立开工

### R-002 事务内不做外部 IO
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 在数据库事务中准备调用 HTTP/RPC/消息队列
- 规则: 先落库或写 outbox，事务提交后再调用；失败走补偿
- 反例: 事务未提交时同步调用第三方，连接池被拖满
- 验证: code review 检查事务边界；超时/失败集成测试

### R-003 数据变更必须有迁移和回滚
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 改表结构、索引、数据
- 规则: 提供向前迁移、回滚方案、数据量评估；大表变更说明锁与耗时
- 反例: 直接改 ORM 模型，生产环境手工补列
- 验证: 迁移脚本可执行；回滚步骤被演练或明确标注风险

### R-004 写接口定义幂等与重试语义
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 创建/支付/扣减等写操作
- 规则: 定义幂等键、重复请求行为、超时后客户端如何重试
- 反例: 网络超时后客户端重试，产生两笔订单
- 验证: 重复请求测试返回一致结果

### R-005 日志与错误信息不含敏感数据
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 打日志、返回错误
- 规则: 不记录密钥、令牌、密码、完整证件/银行卡/手机号；错误对调用方不暴露内部细节
- 反例: 把请求体整段打进日志
- 验证: 抽查日志与错误响应

### R-006 性能优化前先测量
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 准备加缓存、改索引、并行化
- 规则: 先有基线数据（耗时/QPS/慢查询），优化后对比；没有测量不做「优化」
- 反例: 凭感觉加缓存，引入一致性问题却没有收益
- 验证: 前后指标对比记录在交付单

### R-007 格式化器输出必须幂等
- 状态: active
- 来源: task:20261212-json-sql-format · 2026-12-12
- 触发: 设计/实现任何文本格式化器（JSON、SQL、代码）
- 规则: 输出空白只由 token 序列决定；源空白最多保留必要的邻接位（如 `(` 前是否有空格），并保证该位能从输出再次读回
- 反例: 按「前一个 token 是否关键字」决定空格，`LEFT(name, 3)` 首轮变成 `LEFT (name, 3)`，二轮又变
- 验证: `format(format(x)) == format(x)` 覆盖多组样本（字符串、注释、括号、连续 AND）

### R-008 歧义空格用源邻接位，不用 token 类型
- 状态: active
- 来源: task:20261212-json-sql-format · 2026-12-12
- 触发: 两个 token 之间是否加空格依赖上下文
- 规则: 记录源文本中该位置是否有空白，只用这一位决定；不要用 token 类型或关键字表推断
- 反例: 函数名恰好是关键字（`LEFT(name, 3)`）被误判为子句关键字而加空格
- 验证: `count(*)`、`LEFT(name, 3)`、`INSERT INTO t (a, b)`、`IN (1, 2)` 用例

### R-009 严格 JSON 入口拒绝所有非有限数
- 状态: active
- 来源: task:20261212-json-overflow · 2026-12-12
- 触发: 解析/格式化 JSON，且输出必须是合法 JSON
- 规则: 同时设置 `parse_constant`（拦截 `NaN`/`Infinity`/`-Infinity` 字面量）与 `parse_float`（`float(value)` 后 `math.isfinite` 校验数值溢出）；任何非有限数抛 `ValueError`，命令层不改 buffer
- 反例: 只设 `parse_constant`；`1e999` 被解析为 inf，`json.dumps` 输出非法的 `Infinity`
- 验证: `1e999`/`-1e999`/嵌套拒绝；`1e308` 正常；命令层 buffer 不变；53 tests

### R-010 多态命令用钩子复用编辑逻辑
- 状态: active
- 来源: task:20261212-format-document · 2026-12-12
- 触发: 多个命令共享选区/替换/错误处理，只有 transform 不同
- 规则: 在基类抽 `_get_transform()` 钩子，子类只决定 transform；不要在子类复制 `_execute`
- 反例: 每个命令各写一份 selection/replace/error 逻辑，行为逐渐漂移
- 验证: `format_document` 复用 `_FormatBase`；64 tests + 真机 ST 分派通过

### R-011 显式语法优先，内容检测只做兜底
- 状态: active
- 来源: task:20261212-temp-buffer-detect · 2026-12-12
- 触发: 编辑器/解析器需要判断输入类型（JSON / SQL / 其他）
- 规则: 先看显式标记（scope、syntax、文件头、用户选择）；没有显式信息时，才对实际要处理的文本做内容检测；检测失败给出明确消息且不改数据
- 反例: 只看扩展名，新建临时标签直接 no-op；或反过来让内容检测覆盖用户显式设置的语法
- 验证: Plain Text 下 JSON/SQL 识别；显式 JSON + SQL 内容仍走 JSON；75 tests + 真机临时标签

### R-012 计数与结算只认当前归属
- 状态: active
- 来源: task:20261212-v0-cli · 2026-12-12
- 触发: 同一实体可能进入多个批次/队列/容器，需要计数或结算
- 规则: 结算时只处理实体当前 `batch_id`/owner 指向的容器；规划转移时从旧 planned 容器移除该实体，空容器标 skipped/删除
- 反例: 扫描所有 planned batches 结算，同一张卡让 `windows_used` 从 1 变 2
- 验证: 跨窗口重规划后 decide → `windows_used=1`；旧批 `skipped`、`decision_ids=[]`；45 tests

### R-013 Facade 不能假设只读命令无副作用
- 状态: active
- 来源: task:20261212-portfolio-skill · 2026-12-12
- 触发: 给 CLI 写交互层 / facade / skill
- 规则: 策略门禁（预算、权限、节奏）放在 facade 层显式检查；不要假设 `today`/`next` 等“读”命令不写库，也不要假设 CLI 已执行预算检查
- 反例: `cs next` 在超预算时仍返回 planned batch；facade 直接展示，5 窗预算被突破
- 验证: portfolio skill 展示前检查 `windows_used >= decision_windows`；references 注明 `today/next` 会写 planned batch

### R-014 幂等写操作先读状态再写
- 状态: active
- 来源: task:20261212-portfolio-skill · 2026-12-12
- 触发: close/commit/decide 等可能重复执行的写操作
- 规则: 先读当前状态；已处理就展示已有结果，不重复写；重复执行返回明确错误/既有记录，原样报告，不自动重试
- 反例: 第二次 `cs audit --close` 返回 ok:false；facade 若重试或伪造成功会掩盖状态
- 验证: portfolio skill 先 `cs audit --json` 看 `closed`；重复 close 原样报告

### R-015 名额检查要区分「进入 active」和「已经 active」
- 状态: active
- 来源: task:20261212-project-lifecycle · 2026-12-12
- 触发: WIP/配额/唯一性检查
- 规则: 只有非 active→active 才做总名额计数；唯一性检查（如 L1）必须排除目标自身；demo/暂停/排队是否计数要在契约写清
- 反例: resume/update 已 active 项目时把目标自己算进名额，正常操作被误拒
- 验证: 3 active + queued resume 被拒；pause 一个后 resume 成功；L1 自身更新不误拒；57 tests

### R-016 “只读”模式必须覆盖所有写路径
- 状态: active
- 来源: task:20261212-portfolio-cockpit · 2026-12-12；task:20261213-m1-reminders · 2026-12-13
- 触发: 实现 `--peek` / `--dry-run` / 只读查询
- 规则: 先列出正常命令的所有写入点（INSERT attention、upsert batches、回写 batch_id、events、meta 去重/已读状态），逐一替换为只读；用前后计数验证
- 反例: `today --peek` 仍 INSERT attention_days；`next --peek` 仍 upsert batches；`due` 写 meta 去重键
- 验证: peek/due 前后 `batches|attention_days|events|meta` 计数不变；82 tests

### R-017 交互层先恢复当前批次，再规划新批
- 状态: active
- 来源: task:20261212-portfolio-cockpit · 2026-12-12
- 触发: 批次/队列/工作流有多张卡，页面或 CLI 每次刷新都重新排序
- 规则: 先恢复 active 批次（其次最新 planned）及其剩余 open/deferred 卡；当前批全部处理后才规划新批；不要每轮重新按优先级挑项目
- 反例: 2 卡批决定第 1 张后，peek 切到另一个项目，第 2 张从页面消失
- 验证: 决定第 1 张后 peek 同批第 2 张；第 2 张后批 done 才切；HTTP 延期剩余卡 200

### R-018 可选集合字段用 Option<Vec<T>>
- 状态: active
- 来源: task:20261212-cockpit-project-data · 2026-12-12
- 触发: 需要区分「字段缺省 → 保留旧值」与「`[]` → 清空」
- 规则: 反序列化用 `Option<Vec<T>>` + `#[serde(default)]`；写库只对 `Some` 覆盖；`Vec<T>` + `default` 会把缺省变成空数组，等价清空
- 反例: `agents` 字段缺省时把旧值清空
- 验证: 缺省保留、`[]` 清空、非法 role/status 拒绝；71 tests

### R-019 可选字段缺省语义逐字段定义
- 状态: active
- 来源: task:20261213-m2-agent-reporting · 2026-12-13
- 触发: CLI/API 有可选字段，需要区分保留、清空、覆盖
- 规则: 契约逐字段写三态：缺省→保留 / 显式空→清空 / 显式值→覆盖；不要对所有字段统一「缺省保留」或「缺省清空」
- 反例: agents 缺省保留，current_work 缺省却写 null，调用方以为都保留
- 验证: checkpoint 缺省 agents 保留、`--agent` 替换、`--clear-agents` 清空；current_work 缺省 null 已文档化

### R-020 低频活动写操作不要更新「最近上报时间」
- 状态: active
- 来源: task:20261213-m2-agent-reporting · 2026-12-13
- 触发: agent start/finish 等生命周期写操作
- 规则: 区分状态报告（checkpoint/report 更新 `reported_at`）与活动日志（只改 agents/updated_at）；否则 >24h 过期检查会被活动掩盖
- 反例: agent start 刷新 reported_at，项目状态实际已陈旧
- 验证: agent start/finish 后 reported_at 不变；91 tests

### R-021 迁移必须在 `open` 也执行，不能只放在 `init`
- 状态: active
- 来源: task:20261213-v11-decision-quality · 2026-12-13
- 触发: 给已有 SQLite 库新增列/表，命令入口既有 `init` 也有 `open`
- 规则: 所有读命令都会走 `open`，因此 `open` 必须应用待迁移脚本；用 `meta.schema_version` 守护、在事务内执行 `ALTER TABLE`，并测试旧库任意命令升级与二次幂等
- 反例: 只在 `init` 跑 002，旧库执行 `today`/`report` 时读不到新列
- 验证: 001 建库后跑任意命令自动 1→2；`class`/`outcome_json` 存在；重复执行无错；110 tests

### R-022 校准比例的分母与 unknown 语义要显式定义
- 状态: active
- 来源: task:20261213-v11-decision-quality · 2026-12-13
- 触发: 统计准确率、推翻率、命中率等比例指标
- 规则: 分母为 0 输出 `null` 而不是 0；`unknown` 只统计「已记录 outcome 且推荐正确性缺失」，不要把无 outcome 混进去；准确率/推翻率/返工率都用各自明确分母；固定桶即使为空也输出，前端无需猜字段
- 反例: 无样本显示 0% 准确率；空桶缺失导致前端显示假数据
- 验证: `calibration --json` 无 outcome 时 accuracy=null；1 正确 + 1 错误 + 1 unknown 时 accuracy=0.5；空桶 accuracy=null；110 tests

### R-023 多版本迁移器每步提交后重读版本
- 状态: active
- 来源: task:20261213-m3-real-project · 2026-12-13
- 触发: 迁移脚本从 001 增加到 002、003…，入口有 init/open
- 规则: 循环找第一个 `schema_version < target` 的迁移，单独事务执行并提交，然后重读版本继续；001 含 `PRAGMA journal_mode=WAL`，不要和 ALTER 塞进同一事务；天然幂等
- 反例: 只写 `if version < 2 { 002 }`，加 003 时旧库升不到 3；多个 ALTER 放同一事务遇 WAL 行为差异
- 验证: v1→v3、v2→v3、新建 001→003；重复执行 no-op；110 tests

### R-024 启动长驻子进程要断开 stdio 才能立即返回
- 状态: active
- 来源: task:20261213-m3-real-project · 2026-12-13
- 触发: CLI `--exec` 启动 `dsh web` 等长驻进程
- 规则: spawn 时把 stdin/stdout/stderr 设为 `Stdio::null()`，只返回 pid；否则父进程管道被占用，命令看起来卡住或等待子进程退出
- 反例: `dsh web` 一直运行，`cs open --exec` 不返回
- 验证: stub 子进程 sleep 2s，CLI <1s 返回并拿到 pid；110 tests
