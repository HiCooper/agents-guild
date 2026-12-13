# 新项目 onboarding（`/portfolio new`）

把「新起一个项目 / 把已有本地项目注册到 portfolio」变成一次可确认的流程：预检槽位 → 问 5 类问题 → 草案摘要 → 用户确认 → 建本地容器 → `cs project add` → `doctor`。

## 0. 原则

- 只创建**项目容器**：目录、`project.json`、`CLAUDE.md`、`.team/portfolio.json`、`.team/knowledge/INDEX.md`；不写业务代码、不建任务卡/plan。
- 所有状态从 `cs` 读，不靠对话记忆推断；不直接改 SQLite。
- **未确认不写文件、不注册**；已存在的文件一律不覆盖。
- 不自动 pause/update/resume 现有项目；需要释放槽位时必须逐次获得用户明确确认。
- 只本地操作：不建远程仓库、不 push、不加凭据、不 commit。

## 1. 只读预检

```bash
cs project list --json
cs doctor --json   # 有 errors 时退出码 2；仍要保留并展示输出
```

从 `projects[]` 计算：

| 指标 | 计算 |
|---|---|
| `active_real` | `is_demo == false && status == "active"` |
| `active_real_l1` | `active_real && autonomy == "L1"` |
| `demo` | 任意 `is_demo == true` |

分支与默认：

| 预检结果 | 新项目默认 | 用户可选 |
|---|---|---|
| `active_real >= 3` | `status = "queued"`，不占名额 | 明确确认后 `pause` 一个现有 active，再以 active 注册；或保持 queued |
| `active_real_l1 >= 1` | `autonomy = "L2"`；若同时满员则再 `queued` | 明确确认后把现有 L1 `update --autonomy L2`，或 `pause` 它，再以 L1 注册 |
| 同时满员 + 已有 L1 | `queued` + `L2` | 只有用户先释放 active 槽位并解决 L1 冲突，才改 active/L1 |
| 有 demo | 正常注册，不阻塞 | 最后建议 `cs demo reset`，**不自动执行** |
| `doctor` 有 errors | 先原样列出，问是否先修 | 修复后重跑预检；不隐藏旧错误 |

- demo 不计入 `active_real` / `active_real_l1`，也不阻塞真实项目。
- `doctor` 的 warnings 只展示，不阻断；errors 要如实报告，不能声称 doctor 通过。

## 2. 问 5 类问题（拆成 6 个提示，1–2 轮问完）

能用 `AskUserQuestion` 的用工具；自由文本用普通提问。

1. **项目名 + 目标 + 成功标准**
   - 叫什么？一句话目标是什么？做到什么算成功？
   - 由名称生成 id/slug（小写 ASCII、`[a-z0-9][a-z0-9-]*`）；中文名请用户给英文 id。id 注册后不可改。
2. **不在范围**：明确不做什么，可空；写入 `non_goals`。
3. **目录**：默认 `~/Projects/<slug>`；新建还是已有？只本地。
   - 已有且非空 → 先列内容，问是否继续；不覆盖、不删除。
4. **R2 / 外部服务**：是否允许 push / 外发 / 共享配置 / 外部 API？**默认不允许**。
   - 允许时：`risk_caps.R2` 改为 `envelope_only`，并把具体服务写进 `allowed_services`；R3 仍为 `human_only`。
5. **预算**：人类分钟/周（默认 **120**）、目标周期或日期（默认 **14 天**）、金钱预算（默认 **0 CNY**）。
6. **autonomy**：默认 **L1**；若已有 active L1，默认 L2 或 queued，并解释原因。

### 默认值

| 字段 | 默认 |
|---|---|
| `status` | `active`；3 个 active real 已满则 `queued` |
| `phase` | `new` |
| `autonomy` | `L1`；已有 active L1 则 `L2` 或 `queued` |
| 目录 | `~/Projects/<slug>` |
| `risk_caps.R2` | `human_only` |
| `allowed_services` | `[]` |
| 预算 | 120 人类分钟/周 · 14 天 · 0 CNY |
| `non_goals` | `[]` |
| `state.summary` | 非空（active 项目必需，否则 doctor 报错） |

## 3. 起草模板

### `project.json`

