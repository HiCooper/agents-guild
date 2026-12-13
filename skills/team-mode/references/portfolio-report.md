# Portfolio 上报（`cs checkpoint` / `cs report`）

项目会话的协调者负责上报；**用户只拍板，不执行任何 `cs` 命令、不手写 JSON**。这是 agent 协议，不是系统 hook——漏报由 `cs doctor` 与页面空状态暴露，没有自动触发器。

- 日常 status/current_work/agents：`cs checkpoint`（flags，不创建 decision）。
- 需要人拍板的决策卡：`cs report`（JSON 文件，0–3 张卡）。
- 子 agent 生命周期：`cs agent start` / `cs agent finish` / `cs agent list`。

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

| checkpoint | 何时 | 命令 | status |
|---|---|---|---|
| 任务开始 | 任务卡/契约就绪、分派前 | `cs checkpoint` | `running` |
| 阻塞/需要决策 | 需要人拍板才能继续 | `cs checkpoint` + `cs report` | `blocked` 或 `waiting` |
| 任务完成 | 验收通过、handoff 完成 | `cs checkpoint --clear-agents` | `done` |
| 计划变更（可选） | 范围/契约/优先级变化 | `cs checkpoint` | `waiting` |

- 每个 checkpoint 用 `cs checkpoint` 更新状态/当前工作/agents；需要决策时再按第 4 节写 `.team/portfolio-report.json` 并 `cs report`。
- 不再要求每次 checkpoint 写 JSON 文件；只有 `cs report` 的决策卡需要文件。
- 一次 0–3 张 decision；0 张表示只更新项目状态。超过 3 张拆成多次上报。
- 同一 decision ID 保持稳定：open 状态会更新；已 decided/deferred 不可覆盖，不要重复报。

## 3. 轻量检查点与 agents

### 3.1 `cs checkpoint`

```bash
cs checkpoint --project <id> --status running --summary "实现订单查询接口" \
  --current-work "接口实现" --next-human-action "无" \
  --agent backend=running:接口实现 --agent architect=idle --json
```

- `--status` ∈ `running|waiting|blocked|done`；`--summary` 非空。
- `--agent role=status[:task]` 可重复，最多 20；`status` ∈ `running|idle|blocked`；task 含冒号时保留剩余部分；同一 role 重复时后者覆盖。
- `--clear-agents` 与 `--agent` 互斥；不传 `--agent` 且不 clear 时保留旧 agents；传 `--agent` 时整体替换。
- 只更新状态/agents，不创建 decision、不写 attention。
- 任务完成：`cs checkpoint --project <id> --status done --summary "<结果>" --clear-agents --json`。
- 失败（项目不存在、非法 status/role/格式、>20）原样报告 error，不写库、不绕过校验。

### 3.2 `cs agent`

派发子 agent 前 `start`，完成后 `finish`：

```bash
cs agent start --project <id> --role backend --task "接口实现" --json
cs agent finish --project <id> --role backend --json   # 不存在时幂等 noop
cs agent list --project <id> --json
```

- `start` upsert 为 `running/task`，最多 20 个 role；`finish` 移除 role，不存在时 noop；`list` 只读。
- 只改 `state.agents` 与 `updated_at`，**不改 `reported_at`**；项目状态报告仍由 checkpoint/report 负责。
- 非法 role/项目 error 原样报告。

## 4. 完整决策卡模板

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
      "class": "architecture",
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

## 5. 字段硬约束

- `summary` 非空；`status` 用 `running` / `blocked` / `waiting` / `done`。
- `agents` 在 `cs report` 中可选：最多 20 条；`role` 非空；`status` ∈ `running|idle|blocked`；`task` 可选。字段存在 → 整体替换；缺省 → 保留；`[]` → 清空。日常 agents 维护优先用 `cs checkpoint --agent` / `cs agent start|finish`，避免手写。
- `decisions` 0–3 张；ID 形如 `D-...`，同一决策复用同一 ID。
- `class` 可选，缺省 `general`；允许 `general|local_code|tests_docs|dep_patch|dev_config|architecture|schema|external|production`。用于后续渐进授权，V1.1 不自动执行。
- `options` ≥ 2 且 id 唯一；`recommendation.option_id` 与 `default_action.option_id` 必须指向合法 option。
- `recommendation.rationale` 非空；`confidence` 为 0–100 的整数，按证据给，不要一律 100。
- `evidence` 非空；每项含 `type` / `ref` / `summary` / `verified`。没验证过的写 `verified: false`，不要伪造。
- `default_action.execute_at` 非空且为合法 ISO 8601（带 `+08:00`），通常是 `deadline`。
- `P0` / `P1` 必须有 `deadline`；时间为未来时间。
- `risk_class` 为 `R3` 时 `default_action.requires_human` 必须为 `true`。R3 永远人工，v0 不自动执行默认动作。
- `type` 常用 `approve` / `choose` / `prioritize` / `accept_risk` / `review`；`impact` 为 `low|medium|high|critical`；`cost_of_delay` 为 `low|medium|high`；`reversibility` 为 `reversible|costly|irreversible`。
- 可选：`links` 指向证据文件；`display.time_to_decide_minutes` 估计人拍板所需分钟。

