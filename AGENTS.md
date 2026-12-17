# 仓库约定（给维护这套系统的 agent 看）

## 唯一事实源

- 角色卡：`agents/*.md`
- 协调协议：`skills/team-mode/`
- `/learn` 命令：`commands/learn.md`
- 角色知识：`memory/<role>/`（**只收多 agent 协作通用规范**：路由、分派、契约、验收、交接、复盘、知识治理；不收具体技术栈/产品/行业/项目踩坑）

**不要直接改 `~/.claude/agents/`、`~/.claude/skills/team-mode`、`~/.claude/commands/learn.md`**——那些是软链，改源码才有效。

## 改动规则

1. 改角色行为 → 改 `agents/<role>.md`，同步检查 `skills/team-mode/SKILL.md` 的路由和模板是否仍然一致。
2. 改协调流程 → 改 `skills/team-mode/SKILL.md`，必要时同步 `references/`。
3. 改知识治理规则 → 改 `memory/README.md`，并检查各角色 INDEX 的维护约定。
4. 新增正式知识条目 → 只进 `rules.md` / `playbooks.md` / `cases.md`，格式见 `memory/README.md`；子 agent 只能写 `inbox.md`。
5. 新增角色 → 角色卡 + 知识库 + skill 路由表 + routing 参考 + 重跑 install。
6. 改完后运行 `scripts/status.sh`，确认软链与条目数正常。
7. 改完知识库或角色卡后运行 `scripts/lint-memory.py`，error 必须清零再提交（可选：`scripts/install-hooks.sh` 挂到 pre-commit）。规则/角色卡/SKILL 的行为变更还要按 `evals/matrix.md` 跑对应黄金任务，结果记入 `evals/results.md`。
8. 本框架 `memory/` 只收**多 agent 协作通用知识**；具体技术、产品、行业经验与项目专属知识都不要写进来，分别留在项目自己的 `.team/knowledge/` 或项目仓库。已误收的按同样边界回滚/下沉，并在原文件末尾用「已下沉」小节登记编号与目标。
9. **不写硬编码路径**：文档、脚本、配置一律用相对仓库根目录的路径（或 `~`），不要写死克隆位置或家目录绝对路径；子 agent prompt 需要真实绝对路径时在运行时展开（如从安装软链 `readlink` 反推仓库根）。`lint-memory.py` 会拦截以家目录开头的绝对路径。

## 提交信息建议

```
agents(<role>): <改了什么，为什么>
skills(team-mode): <改了什么>
memory(<role>): 晋升 R-0xx <规则名>
```

## 安全

- 角色卡里不得写入密钥、令牌、生产地址。
- 不得放宽「不可逆操作先确认」和「子 agent 不得 spawn 子 agent」两条约束。
- 软链安装脚本只允许创建/删除指向本仓库的软链，不得删除真实文件。
