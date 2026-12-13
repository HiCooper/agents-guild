# 任务卡、交付单与知识候选模板

## 任务卡（task.md）

```markdown
# Task <id> — <一句话标题>

## 目标
<用户可感知的结果，不是动作清单>

## 背景
<为什么要做；相关链接/文件>

## 范围
- 做：
- 不做：

## 验收标准（逐条可判定）
- [ ] ...
- [ ] ...

## 约束
<技术栈、兼容性、风格、时间、风险>

## 涉及角色
<role: 负责什么>

## 假设与未决
- 假设：
- 待确认：
```

## 计划（plan.md）

```markdown
# Plan <id>

| 步骤 | 角色 | 依赖 | 状态 | 产出 |
|---|---|---|---|---|
| 1 | architect | - | todo | contracts/api.md |
| 2 | backend | 1 | todo | handoffs/backend.md |
| 3 | frontend | 1 | todo | handoffs/frontend.md |

## 决策记录
- YYYY-MM-DD：
```

## 架构决策记录（ADR）

触发：技术选型、数据模型、跨端契约、不可逆变更。位置：`<project>/.team/knowledge/decisions/ADR-<id>.md`。

```markdown
# ADR-<id> <决策标题>

- 状态: proposed | accepted | superseded
- 日期: YYYY-MM-DD
- 背景: <约束、现状证据、要解决的问题>
- 选项: <A / B / C，各自的成本、风险、可逆性>
- 决策: <选了什么，明确不做什么>
- 后果: <获得什么、失去什么、失效条件>
- 回滚: <怎么撤销或降级>
- 复核条件: <什么情况下重新评估>
- 来源: task:<id>
```

架构师负责产出；协调者验收时检查 ADR 是否存在、是否写了代价/回滚/复核条件。项目知识只是索引和结论，完整取舍留在 ADR。

## 交付单（handoffs/<role>.md）

```markdown
# <role> 交付单 — <task id>

- 结论：done | partial | blocked
- 完成内容：<3 行以内>

## 产出
- 文件/接口/页面/设计稿：<路径或 URL>

## 证据
- 命令：`...`
- 结果：<关键输出/测试通过数/截图路径>
- 未覆盖：<没验证到的部分，诚实列出>

## 契约变更
- 无
- 或：<字段/行为变化 + 影响方 + 需要谁确认>

## 未决与风险
- ...

## 知识候选
- 0-3 条，已写入 memory/<role>/inbox.md
```

## 知识候选（inbox.md 追加格式）

```markdown
- YYYY-MM-DD | task:<id> | 类型:rule|playbook|case|project|protocol | 观察:<发生了什么> | 建议:<触发条件 + 正确动作> | 证据:<命令/文件/用户原话>
```

## 复盘（runs/<date>-<slug>.md）

frontmatter 是机器可读的指标源；正文写判断和原因。

```markdown
---
task: <id>
date: YYYY-MM-DD
roles: [backend, frontend]
result: done | partial | abandoned
first_pass: true | false
rework_rounds: 0
escalated: false
knowledge: {promoted: 0, sunk: 0, discarded: 0}
protocol_issues: 0
---

# Run <id>

## 过程
- 角色与轮次：
- 返工原因：
- 关键决策：

## 知识处理
- 晋升 x 条 / 下沉 y 条 / 丢弃 z 条（原因）

## 协议问题
- 无 / <本次暴露的路由、分派、验收或模板问题>

## 下次改进
- ...
```

指标汇总：`scripts/team-metrics.py <project>`（只读，解析 frontmatter）。

