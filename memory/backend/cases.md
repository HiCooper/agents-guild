# 服务端失败案例（C）

### C-001 JSON 重复 key 被静默覆盖
- 现象: 格式化后对象只剩最后一个重复 key，数据静默丢失
- 根因: `json.loads` 默认后者覆盖前者
- 正确做法: `object_pairs_hook` 检测重复并抛 `ValueError`，命令层捕获后不改 buffer
- 预防: 严格 JSON 入口显式设置 `object_pairs_hook`
- 来源: task:20261212-json-sql-format · 2026-12-12

### C-002 Python json 接受非标准常量
- 现象: `NaN` / `Infinity` / `-Infinity` 被原样输出，产生非法 JSON
- 根因: `json.loads` 默认 `parse_constant` 把三者转成 nan/inf
- 正确做法: `parse_constant` 抛 `ValueError`；命令层捕获提示且不改 buffer
- 预防: 严格 JSON 入口显式设置 `parse_constant`；数值溢出见 C-003 / R-009
- 来源: task:20261212-json-sql-format · 2026-12-12

### C-003 合法数字字面量溢出成 Infinity
- 现象: `1e999` 是合法 JSON 数字，但格式化后输出 `Infinity`（非法 JSON）
- 根因: `json.loads` 把 `1e999` 解析为 inf；`parse_constant` 只拦字面量 `NaN`/`Infinity`，不拦数值溢出
- 正确做法: `parse_float` 回调中 `float(value)` 后 `math.isfinite` 校验，非有限抛 `ValueError("Number out of range: <lexeme>")`
- 预防: R-009
- 来源: task:20261212-json-overflow · 2026-12-12

## 模板

### C-004 <名称>
- 现象:
- 根因:
- 正确做法:
- 预防: R-xxx
- 来源: task:<id>