```json
{
  "status": "active",
  "phase": "new",
  "autonomy": "L1",
  "non_goals": ["<不在范围 1>"],
  "risk_caps": {
    "R0": "allowed",
    "R1": "allowed",
    "R2": "human_only",
    "R3": "human_only"
  },
  "envelope": {
    "allowed_paths": ["~/Projects/<slug>"],
    "allowed_services": [],
    "forbidden_actions": ["deploy", "migrate", "delete", "git push --force"],
    "budget": {
      "human_minutes_per_week": 120,
      "wall_clock_days": 14,
      "money_cny": 0
    },
    "quality_gates": ["tests pass", "evidence in handoff"],
    "escalation_triggers": [
      "scope change",
      "dependency change",
      "verification failure",
      "deadline slip"
    ]
  },
  "state": {
    "summary": "项目初始化：目标与验收已定义",
    "current_work": "等待 /team-mode 拆解第一条任务",
    "next_human_action": null,
    "risks": []
  }
}
```

- `status = queued` 时同样写文件；queued 不占 active 名额。
- `cs project add` **没有 `--status` 参数**：status 只从 `project.json` 读取，缺省为 `active`。`--phase` / `--autonomy` flag 会覆盖文件。
- R2 允许时改 `risk_caps.R2 = "envelope_only"` 并写具体 `allowed_services`；R3 永远 `human_only`。
- active 项目的 `state.summary` 必须非空；缺了 `cs doctor` 会报 `active project is missing state.summary`。

### 项目 `CLAUDE.md`

```markdown
# <项目名> (<id>)

## Portfolio
- 默认 DB：`~/Projects/portfolio/data/portfolio.db`（或 `PORTFOLIO_DB`）
- 机器标记：`.team/portfolio.json`（缺失则不上报）
- 上报协议：team-mode skill 的 Portfolio checkpoints——status/current_work/agents 用 `cs checkpoint`，决策卡用 `cs report`；用户只拍板，不执行任何 `cs` 命令、不手写 JSON
- 检查点命令：`cs checkpoint --project <id> --status running --summary "<进度>" --current-work "<工作>" --agent backend=running[:task]`
- 决策命令：`cs report --project <id> --file .team/portfolio-report.json`（先 `--dry-run`）
- 子 agent：派发前 `cs agent start --project <id> --role <role> [--task <task>]`，完成后 `cs agent finish --project <id> --role <role>`
- 任务完成：`cs checkpoint --project <id> --status done --summary "<结果>" --clear-agents`
- 取人工结果：`cs decisions --project <id> --status decided --json`
- 决策未回：继续独立任务或明确 blocked，不伪造
- R3 永远人工；V1.1 不自动执行默认动作
- 当前 autonomy：L1（<YYYY-MM-DD>）

## Envelope
- 允许路径：`~/Projects/<slug>`
- 禁止：deploy / migrate / delete / force push
- 预算：120 人类分钟/周；14 天
- 升级触发：范围变化 / 依赖变化 / 验证失败 / 延期

## Work
- 用 `/team-mode` 做任务拆解、分派、验收、复盘；上报按 team-mode 的 Portfolio checkpoints 执行
- 项目知识放 `.team/knowledge/`
- 任务开始/阻塞/需要决策/完成时由 agent 调用 `cs checkpoint`（status/agents）；需要人拍板时再按第 4 节写 `.team/portfolio-report.json` 并 `cs report`；派发子 agent 前后用 `cs agent start|finish`
- 用户只拍板，不执行任何 `cs` 命令
```

- autonomy 行按实际值写（L1/L2...）。
- R2 允许时，把 Envelope 的允许服务与「禁止」行同步改（只禁 R3）。
- `.team/portfolio-report.json` 是后续项目会话的上报文件示例，onboarding 不生成它。

### `.team/portfolio.json`

```json
{
  "project_id": "<id>",
  "db": "~/Projects/portfolio/data/portfolio.db",
  "report_file": ".team/portfolio-report.json"
}
```

- 这是 team-mode 的机器标记：项目会话启动时读取，存在才启用 Portfolio checkpoints。
- `project_id` 必须与 `cs project list` 中的 id 一致，注册后不可改。
- 用 `PORTFOLIO_DB` 或自定义 DB 时，`db` 写实际路径；默认保持上面的默认值。
- 只写标记，不生成 `portfolio-report.json`；第一次上报由协调者在任务开始 checkpoint 写入。

### `.team/knowledge/INDEX.md`

```markdown
# <项目名> — 项目知识

> 只记录本项目成立的事实；跨项目能力放 agents-guild 的角色知识库。

## 项目目标
- <一句话目标>

## 术语
- 待补

## 当前架构
- 待补

## 已知边界
- 待补

## 历史决策
- <YYYY-MM-DD> 初始化项目容器（`/portfolio new`）
```

不要创建 `.team/tasks/`、`plan.md` 或任何业务代码。

## 4. 写入前确认（≤10 行）

```
新建项目 <id>
目标: <goal>
状态: active|queued · autonomy L1
目录: ~/Projects/<slug>（本地 git init）
允许: 仓库内 R0/R1
禁止: R2/R3、deploy/migrate/delete/force push
预算: 120 人类分钟/周 · 14 天
上报: agent 在检查点执行 cs checkpoint / cs report（用户只拍板）· 取结果: cs decisions
确认后创建文件并注册。
```

- 用 `AskUserQuestion` 或明确文本确认；用户确认前不写任何文件。
- 需要释放槽位时，摘要里明确写出「将 pause `<现有 id>`」或「将 `<现有 id>` 的 autonomy 改为 L2」，并**单独确认**；不要静默替换。
- 摘要保持 ≤10 行；需要时把对应行替换为槽位说明，不追加成长清单。
- R2 允许时，摘要的「允许」行写 `R2 envelope_only + allowed_services`，「禁止」行只写 R3。

## 5. 执行（确认后）

### 5.1 解析 id 与目录

- id 已存在 → 停止；这不是 onboarding，改用 `cs project update <id>`，不要覆盖。
- 目录不存在 → `mkdir -p`，空目录可 `git init -b main`（仅本地）。
- 目录已存在且非空 → 先 `ls -la` 展示，问用户是否继续；已有 repo 直接作为 workspace，不重新 git init。
- 已有 repo 写 `project.json` / `CLAUDE.md` 前要单独确认；已有文件不覆盖；至少用 `--workspace <DIR>` 注册。
- 任一目标文件已存在（`project.json` / `CLAUDE.md` / `.team/portfolio.json` / `.team/knowledge/INDEX.md`）→ 停止并询问；**绝不覆盖**。

```bash
DIR="$HOME/Projects/<slug>"
mkdir -p "$DIR"
git -C "$DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || git -C "$DIR" init -b main

for f in project.json CLAUDE.md .team/portfolio.json .team/knowledge/INDEX.md; do
  [ -e "$DIR/$f" ] && echo "exists: $DIR/$f"
done
# 有输出就停下问用户，不要继续写
```

### 5.2 写文件

按第 3 节模板写入 `project.json`、`CLAUDE.md`、`.team/portfolio.json`，并创建 `.team/knowledge/INDEX.md`。只写这四个文件，不 commit。

### 5.3 注册

```bash
cs project add --id <id> --name <name> --goal <goal> \
  --phase new --autonomy <L1|L2|...> \
  --workspace "$DIR" \
  --file "$DIR/project.json" --json
```

- `--workspace` 必须是绝对路径、存在且是目录；CLI 会存 canonicalize 后的真实路径。已有 repo 直接用它，不创建/不 git init。
- status 来自 `project.json`；queued 项目也能成功注册。
- 失败（名额 / L1 / 参数 / id 重复）→ 原样报告 `error`，建议 queued、改 autonomy 或先 pause/resume；**不强行改数据、不重试掩盖**。

### 5.4 doctor 与收尾

```bash
cs doctor --json
```

- 展示 errors / warnings；有 error 时如实报告，不声称通过。
- 输出：project ID、autonomy、status、workspace，以及下一步：

```bash
cd <workspace>
/team-mode <第一条任务>
```

## 6. 槽位与 L1 处理

### 6.1 3 个 active 已满

- 默认：以 `status = "queued"` 注册，并告诉用户释放槽位后用 `cs project resume <id>`。
- 用户明确要求现在 active：
  1. 说明将暂停哪个项目、它暂停后 open decisions 不再进入 `next`。
  2. 用户确认后执行 `cs project pause <existing-id> --json`。
  3. 再以 `status = "active"` 注册；若已注册成 queued，则 `cs project resume <new-id> --json`。
- 不自动 pause、不自动 archive。

### 6.2 已有 active L1

- 默认：新项目 `autonomy = "L2"`；若同时满员则 `queued + L2`。
- 用户坚持新项目 L1，二选一，均需明确确认：
  - `cs project update <existing-l1> --autonomy L2 --json`：现有项目保持 active，但降为 L2；适合它本来就不需要 L1 的情况。
  - `cs project pause <existing-l1> --json`：同时释放 active 与 L1 名额；会影响 WIP 和 planner。
- 释放后再以 L1 注册；queued 项目 `resume` 时同样会重新检查 L1。
- 不要把现有 L1 直接改成 L1 再注册；也不要绕过校验。

### 6.3 有 demo

- demo 不占名额，可正常注册真实项目。
- `doctor` 会提示 `demo data is present; run 'cs demo reset' before real use`；只建议，不自动 reset。
- 若用户要保留 demo 数据，忽略该 warning，但在结果里说明。

## 7. 失败处理

| 场景 | 处理 |
|---|---|
| `database not found` | 提示 `cs init`（真实）或 `cs init --demo`（走查）；不继续 |
| 预检或注册时 `doctor` errors | 原样列出；先修或明确接受旧错误，不隐藏 |
| `project <id> already exists` | 停止；改用 `cs project update` 或换 id；不覆盖 |
| `cannot activate project: ... max_active_projects` | 原样报告；改 queued，或用户确认后 pause 一个再 add/resume |
| `cannot activate L1 project: ... max_l1_projects` | 原样报告；改 L2，或用户确认后 update 现有 L1 / pause |
| phase/autonomy/status 非法 | 修正后重跑；不绕过 enum 校验 |
| 目录已存在且非空 | 列内容并询问；不删除、不覆盖 |
| 目标文件已存在 | 停止；让用户换目录或手动合并；绝不覆盖 |
| 注册成功但 doctor 有 error | 报告 partial；检查 `state.summary` 等模板字段；不伪造通过，不自动删除 |
| `cs` 命令失败但有 `--json` | 展示 `{"ok":false,"error":"..."}` 原文；不猜测、不静默重试 |

## 8. 安全边界

- 不建远程仓库、不 push、不加凭据、不 commit；只允许本地 `git init`。
- 不自动 pause/update/resume 现有项目；每次都要用户明确确认。
- 不覆盖已有文件、不删除目录、不执行 `git reset` / `git clean`。
- 不创建业务代码、任务卡、plan；onboarding 只创建项目容器。
- R2 默认 `human_only`；R3 永远人工。允许 R2 时必须限定 `allowed_services`。
- 走查只用临时 DB / 临时目录；不动默认 `~/Projects/portfolio/data/portfolio.db`。

## 9. 走查（临时 DB）

```bash
TMP_DIR="$(mktemp -d /tmp/onboard-test-XXXXXX)"
export PORTFOLIO_DB="$TMP_DIR/portfolio.db"
cs init
# 按第 3 节写入 $TMP_DIR/proj/project.json、CLAUDE.md、.team/portfolio.json、.team/knowledge/INDEX.md
cs project add --id proj --name proj --goal "走查项目" \
  --phase new --autonomy L1 --workspace "$TMP_DIR/proj" \
  --file "$TMP_DIR/proj/project.json" --json
cs project list --json
cs doctor --json   # 有 errors 时退出码 2
unset PORTFOLIO_DB
rm -rf "$TMP_DIR"
```

验收点：

- 3 个 active 时新项目默认 queued，或提示 pause；强行 active 返回名额错误。
- 已有 active L1 时新 L1 返回 L1 错误；改 L2 或释放后成功。
- demo 存在时不阻塞真实项目，doctor 只给 warning。
- `project.json` / `CLAUDE.md` / `.team/portfolio.json` / `.team/knowledge/INDEX.md` 模板写入正确，doctor 无新增 error。
- 全程只改临时 DB 和临时目录。
