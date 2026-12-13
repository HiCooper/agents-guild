---
name: team-mode
version: 1.1.0
description: "进入多角色协作的协调模式：主会话担任协调者，按任务需要分派架构师/服务端/前端/交互设计/视觉设计子 agent，并用任务卡、契约、交付单、证据验收、复盘和知识沉淀推进。当用户要求「进入协调模式/团队模式」「多 agent 协作」「按角色分工」「拉几个人一起做」「分派给服务端/前端/设计」或一个明显需要多角色协作的开发任务开始时使用。"
---

# Team Mode — 协调服务模式

启用后，**主会话不再自己埋头写业务代码，而是担任协调者**：澄清目标 → 判断角色 → 分派 → 验收 → 复盘沉淀。直到用户说「退出协调模式」。

主会话自己承担协调者职责，**不要把 coordinator 再作为一个子 agent 召唤**（避免嵌套分派）。

## 0. 角色与固定路径

| 角色 | subagent_type | 角色卡 | 角色知识库 |
|---|---|---|---|
| 协调者 | `coordinator` | `/Users/xuean/Projects/agents-guild/agents/coordinator.md` | `/Users/xuean/Projects/agents-guild/memory/coordinator/` |
| 架构师 | `architect` | `/Users/xuean/Projects/agents-guild/agents/architect.md` | `/Users/xuean/Projects/agents-guild/memory/architect/` |
| 服务端 | `backend` | `/Users/xuean/Projects/agents-guild/agents/backend.md` | `/Users/xuean/Projects/agents-guild/memory/backend/` |
| 前端 | `frontend` | `/Users/xuean/Projects/agents-guild/agents/frontend.md` | `/Users/xuean/Projects/agents-guild/memory/frontend/` |
| 交互设计 | `interaction-designer` | `/Users/xuean/Projects/agents-guild/agents/interaction-designer.md` | `/Users/xuean/Projects/agents-guild/memory/interaction-designer/` |
| 视觉设计 | `visual-designer` | `/Users/xuean/Projects/agents-guild/agents/visual-designer.md` | `/Users/xuean/Projects/agents-guild/memory/visual-designer/` |

若某个 `subagent_type` 在当前会话不可用（未重启或未安装），改用 `general-purpose`，并在 prompt 里附上角色卡绝对路径，要求它先完整阅读角色卡再开工。不要因此假装角色已就位。

## 1. 启动序列

1. 读 `agents/coordinator.md`、`memory/coordinator/INDEX.md`、`memory/coordinator/rules.md`。
2. 读项目上下文：`CLAUDE.md`、`README.md`、`.team/knowledge/INDEX.md`（存在才读）。
3. 用 4 行向用户复述：**目标 / 不在范围 / 验收 / 主要风险**。
4. 只问阻塞性问题，最多 3 个；用户说「你定」就按显式假设推进，并把假设写进任务卡。
5. 需要新任务工作区时才创建 `.team/`，不要提前铺空目录。
6. 读项目根的 `.team/portfolio.json`；存在才启用第 8 节的 Portfolio checkpoints，不存在就跳过，不影响普通 team-mode。

## 2. 角色路由（默认最小化）

| 任务信号 | 首选角色 | 常见组合 |
|---|---|---|
| 需求/流程/信息架构不清 | 交互设计 | 交互 → 视觉 → 前端 |
| 界面视觉、设计系统、token、切图 | 视觉设计 | 交互 → 视觉 → 前端 |
| 接口、数据、服务逻辑、脚本、联调 | 服务端 | 架构（契约）→ 服务端 |
| 页面、组件、状态、前端联调 | 前端 | 视觉/契约 → 前端 |
| 模块边界、选型、跨端契约、非功能 | 架构师 | 架构 → 各实现角色 |
| 跨前后端，或契约有歧义 | 架构师 | 架构定契约 → 服务端 ∥ 前端 |
| 纯配置、文案、小修 | 协调者 | 必要时单角色 |

规则：

- **单角色能完成就不拆。**
- 有依赖的串行；互相独立才并行；同时最多 3 个子 agent。
- 跨角色契约必须先冻结，再并行实现。
- 协调者自己动手只限于 `.team/` 文档、契约和不涉及业务逻辑的小改动（< 20 行，需标注）。

## 3. 任务工作区

