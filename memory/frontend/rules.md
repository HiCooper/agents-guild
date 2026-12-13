# 前端硬规则（R）

### R-001 不臆造后端接口
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 契约缺字段、缺错误码、行为不明
- 规则: 停下来报告协调者，按冻结契约实现；不靠猜字段名和返回结构
- 反例: 前端按 `data.list` 写死，实际返回 `data.items`
- 验证: 代码中的请求/响应类型与契约文件一致

### R-002 数据视图覆盖全部状态
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 渲染任何远程数据
- 规则: loading / empty / error / 无权限 / 极值都要有明确界面与恢复路径
- 反例: 只做成功态，接口失败白屏
- 验证: 逐状态手动或测试覆盖

### R-003 样式与文案不硬编码
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 写颜色、间距、字号、圆角、用户可见文案
- 规则: 用 token / 设计变量 / i18n 常量；缺少 token 先找视觉设计确认
- 反例: 页面里散落 `#3b82f6`、`13px`、中文写死
- 验证: 搜索无裸色值/裸字号；文案可从常量表找到

### R-004 状态单一来源
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 组件间共享或派生状态
- 规则: 只保留一个可写来源；派生值实时计算或用选择器，不复制多份同步
- 反例: 同一份筛选条件存在 store、URL、组件 state 三处
- 验证: 状态变更路径唯一，刷新/回退不丢

### R-005 交付附运行或截图证据
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 声明 done
- 规则: 给出启动命令 + 截图/录屏/测试输出；没有证据不算完成
- 反例: 只改代码没跑，交付单写「应该没问题」
- 验证: 交付单有可复现证据路径

### R-006 可访问性底线
- 状态: active
- 来源: 种子 2026-12-12
- 触发: 写交互控件
- 规则: 键盘可达、语义标签正确、焦点可见、文本对比度达标；图片有替代文本
- 反例: 用 div 做按钮，键盘无法触发
- 验证: 键盘走查 + 对比度检查

### R-007 内嵌资源的页面改动必须重建宿主再验收
- 状态: active
- 来源: task:20261213-v11-decision-quality · 2026-12-13
- 触发: 项目用 `include_str!` / 打包器把 HTML/CSS/JS 编进二进制或产物
- 规则: 改页面后先重建宿主（如 `cargo build`/`cargo build --release`）并重启 serve，再刷新页面做 DOM/截图验收；不能只刷新浏览器
- 反例: 改了 HTML，8766 仍是旧二进制，class 标签验证不生效
- 验证: 重建后页面含新文案/字段；重启前后行为差异可复现

### R-008 质量指标区分“请求失败 / 无样本 / 有值”
- 状态: active
- 来源: task:20261213-v11-decision-quality · 2026-12-13
- 触发: 展示准确率、比率、均值等质量指标
- 规则: 请求失败显示 `—`；请求成功但分母为 0（`null`）显示“暂无样本”；有值按约定精度显示，不用 0 冒充 null
- 反例: 无样本显示 0% 准确率，或接口失败显示“暂无样本”掩盖故障
- 验证: 拦截接口显示 `—`；`accuracy=null` 显示“暂无样本”；有值显示百分比

### R-009 轮询型 Slot 组件不要把不稳定 t 放进 effect 依赖
- 状态: active
- 来源: task:20261213-m3-real-project · 2026-12-13
- 触发: DSH slot / React 组件每 30s 轮询，翻译函数由 slot props 注入
- 规则: 用 `trRef.current = t` 持有最新翻译，`load` 的 `useCallback` 依赖保持 `[]`；否则 t 每次 render 变化会重建 interval，形成 load→setState→render→load 自激
- 反例: 轮询 interval 被反复清理重建，网络请求风暴
- 验证: CDP 观察 30s 内请求次数稳定；组件不反复 mount/unmount

### R-010 DSH 全局功能入口用 sidebar.panellist + keyed main
- 状态: active
- 来源: task:20261213-m3-real-project · 2026-12-13（用户明确否定底部常驻条）
- 触发: 给 DSH Web 增加一个全局功能/页面（不绑定某一个 Session）
- 规则: 左侧入口注册到 `sidebar.panellist`（id + order + label 函数 + inline currentColor SVG），主内容注册到 keyed `main`（相同 key）；侧栏自动处理按钮、选中态和 panel 切换。不要自画侧栏行、不要用 `shell.bottom` 常驻条或 overlay 充当主页面
- 反例: 底部条 + 展开面板，被用户判定“太丑”；自绘侧栏行失去 DSH 选中/键盘/折叠行为
- 验证: 侧栏按钮文本正确、`aria-current="page"`、主区挂载；`shell.bottom` 内无插件节点；`package.json` client inject 含 `@deepseek-ai/dsh-client-ui-sidebar`

### R-011 DSH Client 行字段与 Host 类型不完全一致
- 状态: active
- 来源: task:20261213-m3-session-attention · 2026-12-13
- 触发: 读取 `ctx.sessions.list` / `ctx.workspaces.list` 的 Client 快照
- 规则: 同时接受 `id` 与 `sessionId`；`agentAvailable` 等 Host 字段可能被 Client 剥离，缺省不参与过滤、显式 false 才排除；纯函数测试同时覆盖两种形状
- 反例: 照抄 Host 类型只读 `sessionId`，Client 行全量取不到 id
- 验证: 单测两种形状均通过；桌面 UI 空态无报错

### R-012 `ctx.remote.<ns>` 必须同时 inject `remote` 和 `remote.<ns>`
- 状态: active
- 来源: task:20261213-m3-session-attention · 2026-12-13
- 触发: 客户端插件调用 `ctx.remote.session.state`、`ctx.remote.account.getBalance` 等命名空间
- 规则: 客户端 `inject` 同时列 `'remote'` 与 `'remote.session'`（或对应命名空间）；只写 `remote` 拿不到命名空间
- 反例: 扫描静默失败 / `ctx.remote.session` undefined
- 验证: 参照 `dsh-client-ui-model-selection` 的 inject；页面空态无 console error
