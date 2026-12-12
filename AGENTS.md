# 仓库约定（给维护这套系统的 agent 看）

## 唯一事实源

- 角色卡：`agents/*.md`
- 协调协议：`skills/team-mode/`
- `/learn` 命令：`commands/learn.md`
- 角色知识：`memory/<role>/`

**不要直接改 `~/.claude/agents/`、`~/.claude/skills/team-mode`、`~/.claude/commands/learn.md`**——那些是软链，改源码才有效。

## 改动规则

1. 改角色行为 → 改 `agents/<role>.md`，同步检查 `skills/team-mode/SKILL.md` 的路由和模板是否仍然一致。
2. 改协调流程 → 改 `skills/team-mode/SKILL.md`，必要时同步 `references/`。
3. 改知识治理规则 → 改 `memory/README.md`，并检查各角色 INDEX 的维护约定。
4. 新增正式知识条目 → 只进 `rules.md` / `playbooks.md` / `cases.md`，格式见 `memory/README.md`；子 agent 只能写 `inbox.md`。
5. 新增角色 → 角色卡 + 知识库 + skill 路由表 + routing 参考 + 重跑 install。
6. 改完后运行 `scripts/status.sh`，确认软链与条目数正常。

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