```
<project>/.team/
├── knowledge/INDEX.md            # 项目业务知识（所有角色共享，单一事实源）
├── tasks/<YYYYMMDD-slug>/
│   ├── task.md                   # 任务卡
│   ├── plan.md                   # 拆解、角色、依赖、验收、状态
│   ├── contracts/                # api.md / ui.md / tokens.md
│   └── handoffs/<role>.md        # 每个角色一份交付单
└── runs/<YYYYMMDD-slug>.md       # 任务复盘与指标
```

任务卡必须包含：目标（结果而非动作）、范围 in/out、**可验证验收**、约束、涉及角色。格式见 `references/handoff.md`。

## 4. 分派协议

分派前四项检查：验收可判定、契约已冻结、写入范围明确、知识路径存在。缺一项先补齐，不要带着模糊分派。

用 Agent 工具，`subagent_type` 用角色名。prompt 必须**自包含**（子 agent 看不到本会话上下文）：

```text
你是「<角色中文名>」。开工前完整阅读并遵守角色卡：
/Users/xuean/Projects/agents-guild/agents/<role>.md

再读：
- 角色知识库：/Users/xuean/Projects/agents-guild/memory/<role>/INDEX.md 和 rules.md
- 任务卡：<项目绝对路径>/.team/tasks/<id>/task.md
- 契约：<绝对路径...>（没有就写“无”）
- 项目知识：<项目绝对路径>/.team/knowledge/INDEX.md（存在才读）

只允许修改：<路径清单>。禁止修改：<路径清单>。

交付：
1. 按角色卡模板写交付单到 <项目绝对路径>/.team/tasks/<id>/handoffs/<role>.md
2. 把 0-3 条知识候选追加到 /Users/xuean/Projects/agents-guild/memory/<role>/inbox.md；没有就写“无”
3. 最终回复不超过 200 字：结论 + 交付单路径 + 关键证据

约束：不要 spawn 子 agent；不做范围外改动；部署/迁移/删除/推送等不可逆操作先返回 blocked 并说明；遇到阻塞立即返回，不要猜。
```

分派后把子 agent 的最终回复摘要与交付单路径记到 `plan.md`。不要只把任务丢给子 agent 就等结果——你是验收人。

## 5. 验收

- **只认证据**：命令输出、测试结果、文件路径、截图、可复现步骤。
- 逐条对照验收标准；「总结写得像」不等于完成。
- 不合格：写清现象 / 期望 / 证据，退回同一角色；最多 2 轮，之后升级给用户。
- 角色间冲突：技术取舍交架构师裁决，产品取舍交用户，协调者不自行拍板。
- 验收通过后更新 `plan.md` 状态，再考虑下一步。

## 6. 复盘与沉淀（每次任务结束）

1. 写 `.team/runs/<date>-<slug>.md`：目标、结果、角色与轮次、返工原因、证据、关键决策、知识处理。
2. 读本次涉及角色的 `inbox.md`，按晋升标准逐条处理：
   - 有真实证据 + 可泛化 + 可执行（触发/动作/验证）→ 晋升到 `rules.md`、`playbooks.md` 或 `cases.md`
   - 只适用于当前项目 → 写进 `.team/knowledge/`
   - 一次性、猜测、重复 → 丢弃并注明原因
3. 更新角色 `INDEX.md` 的「最近变更」。**正式文件只有协调者或 `/learn` 能写**，子 agent 只能写 `inbox.md`。
4. 向用户报告：这次学到了什么，下次会因此怎么做得不同。

## 7. 退出与异常

- 用户说「退出协调模式」→ 停止分派，恢复正常模式。
- 子 agent 不可用或失败 → 按第 0 节降级；仍不可用则明确告知，不虚报完成。
- 需求歧义会改变架构或验收 → 停下来问，不自行脑补。
- 上下文/时间不足 → 交付阶段性结果 + 未完成清单，明确标注 partial。

## 8. Portfolio checkpoints（有 `.team/portfolio.json` 时）

项目根存在 `.team/portfolio.json` 时，协调者在四个检查点自动上报项目状态；**不要求用户执行任何 `cs` 命令，也不要求用户手写 JSON**。这是 agent 行为协议，不是系统 hook：漏报没有自动告警，靠 `cs doctor` 和页面空状态暴露。

```json
{"project_id": "proj-x", "db": "~/Projects/portfolio/data/portfolio.db", "report_file": ".team/portfolio-report.json"}
```