## 6. 执行与取结果

```bash
# 日常检查点（不写文件；不传 --agent 时保留旧 agents）
cs checkpoint --project <id> --status running --summary "<进度>" \
  --current-work "<当前工作>" --next-human-action "<下一步>" \
  --agent backend=running:接口实现 --json

# 任务完成：清空 agents
cs checkpoint --project <id> --status done --summary "<结果>" --clear-agents --json

# 子 agent 生命周期
cs agent start --project <id> --role backend --task "接口实现" --json
cs agent finish --project <id> --role backend --json

# 需要决策：先校验，不写库
cs report --project <id> --file .team/portfolio-report.json --dry-run --json

# 通过后写入（全量校验、单事务；任一卡失败整次不落库）
cs report --project <id> --file .team/portfolio-report.json --json

# 阻塞后继续前，取人工结果
cs decisions --project <id> --status decided --json

# 决策落实后回填结果（有可验证证据才写；task/PR/commit 可选）
cs outcome D-proj-x-20261213-001 --status success \
  --evidence "tests 42 passed; smoke run OK" --correct yes \
  --task T-123 --pr https://github.com/org/repo/pull/45 \
  --commit abc1234 --json
```

- `cs outcome` 只对 `decided` 卡有效，`--evidence` 必填；`--status` 为 `success|failure|partial|reverted`，`--correct` 为 `yes|no|unknown`（缺省 unknown）。`--task/--pr/--commit/--link` 写入 `outcome.artifacts`，供 backlog/历史回链。重复记录覆盖最新结果；`unknown` 不计入准确率。没有可验证证据就不写，不能把“已完成”当 success。
- `cs checkpoint --json` 返回 `{"ok":true,"project":{...}}`；`cs report --dry-run` 返回 `{"ok":true,"would_accept":[...]}`；写入返回 `{"ok":true,"accepted":[...],"updated":[...]}`；`cs outcome` 返回 `{"ok":true,"decision_id":...,"outcome":{...}}`。
- 决策未回（`decisions[]` 为空/仍 open）：继续独立任务，或把项目状态明确标为 `blocked`。**不伪造结果、不自行选 option、不猜用户意图。**
- 不要对同一批反复调用 `cs report`；只在 checkpoint 上报。

## 7. 失败处理

| 场景 | 处理 |
|---|---|
| `.team/portfolio.json` 缺失 | 跳过 portfolio 上报，继续 team-mode |
| `cs` 缺失 / DB 未初始化 | 报告用户（`cs init`）；不伪造上报，项目可继续本地工作 |
| `cs report` 校验失败 | 原样报告 `error`，修正模板后重试；不绕过校验 |
| `cs checkpoint` / `cs agent` 校验失败 | 原样报告 `error`（非法 status/role/格式、>20、互斥）；修正后重试，不写库 |
| 决策未回 | 继续独立任务或明确 `blocked`；不自动选 |
| 上报后页面/CLI 看不到 | 检查 `project_id` 与 `--project` 一致、DB 路径一致（`PORTFOLIO_DB` / `--db`） |
| `decided`/`deferred` 的 ID 被重报 | 原样报告错误；换新决策或等待人工处理，不覆盖 |

## 8. 不要做

- 不要求用户执行 `cs checkpoint` / `cs report` / `cs agent` 或手写 JSON。
- 不直接改 SQLite，不调用 `sqlite3`。
- 不自动 `cs decide` / `cs defer` 默认动作；R3 必须人工。
- 不把项目业务事实写进 agents-guild 角色知识库；需要时写项目 `.team/knowledge/`。
