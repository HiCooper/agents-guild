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
- YYYY-MM-DD | task:<id> | 类型:rule|playbook|case|project | 观察:<发生了什么> | 建议:<触发条件 + 正确动作> | 证据:<命令/文件/用户原话>
```

## 复盘（runs/<date>-<slug>.md）

```markdown
# Run <id>

- 结果：done | partial | abandoned
- 角色与轮次：
- 验收一次通过：是/否
- 返工原因：
- 关键决策：
- 知识处理：晋升 x 条 / 转项目知识 y 条 / 丢弃 z 条（原因）
- 下次改进：
```