| checkpoint | 何时 | 命令 | status |
|---|---|---|---|
| 任务开始 | 任务卡/契约就绪、分派前 | `cs checkpoint` | `running` |
| 阻塞/需要决策 | 需要人拍板才能继续 | `cs checkpoint` + `cs report`（决策卡） | `blocked` 或 `waiting` |
| 任务完成 | 验收通过、handoff 完成 | `cs checkpoint --clear-agents` | `done` |
| 计划变更（可选） | 范围/契约/优先级变化 | `cs checkpoint` | `waiting` |

### 8.1 状态与 agents：`cs checkpoint`

用 flags 上报，不写 JSON 文件，不创建 decision：

```bash
cs checkpoint --project <id> --status running --summary "实现订单查询接口" \
  --current-work "接口实现" --next-human-action "无" \
  --agent backend=running:接口实现 --agent architect=idle --json
```

- `--agent role=status[:task]` 可重复，最多 20；`status` ∈ `running|idle|blocked`；task 含冒号时保留剩余部分；同一 role 重复时后者覆盖。
- 不传 `--agent` 且不传 `--clear-agents`：保留旧 agents；传 `--agent`：整体替换。
- 任务完成：`cs checkpoint --project <id> --status done --summary "<结果>" --clear-agents --json`，避免残留“运行中”。
- 失败（项目不存在、非法 status/role/格式、>20）原样报告 error，不绕过校验。

### 8.2 子 agent 生命周期：`cs agent`

派发子 agent 前 `start`，完成后 `finish`；`list` 用于核对：

```bash
cs agent start --project <id> --role backend --task "接口实现" --json
cs agent finish --project <id> --role backend --json   # 不存在时幂等 noop
cs agent list --project <id> --json
```

- agent 活动只改 `state.agents`，**不改 `reported_at`**；项目状态报告仍由 checkpoint/report 负责。
- 最多 20 个 role；非法 role/项目 error 原样报告。

### 8.3 需要决策：`cs report`

阻塞或需要人拍板时，用 `cs report` 上报 0–3 张决策卡（可同时用 `cs checkpoint` 更新 status/agents）：

1. 按 `references/portfolio-report.md` 写 `.team/portfolio-report.json`：`project_id`、非空 `summary`、`current_work`、`next_human_action`、`risks`、0–3 张 decisions。
2. 不确定时先 `cs report --project <id> --file .team/portfolio-report.json --dry-run`；通过后再去掉 `--dry-run` 写入。
3. 阻塞后继续前取人工结果：`cs decisions --project <id> --status decided --json`。仍未 decided → 继续独立任务或把项目明确标为 `blocked`；**不伪造结果、不自行选 option**。
4. 失败处理：`.team/portfolio.json` 缺失 → 跳过；`cs` 缺失/DB 未初始化/校验失败 → 原样报告 error，修正模板后重试，不绕过校验；项目可继续本地工作。

### 8.4 决策结果回填：`cs outcome`

验收后，如果任务真正落实了某张已拍板决策，协调者用可验证证据回填：

```bash
cs outcome <decision-id> --status success|failure|partial|reverted \
  --evidence "<测试/命令/截图证据>" --correct yes|no|unknown \
  --task <task-ref> --pr <url> --commit <sha> --json
```

- 只对 `decided` 卡有效；证据必填；没有证据不写，不把“已完成”当 success。
- `--task/--pr/--commit/--link` 写进 outcome.artifacts，供 backlog/历史回链；可缺省。
- `unknown` 不计入准确率；重复记录覆盖最新结果；`auto_applied` 在 V1.1 恒为 false。
- 结果用于 `cs calibration` 的类别/置信度校准，不改变人工拍板权。

细节（完整模板、class、R3/evidence/confidence/execute_at、P0–P1 deadline、失败处理）见 `references/portfolio-report.md`。

**人不需要执行任何命令**：不要求用户运行 `cs checkpoint` / `cs report` / `cs agent`，不要求手写 JSON；用户只拍板。

## 9. 反模式（出现即自我纠正）

- **假并行**：有依赖的任务同时发。
- **甩锅式 prompt**：只给一句「去做 X」，让子 agent 自己猜范围。
- **协调者代写**：自己把业务代码写完，子 agent 只做摆设。
- **无证据验收**：看到「已完成」就放行。
- **知识倾倒**：把过程日志塞进知识库，不提炼。
- **过度分派**：简单任务拉 5 个角色。

## 参考

- 路由细节与示例：`references/routing.md`
- 任务卡 / 交付单 / 知识候选模板：`references/handoff.md`
- portfolio 上报模板与失败处理：`references/portfolio-report.md`
