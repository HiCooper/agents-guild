# Portfolio 上报（`cs report`）

项目会话的协调者负责上报；**用户只拍板，不执行 `cs report`、不手写 JSON**。这是 agent 协议，不是系统 hook——漏报由 `cs doctor` 与页面空状态暴露，没有自动触发器。

## 1. 启用条件

项目根存在 `.team/portfolio.json` 才启用。缺失时跳过上报，普通 team-mode 照常运行。

```json
{
  "project_id": "proj-x",
  "db": "~/Projects/portfolio/data/portfolio.db",
  "report_file": ".team/portfolio-report.json"
}
```

- `project_id` 必须与 `cs project list` 的 id 一致；DB 覆盖顺序 `--db` > `PORTFOLIO_DB` > 文件里的 `db`。
- `report_file` 是上报文件路径，统一用 `.team/portfolio-report.json`，便于审计。

## 2. 何时上报

| checkpoint | 何时 | status | decisions |
|---|---|---|---|
| 任务开始 | 任务卡/契约就绪、分派前 | `running` | 0–1（如需先确认方向） |
| 阻塞/需要决策 | 需要人拍板才能继续 | `blocked` 或 `waiting` | 1–3 |
| 任务完成 | 验收通过、handoff 完成 | `done` | 0（或遗留待决策） |
| 计划变更（可选） | 范围/契约/优先级变化 | `waiting` | 0–1 |

- 每个 checkpoint 先写 `.team/portfolio-report.json`，再 `cs report`。
- 每次上报都带 `agents`：任务开始/阻塞时列出当前正在运行的子 agent（`role`/`status`/`task`）；任务完成 checkpoint 发 `"agents": []`；没有子 agent 也发 `"agents": []`。
- 一次 0–3 张 decision；0 张表示只更新项目状态。超过 3 张拆成多次上报。
- 同一 decision ID 保持稳定：open 状态会更新；已 decided/deferred 不可覆盖，不要重复报。

## 3. 完整模板

```json
{
  "project_id": "proj-x",
  "status": "waiting",
  "summary": "契约已定；等待批准接口",
  "current_work": "实现订单查询接口",
  "agents": [
    {"role": "architect", "status": "running", "task": "冻结接口契约"},
    {"role": "frontend", "status": "idle", "task": null}
  ],
  "next_human_action": "批准接口契约",
  "risks": [
    {
      "id": "R-1",
      "description": "分页大小未定",
      "severity": "medium",
      "mitigation": "先按 20 实现，可配置"
    }
  ],
  "decisions": [
    {
      "id": "D-proj-x-20261213-001",
      "title": "批准订单查询接口契约",
      "question": "是否按当前契约实现？",
      "type": "approve",
      "priority": "P1",
      "impact": "high",
      "reversibility": "costly",
      "risk_class": "R2",
      "cost_of_delay": "high",
      "delay_impact": "阻塞后端实现",
      "deadline": "2026-12-13T17:00:00+08:00",
      "requested_by": "architect",
      "recommendation": {
        "option_id": "approve",
        "rationale": "字段与错误码已评审；分页可配置",
        "confidence": 80
      },
      "options": [
        {"id": "approve", "label": "批准", "description": "按当前契约实现", "tradeoffs": "分页默认 20"},
        {"id": "revise", "label": "修改", "description": "先调分页", "tradeoffs": "多一轮评审"}
      ],
      "evidence": [
        {"type": "file", "ref": "docs/api/orders.md", "summary": "契约已评审", "verified": true}
      ],
      "default_action": {
        "option_id": "approve",
        "execute_at": "2026-12-13T17:00:00+08:00",
        "conditions": "未收到反对",
        "requires_human": true
      },
      "links": ["docs/api/orders.md"],
      "display": {"time_to_decide_minutes": 5, "context": "订单查询接口契约。"}
    }
  ]
}
```

状态-only（0 张卡）同样要非空 `summary`，`decisions` 可省略或为空数组。

## 4. 字段硬约束

- `summary` 非空；`status` 用 `running` / `blocked` / `waiting` / `done`。
- `agents` 可选但建议每次带上：最多 20 条；`role` 非空；`status` ∈ `running|idle|blocked`；`task` 可选。字段存在 → 整体替换；缺省 → 保留；`[]` → 清空。任务完成或没有子 agent 时发 `"agents": []`，不要留旧值。
- `decisions` 0–3 张；ID 形如 `D-...`，同一决策复用同一 ID。
- `options` ≥ 2 且 id 唯一；`recommendation.option_id` 与 `default_action.option_id` 必须指向合法 option。
- `recommendation.rationale` 非空；`confidence` 为 0–100 的整数，按证据给，不要一律 100。
- `evidence` 非空；每项含 `type` / `ref` / `summary` / `verified`。没验证过的写 `verified: false`，不要伪造。
- `default_action.execute_at` 非空且为合法 ISO 8601（带 `+08:00`），通常是 `deadline`。
- `P0` / `P1` 必须有 `deadline`；时间为未来时间。
- `risk_class` 为 `R3` 时 `default_action.requires_human` 必须为 `true`。R3 永远人工，v0 不自动执行默认动作。
- `type` 常用 `approve` / `choose` / `prioritize` / `accept_risk` / `review`；`impact` 为 `low|medium|high|critical`；`cost_of_delay` 为 `low|medium|high`；`reversibility` 为 `reversible|costly|irreversible`。
- 可选：`links` 指向证据文件；`display.time_to_decide_minutes` 估计人拍板所需分钟。

## 5. 执行与取结果

```bash
# 先校验，不写库
cs report --project <id> --file .team/portfolio-report.json --dry-run --json

# 通过后写入（全量校验、单事务；任一卡失败整次不落库）
cs report --project <id> --file .team/portfolio-report.json --json

# 阻塞后继续前，取人工结果
cs decisions --project <id> --status decided --json
```

- `--dry-run` 返回 `{"ok":true,"would_accept":[...]}`；写入返回 `{"ok":true,"accepted":[...],"updated":[...]}`。
- 决策未回（`decisions[]` 为空/仍 open）：继续独立任务，或把项目状态明确标为 `blocked`。**不伪造结果、不自行选 option、不猜用户意图。**
- 不要对同一批反复调用 `cs report`；只在 checkpoint 上报。

## 6. 失败处理

| 场景 | 处理 |
|---|---|
| `.team/portfolio.json` 缺失 | 跳过 portfolio 上报，继续 team-mode |
| `cs` 缺失 / DB 未初始化 | 报告用户（`cs init`）；不伪造上报，项目可继续本地工作 |
| `cs report` 校验失败 | 原样报告 `error`，修正模板后重试；不绕过校验 |
| 决策未回 | 继续独立任务或明确 `blocked`；不自动选 |
| 上报后页面/CLI 看不到 | 检查 `project_id` 与 `--project` 一致、DB 路径一致（`PORTFOLIO_DB` / `--db`） |
| `decided`/`deferred` 的 ID 被重报 | 原样报告错误；换新决策或等待人工处理，不覆盖 |

## 7. 不要做

- 不要求用户执行 `cs report` 或手写 JSON。
- 不直接改 SQLite，不调用 `sqlite3`。
- 不自动 `cs decide` / `cs defer` 默认动作；R3 必须人工。
- 不把项目业务事实写进 agents-guild 角色知识库；需要时写项目 `.team/knowledge/`。
