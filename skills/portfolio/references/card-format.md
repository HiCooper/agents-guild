# 决策卡格式

## 卡片模板

```
D-20261212-031 · demo-c · 批准订单表迁移
P1 · 影响 high · 可逆性 costly · 截止 17:00 · 预计 4 min · 类别 生产
问题：是否在周六凌晨执行订单表迁移？
推荐：approve（80%）— dry-run 通过；回滚已演练
默认：17:00 提醒人工（R3，不会自动执行）
证据：2 条（dry-run 0 errors；3 个集成测试通过）
选项：approve / postpone / reject
```

## 字段映射（`cs next --json` → `next_batch.decisions[]`）

| 卡片行 | JSON 字段 |
|---|---|
| ID · 项目 · 标题 | `id` · `project_id` · `title` |
| 优先级 / 影响 / 可逆性 | `priority` / `impact` / `reversibility` |
| 截止 | `deadline`（null → `无截止`） |
| 预计分钟 | `display.time_to_decide_minutes` |
| 问题 | `question` |
| 推荐 | `recommendation.option_id` + `rationale` + `confidence` |
| 默认 | `default_action.option_id` / `execute_at` / `requires_human` / `conditions` |
| 证据 | `evidence[]`：`type` / `ref` / `summary` / `verified` |
| 选项 | `options[]`：`id` / `label` / `description` / `tradeoffs` |
| 风险等级 | `risk_class` |
| 类别 | `class`（缺省 `general`；中文展示） |

渲染规则：

- 不要只列 option id；用 `label`，括号里给 `tradeoffs`。
- 证据只显示条数与短摘要，例如 `2 条（dry-run 0 errors；3 个集成测试通过）`。
- `deadline` 用 `date '+%Y-%m-%dT%H:%M:%S+08:00'` 生成同格式时间比较；不能用日期字符串直接判断。
- `deadline` 已过 → 标题行加 `OVERDUE`，并说明 `cost_of_delay` / `delay_impact`。
- `risk_class == "R3"` → 默认行明确写「人工必选，不会自动执行」。
- evidence 有 `verified: false` → 该条摘要后加「未验证」。
- `display.context` 只在需要补背景时一句话带过，不整段复述。

## R3 / 默认动作

- **R3**：无论 `default_action.requires_human` 是什么，都必须让用户明确选 option。用户说「按默认」时拒绝，并重新给出选项。
- **R1/R2 默认**：用户说「按默认」时，取 `default_action.option_id`，调用
  `cs decide <id> <option> --note "按默认" --json`；仍要先展示卡片。
- V1.1 **不自动执行**任何默认动作；`default_action.execute_at` 只用于延期兜底和提醒，不调用项目 agent。

## AskUserQuestion 示例

选项数 + Defer ≤ 4 时，一次只问一张卡。推荐的 option 放第一，label 加「(推荐)」，description 用 `tradeoffs`，最后加 `Defer`：

```
问题：D-DEMO-002 批准订单表迁移？
1. 批准 (推荐)   — 周六 02:00 执行；需要值班 30 分钟
2. 延期          — 下周六执行；上线晚一周
3. 拒绝          — 重新设计；返工 3 天
4. Defer         — 今天不拍板，稍后再问
```

用户选到 option 后，映射回 `options[].id` 再调用 `cs decide`。超过 4 个选项时不要硬塞，改为文字列出全部选项并等用户回复 option id。

## 延期

```bash
cs defer <id> --until 2026-12-13T10:00:00+08:00 --reason "等压测复测" --json
```

- 用户给了时间：用用户时间（ISO 8601 带 `+08:00`）。
- 用户没给时间：用明天 10:00，或 `default_action.execute_at`（若更早/更合适）。
- 延期不消耗每日配额；回读 `cs today --json` 确认下次候选时间。
- 延期后该卡在到期前不进入候选；到期后自动回到候选。

## 记录后确认

使用 `cs decide ... --json` / `cs defer ... --json` 返回的 `attention` 一行回报：`已记录；今天已决策 2 张、延期 1 张`。失败时原样展示 `error`，不要换 option 重试。

不要在**同一批中途**再调用 `cs today` / `cs next`：它们可能为剩余卡重新规划 planned batch。剩余卡使用本批开始时 `next_batch` 的数据。
