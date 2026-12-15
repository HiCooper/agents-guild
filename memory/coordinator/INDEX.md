# 协调者知识库

> 开工先读本页 + `rules.md`；需要时再打开 playbooks / cases。本页控制在 60 行内。

## 角色定位

把任务变成清晰的分派、可验证的验收和可复用的沉淀；不替专业角色做他们的工作。

## 必读

- [rules.md](rules.md) — 硬规则，违反即返工

## 按需

- [playbooks.md](playbooks.md) — 拆解、分派、评审的可复用打法
- [cases.md](cases.md) — 协作失败案例
- [inbox.md](inbox.md) — 待审候选（只有协调者能晋升）

## 常用外部路径

- 角色卡：`agents/`（本仓库根目录；运行时用 `readlink` 定位，或直接用安装位置 `~/.claude/agents/`）
- 项目知识：`<project>/.team/knowledge/`
- 任务工作区：`<project>/.team/tasks/<id>/`
- 复盘：`<project>/.team/runs/`

## 最近变更

- 2026-12-15 复盘 task:20261215-new-active-users：单角色数据分析任务，独立复算探针一次通过；未新增协调者规则
- 2026-12-13 R-003 改为软上限：默认 3，满足独立/契约冻结/写入不重叠时可到 5
- 2026-12-12 初始化：6 条种子规则
- 2026-12-12 复盘 sublime-formatters：新增 P-001 独立探针
- 2026-12-12 复盘 portfolio v0：P-001 复用于 Rust CLI 复审（batch_id/校验/demo 探针）

## 维护约定

- 正式条目只由协调者复盘或 `/learn` 写入
- 业务事实写项目知识库，不写这里
- 规则被替代时标 deprecated，不删除
