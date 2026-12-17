# team-mode 变更记录

## 1.5.1 — 2026-12-17

- 复盘晋升加「边界门」：先回答这条会改变下一次哪个角色的哪一步协作行为；答不出、只是技术/产品/行业/项目经验 → 不进框架。
- 反模式新增「越界沉淀」。

## 1.5.0 — 2026-12-16

- 适配 DSH：分派改用 `subagent` / `subagent_fork` 的 `name` + 自包含 prompt（角色卡路径）；不再以 `subagent_type` 为前提，Claude Code 用法保留为兼容分支。
- 新增 DSH「智能体团队协作」接入：工具清单出现 `team_task_*` 时用共享任务板管理任务、依赖、认领与验收退回（含 reassign 直接进 in_progress、reopen 清 owner、blocked 前 release 的状态语义）；未开启时继续用 `.team/` 文件。
- 角色根路径解析补充 `~/.agents/skills/team-mode`（DSH）优先，保留 `.claude/agents` 回退。

## 1.4.0 — 2026-12-15

- 新增 `data-expert`（数据专家）角色：角色卡、`memory/data-expert/` 知识库（6 条种子规则 + 3 条种子打法）。
- 注册到 SKILL 角色表与路由表、`references/routing.md`、`/learn` 角色别名；新增黄金任务 G-08 与覆盖矩阵列。

## 1.3.2 — 2026-12-13

- 并行子 agent 改为软上限：默认同时最多 3 个；写入范围不重叠、契约已冻结、可独立验收时可放宽到 5 个，并在 `plan.md` 写明理由。
- 同步 coordinator 角色卡与 R-003。

## 1.3.1 — 2026-12-13

- 去掉文档与角色卡中写死的仓库克隆路径；路径统一相对仓库根目录，运行时从安装软链 `readlink` 展开 `$GUILD`。
- `install.sh` 不再要求仓库位于固定目录。

## 1.3.0 — 2026-12-13

- 复盘 frontmatter 结构化，新增 `scripts/team-metrics.py` 汇总一次验收率、返工、升级和协议问题。
- ADR 统一到 `<project>/.team/knowledge/decisions/`，验收检查代价、回滚和复核条件。
- inbox 新增 `protocol` 候选；协议问题按月晋升到 skill / routing / handoff 并 bump version。
- 黄金任务增加覆盖矩阵与结果台账（`evals/matrix.md`、`evals/results.md`）。
- 被丢弃的知识候选记录到 `memory/rejected.md`，避免重复提出。

## 1.2.0

- checkpoint / agent 上报协议；团队模式与 portfolio 集成。
