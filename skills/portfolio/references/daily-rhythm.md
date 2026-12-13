# 每日节奏与预算

## 5 个 touchpoint

| # | 时间 | 类型 | 行为 |
|---|---|---|---|
| 1 | 09:30 | 决策窗 1 | 早计划；呈现一批 1–3 张卡 |
| 2 | 11:30 | 决策窗 2 | 呈现一批 |
| 3 | 14:00 | 决策窗 3 | 呈现一批 |
| 4 | 16:00 | 决策窗 4 | 呈现一批 |
| 5 | 17:30 | 审计 | 展示今日计数，询问是否关闭 |

- `config.window_times` 的前 `config.decision_windows` 项是决策窗，最后一项是审计。
- 每个 touchpoint 只处理一批；处理完就停，展示下一个窗口。
- 5 是上限，不是 KPI。没有卡就 quiet。
- 同一批内只读一次 `cs next --json`；后续用 `decide`/`defer` 返回的 attention。中途重复读 `today`/`next` 可能为剩余卡新建 planned batch。
- 如果一批未处理完就结束会话，下一轮 `today` 可能把剩余卡规划到新批；v0 先按“一批一次处理完”使用。

## 窗口判断

用 `date '+%H:%M'` 读本地时间，再对照 `config.window_times`：

| 当前时间 | 当前 touchpoint |
|---|---|
| < 09:30 | 未到第一窗；展示摘要 + `next: 09:30 决策窗`，不主动塞卡 |
| 09:30–11:29 | 决策窗 1 |
| 11:30–13:59 | 决策窗 2 |
| 14:00–15:59 | 决策窗 3 |
| 16:00–17:29 | 决策窗 4 |
| ≥ 17:30 | 审计窗 |

- 窗口时间只决定「现在该做什么」；具体卡片以 `cs next` 的 `next_batch` 为准，不自己按时间挑卡。
- 用户提前运行 `/portfolio next` 时，可以强制展示下一批，但仍受预算约束。

## 预算

先读 `cs today --json` 的 `attention` 和 `config`，再决定要不要展示新卡：

- `attention.windows_used >= config.decision_windows` → 不再开新决策窗，只做审计；用户明确要求 P0 例外时才继续。
- `attention.budget_status`：
  - `ok`：正常展示；
  - `tight`：停止新增决策窗，优先收尾或审计；
  - `over`：报告超支，不再塞卡。
- 卡片预算：`attention.cards_used` 不应超过 `windows_planned × max_cards_per_window`；超了就停。
- **门禁在 skill，不在 CLI**：`cs today` 和 `cs next` 都会规划/复用 `planned` 批次，但**不检查注意力预算**。超预算时即使 `next_batch` 有卡，也不要展示为新决策窗。
- `cs today` 虽是读视图，也会规划下一批并写 `batches`；不要假设它无副作用。

## quiet

`cs next --json` 返回：

```json
{"ok": true, "quiet": true, "message": "No decisions; protect the time."}
```

处理：

- 只说 `No decisions; protect the time.`，展示下一个 touchpoint，把时间还给用户。
- 不发明卡、不把别的项目状态包装成决策。
- 如果 focus 生效，说明「focus 期间只考虑 P0」；这是正常的 quiet，不是故障。

## 超预算（over-budget）

1. 报告 `windows_used/decision_windows`、`cards_used`、`budget_status`。
2. 不再调用 `cs next` 开新窗；改为建议审计或明确收尾。
3. 用户坚持处理某个 P0：只处理该卡，并在回报中注明「P0 例外，已超预算」。
4. `cs defer` 也会消耗一个窗口；不要为了让队列变短而静默延期。

## 审计流程

时间 ≥ 17:30，或用户运行 `/portfolio audit`：

1. `cs audit --json`。字段：`closed`、`audit`（null 或对象）、`counts`（`decided_today` / `deferred_today` / `open_decisions`）、`attention`、`date`。
2. `closed: false`：
   - 展示今日计数与 attention；
   - 问用户是否关闭，可带一句 note；
   - `cs audit --close --note "<note>" --json`。
3. 关闭后展示 `audit.id`（形如 `A-20261212-01`）、决策数、延期数、open decisions 数。
4. 明天优先项：对 `cs today --json` 里的每个项目运行
   `cs decisions --project <id> --status open --json`，
   按 priority（P0 优先）→ deadline 最早，取 1–3 条，显示 `id / title / deadline`。
5. `closed: true`：直接展示已有 `audit.id`、`created_at`、counts，不重复关闭。
6. 重复关闭会返回：
   `{"ok":false,"error":"audit already closed for <date> (<id>)"}`，退出码 1；原样告诉用户即可。
7. 审计窗不塞新决策，除非用户明确要求处理 1 个必须今天确认的延期项。

## focus

- `cs focus 90m|2h|off --json` 返回 `focus_until`（`off` 时为 null）。
- focus 生效时，`cs next` 只考虑 P0；可能直接 quiet。
- `cs today` 的 `warnings` 会出现 `focus active until ...`；这是提示，不是错误。

## 走查（临时 demo DB）

```bash
cs --db /tmp/portfolio-demo.db init --demo
cs --db /tmp/portfolio-demo.db today --json
cs --db /tmp/portfolio-demo.db next --json
cs --db /tmp/portfolio-demo.db decide D-DEMO-002 approve --note "走查"
cs --db /tmp/portfolio-demo.db audit --close --note "走查"
cs --db /tmp/portfolio-demo.db doctor --json
```

走查只改临时 DB；不要动默认 `~/Projects/portfolio/data/portfolio.db`。demo 的 deadline 相对当前时间生成，走查后 `cs demo reset` 可清理。
