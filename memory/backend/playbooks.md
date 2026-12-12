# 服务端可复用打法（P）

### P-001 Sublime Text 插件无 GUI 单测
- 适用: 开发/验收 Sublime Text 3/4 Python 插件，且当前环境没有可自动化的 ST GUI
- 步骤:
  0. 先确认 ST 版本与插件宿主版本：看进程 `plugin_host-X.Y`；不要假设是 3.8（本机 Build 4215 为 Python 3.14），代码保持保守兼容
  1. 测试里构造 `sublime` / `sublime_plugin` 的 `types.ModuleType` stub：`Region`（begin/end/empty）、`status_message`、`TextCommand.__init__`
  2. 注入 `sys.modules`，把包根加入 `sys.path`，再导入插件模块
  3. 用 FakeView 实现 `sel/substr/size/replace`，覆盖整文件、首个非空选区、异常不改 buffer、状态消息
  4. 抽象基类不要以 `Command` 结尾，否则 ST 会把它注册成可调用命令
  5. GUI 只保留手动冒烟清单（命令面板出现、Console 无异常、一次 undo）
- 验证: 64 个用例 + 真机 ST Build 4215 冒烟（一次 undo、选区、非法输入/溢出不改 buffer、SQL 幂等）通过；宿主实测 Python 3.14，代码保持 3.8 兼容
- 来源: task:20261212-json-sql-format · 2026-12-12

### P-002 编辑器命令：语法优先、内容兜底
- 适用: 一个命令需要按当前文件语法或内容选择实现（JSON / SQL，未来扩展 XML、YAML）
- 步骤:
  1. 先用 `view.match_selector(0, "source.json")` / `"source.sql"` 做 scope 判定（前缀匹配，`source.json.comments` 也能命中）
  2. 再用 `view.settings().get("syntax", "").lower()` 含 `json`/`sql` 兜底
  3. 都没有时，对**实际要处理的文本**（选区优先，否则整 buffer）做内容检测：纯空白 → NothingToFormat；`{`/`[` 开头 → JSON（非法也交给 JSON 报错）；`json.loads` 成功（含标量）→ JSON；SQL 分词含关键字 → SQL；否则抛带消息的自定义异常
  4. 把待处理文本传给 `_get_transform(source)`，复用选区/替换/错误处理，不复制逻辑
  5. 状态栏优先用异常消息，空消息回退通用文案
  6. 测试 stub 给 FakeView 补 `match_selector` 与 `settings`
- 验证: 75 tests + 真机 ST Plain Text JSON/SQL/随机文本
- 来源: task:20261212-format-document · 2026-12-12；20261212-temp-buffer-detect 补充内容兜底

## 模板

### P-003 <名称>
- 适用:
- 步骤:
- 验证:
- 来源:
