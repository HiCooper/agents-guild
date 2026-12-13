# 角色知识库

这套知识库的目标不是「记很多」，而是**让下一次少犯同一个错、少问同一个问题**。因此它刻意限制写入、强调证据和生命周期。

## 两层知识，不要混

| 层 | 位置 | 内容 | 谁维护 |
|---|---|---|---|
| 角色知识 | `~/Projects/agents-guild/memory/<role>/` | 跨项目可复用的能力：规则、打法、失败案例 | 协调者复盘 / `/learn` 晋升 |
| 项目业务知识 | `<project>/.team/knowledge/` | 这个项目的业务规则、术语、接口、历史决策 | 协调者维护，所有角色只读 |

判断标准：**换个项目还成立 → 角色知识；只在当前项目成立 → 项目知识。**

## 每个角色的目录

```
memory/<role>/
├── INDEX.md       # 导航 + 最近变更。开工先读这个，控制在 60 行内
├── rules.md       # 硬规则 R-xxx：触发条件 + 正确动作 + 验证方式
├── playbooks.md   # 可复用打法 P-xxx：步骤化、能照做
├── cases.md       # 失败案例 C-xxx：现象 / 根因 / 正确做法 / 预防
└── inbox.md       # 子 agent 的原始候选，append-only
```

仓库级 `memory/rejected.md` 记录被丢弃的候选（不是角色目录的一部分），一行一条，避免下次重复提出。

## 写入权限（关键约束）

| 文件 | 子 agent | 协调者复盘 | `/learn` |
|---|---|---|---|
| `inbox.md` | ✅ 只能追加 | ✅ 清理已处理项 | ✅ |
| `rules.md` / `playbooks.md` / `cases.md` | ❌ | ✅ | ✅ |
| `INDEX.md` | ❌ | ✅ | ✅ |
| 项目 `.team/knowledge/` | ❌ | ✅ | ✅ |
| `memory/rejected.md` | ❌ | ✅ 追加 | ✅ |

子 agent 只写候选，不直接改正式规则。原因：单次任务里的「经验」经常是局部成立、甚至是错的；必须经过复盘和去重才能固化。协调者是唯一写者，避免并发写入互相覆盖。

## 候选 → 正式：三条晋升标准

一条候选必须同时满足，才允许进入 `rules.md` / `playbooks.md` / `cases.md`：

1. **有证据**：真实任务/事故/用户明确指令，不是「感觉应该」。
2. **可泛化**：脱离当前项目仍然成立；否则写到项目知识库。
3. **可执行**：能写成「触发条件 → 正确动作 → 怎么验证」。写不出验证方式的，不算规则，最多算笔记。

不满足就丢弃，并在复盘里写明原因。**宁可少一条，不要多一条错的。**

### 案例（C）分诊：项目行为还是通用机制

写 case 前先做一次「占位符测试」：把项目名、命令、领域名词替换成占位符后——

- `现象 / 根因 / 正确做法` 仍成立 → 泛化后留在角色库；具体项目场景放 `来源` 或下沉到项目知识。
- 不成立（只是某个项目的 API/业务语义）→ 整条下沉到 `<project>/.team/knowledge/`，保留 `C-xxx` 编号并在文件末尾「已下沉」登记。
- 可迁移教训已被某条 R/P 覆盖 → 角色库不重复保留 case，只留证据锚点；必要时把「预防」提炼成规则或打法。

> `lint-memory.py` 会对 rules / playbooks / cases 正文做项目标记提示（warning）。命中不等于必须下沉，最终按上面的占位符测试判断。

### 协议候选（protocol）

路由、分派、验收和模板层面的问题不进 `rules.md` / `cases.md`：

- 子 agent 在 inbox 里用 `类型:protocol` 记录；
- 协调者按月评审，晋升到 `skills/team-mode/`（SKILL / routing / handoff），bump `version` 并记 `CHANGELOG.md`；
- 丢弃的协议候选同样追加到 `memory/rejected.md`。

### 丢弃的候选

`memory/rejected.md` 一行一条：

```markdown
- YYYY-MM-DD | <role> | 类型 | <候选摘要> | <丢弃原因> | task:<id>
```

