# 前端失败案例（C）

### C-001 改了内嵌 HTML 但浏览器仍是旧页面
- 现象: 修改 `assets/index.html` 后刷新 8766，class 标签/新 KPI 没有出现
- 根因: Rust `include_str!` 在编译期把 HTML 打进二进制；未重建就重启服务，仍加载旧资源
- 正确做法: 先 `cargo build`，再重启 serve（或临时端口），然后做 DOM/截图验证
- 预防: R-007
- 来源: task:20261213-v11-decision-quality · 2026-12-13

### C-002 只走 UI 测不到“客户端不该发”的 R3 路径
- 现象: R3 二次确认在 UI 上正确拦截，但 Host 是否也拒绝未确认请求没有证据
- 根因: UI 拦截时请求永远不会发出，端到端走查只验证了正常路径
- 正确做法: 分两层验证：UI 交互 + 直接用带登录 cookie/信封的 POST 调 Host route，断言服务端返回 `portfolio/r3-confirm-required`；带 confirm 才成功
- 预防: 对安全边界同时测 UI 与 Host
- 来源: task:20261213-m3-real-project · 2026-12-13
