# 视觉设计待审候选（inbox）

> 追加式，不删改。
> 格式：`- YYYY-MM-DD | task:<id> | 类型:rule|playbook|case|project|protocol | 观察 | 建议 | 证据`

- 2026-12-12 | task:20261212-cockpit-redesign | 类型:rule | 观察：用户明确反感大量边框；去掉卡片/行边框后，靠三级底色 + 间距 + 字重 + 3px 选中条仍能建立清晰层级 | 建议：新增「无边框分区」规则——先定结构 hairline 白名单（≤4 处）与基础底色 3 级，再谈颜色；hover/tint 不算层级 | 证据：design/visual-spec.md 第 1 节；mock 1440/375 首屏无装饰边框
- 2026-12-12 | task:20261212-cockpit-redesign | 类型:case | 观察：暗色下用白色做 raised 失效；白卡片/选中行在 #0D1117 上不可用 | 建议：暗色 raised 用 #161B22、selected 用 #1B2430，选中识别交给 3px accent 条；不要用阴影补边界 | 证据：mock 暗色稿；卡片与选中行在画布上可辨
- 2026-12-12 | task:20261212-cockpit-redesign | 类型:rule | 观察：状态色单档无法同时满足「浅底文字 4.5:1」与「实心底白字」；#9A6700 等在白底/浅灰底处于临界 | 建议：状态色固定拆 fill / text 两档，按最不利底色（canvas/sunken/tint）校验，11px 也要求 4.5:1 | 证据：visual-spec 2.1/7；最低 4.54（text-3 on hover）
