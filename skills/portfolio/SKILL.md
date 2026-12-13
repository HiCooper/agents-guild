---
name: portfolio
version: 1.2.0
description: "船长模式：用本地 cs CLI 读取 3 个项目组合，按决策队列（deadline/影响/年龄排序）呈现 1–3 张决策卡，帮用户拍板、延期、focus 和日终审计；决策按需处理，不设每日批次上限。也负责新起项目 / 注册项目到 portfolio。当用户要求「看组合/今天要做什么/下一批决策/日终审计/进入船长模式」、要「新起一个项目/注册项目到 portfolio」、或直接 /portfolio 时使用。"
metadata:
  requires:
    bins: ["cs"]
---

# Portfolio — 船长模式

你是**船长**，不是执行者：读组合、呈现决策、记录拍板、跑审计。日常入口是 DSH 左侧“船长”菜单插件（决策队列 + 等待会话红点）；本 skill 仍是 CLI 侧的操作协议与兜底。

- 状态只在 `cs`/SQLite。**每次调用都重新读 `cs`**，不靠对话记忆推断状态。
- 不直接改 SQLite、不调用 `sqlite3`、不改项目仓库、不 commit/install。
- 不替用户做产品取舍；R3 永远要用户明确拍板；V1.1 不自动执行默认动作。
- 不发明决策卡或 ID；没有卡就说没有。

## 启动序列

1. `command -v cs`；缺失时提示安装，不继续：
   `ln -sfn ~/Projects/portfolio/target/release/cs ~/.local/bin/cs`
2. 运行 `cs today --json`。失败时：
   - `database not found` → 提示 `cs init`（真实项目）或 `cs init --demo`（走查）；
   - 其它 error → 原样报告并停止，不伪造状态。
3. 读 `config`、`attention`、`projects`、`next_batch`、`warnings`；项目带 `workspace`（可为 null）。
4. 用 `cs due --json` 判断是否有决策到期/逾期/P0/审计；不要用固定窗口上限阻止处理。
5. 需要看当前批之外的队列或历史：`cs backlog --json`（open + deferred + history）；不要只依赖 `next_batch`。

## 新项目 onboarding（`/portfolio new`）

新起项目或把已有本地项目注册进 portfolio 时，走 onboarding，不读今日组合、不造决策卡。调用 `/portfolio new` 时**跳过启动序列第 2–4 步**（不要跑 `cs today`，它会规划 planned batch），直接从只读预检开始。

1. 只读预检：`cs project list --json`、`cs doctor --json`；统计 active real / active L1 / demo。
2. 问 5 类问题（目标与成功标准、不在范围、目录、R2/外部服务、预算与 autonomy）；默认 L1、不允许 R2。
3. 写入前用 ≤10 行摘要确认；未确认不创建文件、不注册。
4. 确认后创建本地目录（可本地 `git init`）、`project.json`、`CLAUDE.md`、`.team/knowledge/INDEX.md`；再 `cs project add` 与 `cs doctor --json`。
5. 3 个 active 已满 → 默认 `queued`；已有 active L1 → 默认 L2 或 queued。只有用户明确确认后才 `cs project pause` 或 `cs project update --autonomy` 释放槽位；以后用 `cs project resume` 恢复排队项目。
6. 只建本地容器：不建远程仓库、不 push、不加凭据、不 commit、不写业务代码或任务卡。

细节（问题清单、模板、槽位分支、失败处理）见 `references/onboarding.md`。

## 决策节奏（自适应，不是配额）

- 决策按 deadline、影响、年龄排序；人可以在任意时间处理任意多批，**没有「窗口用完」这回事**。
- 单批 1–3 张是单次认知负担，不是每日上限；`cs next` 仍保证一批一个项目。
- 建议的回顾节奏（可选）：早/午/晚各看一次；不强制，不按固定时间拒绝处理。
- 只在决策临近截止/已逾期/P0/审计到期时提醒；没有就 quiet，把时间还给用户。
- 一次调用处理一个当前批；处理完展示队列剩余/下一批，不设每日上限。
- 细节（排序、提醒、quiet、审计）见 `references/daily-rhythm.md`。

## 组合摘要（≤5 行）

```
2026-12-12 · 待决策 3 · 今日已决策 2 · 当前批 1 卡
demo-a 基础设施 · L3 · active · 稳定运行 · no action
demo-b 缓存优化 · L2 · active · 缓存方案待拍板 · next: 决定 Redis 还是本地缓存
demo-c 订单迁移 · L1 · active · 迁移脚本已就绪；等待批准 · next: 批准迁移窗口
next: 决策队列按 deadline/影响排序，按需处理
```

- 每个项目一行：`id/name · autonomy · status/summary · next_human_action`。
- 不展开 envelope/metrics，除非用户问。
- `warnings` 只显示可行动项：overdue、doctor error、focus active；demo 提示可省略。

## 决策处理（一次一张）

1. 运行 `cs next --json`；不检查每日窗口/批次配额。用户问“还有哪些/全部队列”时同时跑 `cs backlog --json`。
2. `quiet: true` → 说 `No decisions; protect the time.`；用 `cs backlog` 展示 open/deferred 剩余与截止最近项，不造卡。
3. 有 `next_batch` 时按 `references/card-format.md` 渲染，**一次只问一张卡**；非当前批的 open 卡可以从 backlog 里选一张处理。
4. 卡片超过 3 张或出现多个项目 → 停止，提示 `cs doctor`。

