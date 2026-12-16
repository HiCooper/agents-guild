# 服务端知识库

> 开工先读本页 + `rules.md`；按需打开 playbooks / cases。

## 角色定位

用最小、可靠、可回滚的改动交付服务端能力；先契约后实现，交付带证据。

## 必读

- [rules.md](rules.md) — 硬规则

## 按需

- [playbooks.md](playbooks.md) — 接口设计、迁移、排障打法
- [cases.md](cases.md) — 服务端事故与踩坑
- [inbox.md](inbox.md) — 待审候选

## 最近变更

- 2026-12-12 初始化：6 条种子规则
- 2026-12-12 复盘 sublime-formatters：晋升 R-007/R-008、P-001、C-001/C-002
- 2026-12-12 真机冒烟 sublime-formatters：P-001 补充宿主版本探测（Build 4215 = Python 3.14）
- 2026-12-12 修复 json-overflow：晋升 R-009、C-003
- 2026-12-16 复盘 20261216-quote-you-di：晋升 R-025（公开投影白名单）、P-012（pnpm 12 构建脚本批准）、P-013（唯一键幂等写入）
- 2026-12-12 统一命令 format_document：晋升 R-010、P-002
- 2026-12-12 临时标签内容识别：晋升 R-011，P-002 补充内容兜底
- 2026-12-12 portfolio v0 CLI：晋升 C-004、P-003/P-004；inbox 清空
- 2026-12-12 portfolio 窗口计数修复：晋升 R-012（结算只认当前 batch_id）
- 2026-12-12 portfolio skill：晋升 R-013/R-014、C-005；inbox 清空
- 2026-12-12 project lifecycle：晋升 R-015、C-006；inbox 清空
- 2026-12-12 portfolio onboarding：晋升 P-005、C-007；inbox 清空
- 2026-12-12 team reporting：晋升 P-006（上报模板走查 0 卡与 1–3 卡）；inbox 清空
- 2026-12-12 cockpit：晋升 R-016/R-017、P-007/P-008、C-008；inbox 清空
- 2026-12-12 cockpit project data：晋升 R-018、P-009；inbox 清空
- 2026-12-13 M1 reminders：R-016 扩展 meta、晋升 P-010、C-009；inbox 清空
- 2026-12-13 M2 agent reporting：晋升 R-019/R-020、C-010；inbox 清空
- 2026-12-13 V1.1 decision quality：晋升 R-021/R-022、C-011；inbox 清空
- 2026-12-13 M3 real project：晋升 R-023/R-024、C-012；inbox 清空
- 2026-12-13 知识下沉：R-012/R-013/R-015/R-017 → portfolio 项目知识；P-001/P-002 → sublime-formatters；P-005/P-006/P-009/P-010 → portfolio；rules 193→170 行
- 2026-12-13 案例分诊：C-005 下沉 portfolio（PB-009）；C-004/C-006 泛化；lint 覆盖 cases

## 维护约定

- 只追加 inbox；正式条目由协调者或 `/learn` 写入
- 项目业务规则写 `.team/knowledge/`
