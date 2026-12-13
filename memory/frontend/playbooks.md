# 前端可复用打法（P）

### P-001 底部常驻条（deprecated）
- 状态: deprecated（2026-12-13 用户否定该形态）
- 说明: 不要用 `shell.bottom` + 展开面板承载全局功能；改用 `sidebar.panellist` + keyed `main`，见 R-010 / P-002。
- 来源: task:20261213-m3-real-project · 2026-12-13

### P-002 DSH 原生全局页面布局
- 适用: 需要在 DSH main 区放一个完整功能页
- 步骤: 1) `max-width:960px; margin:0 auto`；2) `padding: calc(28px + var(--dsh-frame-top-clearance,0px)) clamp(24px,4vw,48px) 48px`；3) 一级标题 20/28/500，页头按钮 32px 高/13px/16px 圆角；4) 390px 下 `20px + clearance` / 16px / 32px；5) 用 DSH alias token，不另造视觉体系
- 验证: CDP 断言标题字号、内容列宽、移动端 padding、无横向滚动；与 Plugins/TaskManager 视觉节奏一致
- 来源: task:20261213-m3-real-project · 2026-12-13

### P-003 跨页面提醒：apply 级 store + 两处订阅
- 适用: 需要在侧栏/图标常驻提醒，同时有一个详情页
- 步骤: 1) 在插件 `apply` 创建 store `{status,items,error}`；2) 扫描定时器放 `ctx.effect`，页面开关不重建；3) 页面与侧栏图标分别 `useSyncExternalStore` 同一快照；4) 页面挂载时 `setProjects` 做项目映射，不改扫描生命周期
- 验证: 打开/关闭页面后扫描仍继续；侧栏圆点更新；页面列表同步；卸载 abort、无重复定时器
- 来源: task:20261213-m3-session-attention · 2026-12-13