用途是防止同一个候选被反复提出；保留 6–12 个月后可归档。

## 条目格式

### 规则 R

```markdown
### R-012 事务内禁止外部调用
- 状态: active | deprecated
- 来源: task:<id> / /learn YYYY-MM-DD / 种子
- 触发: 在数据库事务中准备调用第三方 HTTP/RPC
- 规则: 先落库或写 outbox，事务提交后再调用
- 反例: 事务未提交时同步调用支付回调，连接被占满
- 验证: code review 检查 + 超时集成测试
```

### 打法 P

```markdown
### P-003 接口契约先行的最小清单
- 适用: 新增/修改对外接口
- 步骤: 1) 写路径/入参/出参 2) 错误码 3) 分页/幂等 4) 鉴权 5) 示例
- 验证: 前后端能各自按契约开工，无需再问
- 来源: task:<id>
```

### 案例 C

```markdown
### C-002 把「未验证」写成 done
- 现象: 交付单说完成，实际接口 500
- 根因: 只跑了单元测试，没有跑集成路径
- 正确做法: 至少给一条端到端验证命令与输出
- 预防: 规则 R-xxx
- 来源: task:<id>
```

## 生命周期

```
inbox 候选 ──晋升──> active ──过时/被替代──> deprecated ──> archive（可选）
```

- 规则被替代时**不删除**，标 `deprecated` 并指向新规则；
- 连续 3 次任务没有触发过的规则，复盘时考虑合并或降级；
- `rules.md` 超过 200 行就合并同主题规则，保持可读。

## 上下文预算

- 开工只读 `INDEX.md` + `rules.md`；
- `playbooks.md` / `cases.md` 按关键词或 INDEX 指针按需读；
- 不要把整个目录塞进 prompt，也不要把过程日志抄进知识库。

## 结构校验（可执行）

治理规则不靠记，靠脚本：

```bash
./scripts/lint-memory.py            # 有 error 退出码 1
./scripts/lint-memory.py --strict   # warning 也算失败
```

检查项：目录五件套、角色卡与知识库一一配对、`rules.md` ≤ 200 行、`INDEX.md` ≤ 60 行、条目 ID 唯一、字段完整（规则 6 / 打法 4 / 案例 5）、`deprecated` 必须指向替代或迁移目标、案例「预防」中引用的 `R-xxx` 必须存在、inbox 候选行格式、`rejected.md` 丢弃台账格式、角色卡 frontmatter（`tools` 必填且不含 `Agent`）、硬编码家目录绝对路径。

路径写法：一律 `~/Projects/...` 或相对路径。`lint-memory.py` 的 `check_abs_paths()` 会扫 `agents/ memory/ skills/ commands/ scripts/ evals/` 与根目录文档/配置下的 `.md/.py/.sh/.json/.yaml/.yml`。

含项目专属标记（宿主 API、项目路径、专属命令）的规则/打法/案例条目会报 warning，提示下沉到 `.team/knowledge/`。

下沉后保留编号，在文件末尾登记：

```markdown
## 已下沉到项目知识（保留编号，勿复用）

- R-0xx → `<project>/.team/knowledge/<file>.md` PB-0xx
```

脚本会校验迁移目标文件真实存在；外部项目仓库不在同级目录时（干净克隆、CI、worktree）降为 warning，`--strict` 下仍会失败。同一编号不得同时出现在正文和登记里。

## 维护节奏

- **每个任务结束**：处理本次角色的 inbox（协调者）。
- **每 10 个任务或每月**：合并重复规则、降级过时规则、抽查 3 条规则的验证方式是否还成立；跑 `scripts/team-metrics.py <project>` 看一次验收率、返工和协议问题趋势。
- **规则变更后**：按 `evals/matrix.md` 跑对应黄金任务，结果记入 `evals/results.md`，确认没有制造新问题。

## 反污染红线

- 不把一次性的项目细节写成角色规则；
- 不把猜测、传闻、未验证的结论写成规则；
- 不因为用户一次临时偏好就改通用规则（偏好写项目知识库）；
- 不保留互相矛盾的两条 active 规则：冲突时以「更新的证据 + 用户明确指示」为准，并记录裁决。