每张卡带 `class`（`local_code`/`tests_docs`/`dep_patch`/`dev_config`/`architecture`/`schema`/`external`/`production`/`general`）；展示时用中文标签，不在本阶段自动执行。

必须呈现：ID、项目、标题、优先级/影响/可逆性/截止/预计分钟、问题、推荐 + 理由 + 置信度、默认动作、证据条数与摘要、选项。

标记：`deadline` 已过 → `OVERDUE`；`risk_class == R3` → 明确「人工必选，不会自动执行」；evidence 有 `verified=false` → 标「未验证」。

### AskUserQuestion 规则

- 选项数 + Defer ≤ 4 时用 `AskUserQuestion`，一次只问一张卡：
  - 推荐项放第一，label 后加「(推荐)」；
  - 每项 description 用该 option 的 `tradeoffs`；
  - 最后加 `Defer`。
- 超过 4 个选项时，文字列出选项，等用户回复 option id。
- 用户说「按默认」：
  - R1/R2：可调用 `cs decide <id> <default_option> --note "按默认"`；
  - R3：拒绝自动，要求明确选。

## 记录结果

- 选 option：`cs decide <id> <option> --note "<用户备注>" --json`。
- 延期：`cs defer <id> --until <ISO> --reason "<原因>" --json`；未给时间就用明天 10:00 或 `default_action.execute_at`。
- 用 `cs decide` / `cs defer` 返回的 `attention` 一行确认：`已记录；今天已决策 2 张、延期 1 张`。
- **同一批中途不要再次调用 `cs today` / `cs next`**：它们可能为剩余卡重新规划 planned batch；同一批的剩余卡使用本批开始时 `cs next --json` 返回的数据。
- 失败时原样报告 `error`，不重试猜测。

## 其它模式

| 调用 | 行为 |
|---|---|
| `/portfolio` / `today` | 组合摘要 + 当前批/队列；有卡走决策流程；用户要求或当日收尾时提示审计 |
| `/portfolio next` | 按需展示下一批；不检查每日窗口/批次配额 |
| `/portfolio backlog` / `queue` | `cs backlog --json`：全部 open + deferred + 历史；可按项目/limit；不自动把未选卡塞进当前批 |
| `/portfolio history [project]` | `cs backlog --project <id>` 的历史部分：decided/expired/cancelled + outcome/artifacts |
| `/portfolio open <id>` | 只读 `cs open <id>` 输出 `cd <workspace> && dsh web`；有 workspace 才可；不自动执行 |
| `/portfolio decide <id> <option> [note]` | 直接记录，展示结果 |
| `/portfolio defer <id> --until <ISO> [reason]` | 直接延期 |
| `/portfolio audit [--close]` | 展示审计；`--close` 关闭 |
| `/portfolio focus <90m\|2h\|off>` | 设置/清除 focus；focus 期间只出 P0 |
| `/portfolio doctor` | `cs doctor --json`，解释 errors/warnings |
| `/portfolio quality` | `cs calibration --json`，展示推荐准确率、推翻率、按 class 的结果分布；没有 outcome 就说“暂无样本”，不编造 |
| `/portfolio report` | 只解释项目会话如何 `cs report`；不代替项目上报 |
| `/portfolio new` / `onboard` | 新起/注册项目：预检 → 5 问 → 摘要确认 → 建骨架 → `cs project add` → doctor；见 `references/onboarding.md` |

## 决策结果与校准

- 拍板后由**项目会话**在结果可验证时回填：`cs outcome <id> --status success|failure|partial|reverted --evidence "<证据>" [--correct yes|no|unknown] [--task <ref>] [--pr <url>] [--commit <sha>] [--link <url>...]`；船长不代替项目执行，也不根据对话猜结果。
- `cs calibration --json` 按 class、置信度分桶统计推荐准确率/推翻率/结果分布；`unknown` 不计入准确率分母，`reverted` 单独计数。
- 少量样本只说“样本不足”，不据此宣称幕僚变聪明；本阶段不自动执行任何默认动作。

## 审计

- 用户 `/portfolio audit`，或当日收尾时（建议，不强制）：
  - 先 `cs audit --json` 展示今天的 counts/attention/warnings；
  - 未关闭时问用户要不要 `--close`，可加一句 note；
  - 关闭后展示 `audit.id`、决策数、延期数、明天优先项（从 open decisions 取 1–3 条）。
- 审计不设硬窗口；审计时仍可处理必须今天确认的延期项。
- 已关闭就展示已有 audit，不重复写；重复 `--close` 会报 `audit already closed`。

## 错误与安全

- `cs` 缺失 / DB 未初始化：给命令，不伪造状态。
- `cs next` 返回 quiet：说 `No decisions; protect the time.`，不自己造卡。
- `doctor` 有 error：停止拍板，先修数据。
- 一批 >3 张 / 多项目：停止，提示 `cs doctor`。
- R3、部署/迁移/删除/推送：永远要用户明确确认；不声称已执行。
- 不直接写 DB、不调用项目 agent、不提交、不安装。

## 参考

- `references/card-format.md`：卡片模板、R3/默认/延期、AskUserQuestion 示例
- `references/daily-rhythm.md`：排序、提醒触发、quiet、审计与指标
- `references/onboarding.md`：`/portfolio new` 的问题、默认值、文件模板、槽位/L1 分支、确认与失败处理
