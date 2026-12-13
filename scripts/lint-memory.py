#!/usr/bin/env python3
"""校验角色知识库的结构与治理约束。

把 memory/README.md 里的散文规则变成可执行检查：
  - 目录齐五件套、INDEX/rules 行数预算
  - 规则/打法/案例的 ID 唯一、字段完整、状态合法
  - deprecated 必须指向替代条目
  - 案例「预防」中引用的 R-xxx 必须真实存在
  - inbox 候选行格式、残留「（暂无）」占位
  - `memory/rejected.md` 丢弃候选台账格式与角色名
  - 角色卡 frontmatter（name 与文件名一致、tools 必填且禁止 Agent 工具）
  - 疑似项目专属知识（提示下沉到 <project>/.team/knowledge/）

用法:
  ./scripts/lint-memory.py            # 检查，有 error 时退出码 1
  ./scripts/lint-memory.py --strict   # warning 也算失败
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROLE_FILES = ["INDEX.md", "rules.md", "playbooks.md", "cases.md", "inbox.md"]
RULES_MAX_LINES = 200
INDEX_MAX_LINES = 60

RULE_FIELDS = ["状态", "来源", "触发", "规则", "反例", "验证"]
PLAYBOOK_FIELDS = ["适用", "步骤", "验证", "来源"]
CASE_FIELDS = ["现象", "根因", "正确做法", "预防", "来源"]

ENTRY_RE = re.compile(r"^### (R|P|C)-(\d{3})\s+(.*)$")
TEMPLATE_MARKERS = ("<名称>", "<一句话", "<一句话规则名>", "<一句话案例名>", "<一句话打法名>")
INBOX_RE = re.compile(
    r"^- \d{4}-\d{2}-\d{2} \| task:\S+ \| 类型:(rule|playbook|case|project|protocol) \| .+ \| .+ \| .+$"
)
PLACEHOLDER_RE = re.compile(r"^\s*[（(]\s*暂无\s*[)）]\s*$")
REJECTED_RE = re.compile(
    r"^- \d{4}-\d{2}-\d{2} \| [a-z][a-z0-9-]* \| (rule|playbook|case|project|protocol) \| .+ \| .+ \| task:\S+$"
)
# 拆开写，避免本文件自身被硬编码路径检查误报
ABS_HOME_MARKERS = ("/" + "Users/", "/" + "home/")
PROJECT_HINTS = [
    *ABS_HOME_MARKERS,
    "~/Projects/",
    "dsh-client-ui",
    "dsh-plugins",
    "dsh web",
    "sidebar.panellist",
    "ctx.remote.",
    "portfolio.db",
    "PORTFOLIO_",
    "cs report",
    "cs audit",
    "cs project",
    "cs --json",
    "cs decide",
    "sublime_plugin",
    "plugin_host",
    "cockpit",
    "batches",
    "attention_",
    "today --peek",
]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, msg: str) -> None:
        self.errors.append(f"{where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"{where}: {msg}")


def parse_entries(path: Path, kind: str) -> list[dict]:
    """把 `### R-001 标题` 切成条目，收集 `- 字段: 值` 与所在行号。"""
    entries: list[dict] = []
    current: dict | None = None
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        match = ENTRY_RE.match(line)
        if match:
            if current:
                entries.append(current)
            current = {
                "kind": match.group(1),
                "id": f"{match.group(1)}-{match.group(2)}",
                "num": int(match.group(2)),
                "title": match.group(3).strip(),
                "line": lineno,
                "fields": {},
                "lines": [line],
                "template": any(m in match.group(3) for m in TEMPLATE_MARKERS),
            }
            continue
        if current is None:
            continue
        if line.startswith("### ") or re.match(r"^##\s", line):
            entries.append(current)
            current = None
            continue
        current["lines"].append(line)
        field = re.match(r"^- ([^:：]+)[:：]\s*(.*)$", line)
        if field:
            key = field.group(1).strip()
            value = field.group(2).strip()
            current["fields"].setdefault(key, value)
            current["fields"][key] = value if key not in current["fields"] else current["fields"][key]
            # 续行（步骤列表等）归到上一个字段
            current["last_field"] = key
        elif current.get("last_field") and line.strip():
            key = current["last_field"]
            current["fields"][key] = (current["fields"].get(key, "") + "\n" + line.strip()).strip()
    if current:
        entries.append(current)
    return [e for e in entries if e["kind"] == kind]


MOVED_HEADING = "已下沉"
MOVED_LINE_RE = re.compile(r"^- ((?:R|P|C)-\d{3})\s*(?:→|->)\s*(\S+)")


def check_ids(report: Report, path: Path, entries: list[dict], where: str) -> None:
    seen: set[str] = set()
    for entry in entries:
        if entry["id"] in seen:
            report.error(where, f"{entry['id']} 重复（第 {entry['line']} 行）")
        seen.add(entry["id"])


def check_moved(
    report: Report, path: Path, entries: list[dict], where: str, external_root: Path
) -> None:
    """`## 已下沉…` 小节登记迁出的编号：必须指向真实文件，且不得与新条目撞号。"""
    live = {e["id"] for e in entries}
    text = path.read_text(encoding="utf-8")
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = MOVED_HEADING in line
            continue
        if not in_section or not line.strip():
            continue
        match = MOVED_LINE_RE.match(line)
        if not match:
            continue
        moved_id, target = match.group(1), match.group(2).strip("`")
        if moved_id in live:
            report.error(where, f"{moved_id} 同时存在于正文和「已下沉」登记，删除其中一处")
        if "/" not in target and ".md" not in target:
            continue
        repo_root = path.parent.parent.parent
        candidates = [repo_root / target, external_root / target]
        if any(c.exists() for c in candidates):
            continue
        first_segment = target.split("/", 1)[0]
        if (repo_root / first_segment).exists():
            # 仓库内的迁移目标缺失属于真错误
            report.error(where, f"{moved_id} 的迁移目标不存在：{target}")
        else:
            # 外部项目仓库可能不在同级目录（干净克隆、CI、worktree），降为 warning
            report.warn(
                where,
                f"{moved_id} 的迁移目标当前不可验证：{target}（外部项目仓库不在同级目录）",
            )


def check_fields(report: Report, entries: list[dict], required: list[str], where: str) -> None:
    for entry in entries:
        if entry["template"]:
            continue
        for key in required:
            if not entry["fields"].get(key):
                report.error(where, f"{entry['id']}（第 {entry['line']} 行）缺少字段「{key}」")


def check_project_hints(report: Report, entry: dict, where: str) -> None:
    """正文含项目专属标记时提示下沉；`来源` 是溯源元数据，不参与判断。"""
    content = "\n".join(
        line for line in entry["lines"] if not line.lstrip().startswith("- 来源")
    )
    for marker in PROJECT_HINTS:
        if marker in content:
            report.warn(
                where,
                f"{entry['id']} 含项目专属标记「{marker}」，考虑下沉到 <project>/.team/knowledge/",
            )
            return


def check_rules(report: Report, path: Path, where: str, external_root: Path) -> list[dict]:
    entries = parse_entries(path, "R")
    check_ids(report, path, entries, where)
    check_moved(report, path, entries, where, external_root)
    check_fields(report, entries, RULE_FIELDS, where)
    for entry in entries:
        if entry["template"]:
            continue
        status = entry["fields"].get("状态", "")
        if status not in {"active", "deprecated"}:
            report.error(where, f"{entry['id']} 状态非法：{status!r}（只能是 active/deprecated）")
        if status == "deprecated":
            body = "\n".join(entry["lines"]).replace(entry["id"], "")
            moved = ".team/knowledge" in body or "迁移" in body
            replaced = re.search(r"R-\d{3}", body) is not None
            if not (moved or replaced):
                report.error(where, f"{entry['id']} 已 deprecated 但未指向替代条目或迁移目标")
        check_project_hints(report, entry, where)
    return entries


def check_playbooks(report: Report, path: Path, where: str, external_root: Path) -> list[dict]:
    entries = parse_entries(path, "P")
    check_ids(report, path, entries, where)
    check_moved(report, path, entries, where, external_root)
    check_fields(report, entries, PLAYBOOK_FIELDS, where)
    for entry in entries:
        if entry["template"]:
            continue
        status = entry["fields"].get("状态", "active")
        if not status.startswith(("active", "deprecated")):
            report.error(where, f"{entry['id']} 状态非法：{status!r}")
        check_project_hints(report, entry, where)
    return entries


def check_cases(
    report: Report, path: Path, where: str, rule_ids: set[str], external_root: Path
) -> list[dict]:
    entries = parse_entries(path, "C")
    check_ids(report, path, entries, where)
    check_moved(report, path, entries, where, external_root)
    check_fields(report, entries, CASE_FIELDS, where)
    for entry in entries:
        if entry["template"]:
            continue
        prevention = entry["fields"].get("预防", "")
        for ref in re.findall(r"R-\d{3}", prevention):
            if ref not in rule_ids:
                report.error(where, f"{entry['id']} 的「预防」指向不存在的规则 {ref}")
        check_project_hints(report, entry, where)
    return entries


def check_inbox(report: Report, path: Path, where: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    candidates = 0
    placeholder_line = None
    for lineno, line in enumerate(lines, start=1):
        if PLACEHOLDER_RE.match(line):
            placeholder_line = lineno
            continue
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        candidates += 1
        if not INBOX_RE.match(line):
            report.error(
                where,
                f"inbox 第 {lineno} 行不符合候选格式：{stripped[:60]}",
            )
    if placeholder_line and candidates:
        report.error(
            where,
            f"inbox 第 {placeholder_line} 行残留「（暂无）」占位，但下面已有 {candidates} 条候选",
        )


def check_index(report: Report, path: Path, where: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = len(text.splitlines())
    if count > INDEX_MAX_LINES:
        report.error(where, f"INDEX.md 有 {count} 行，超过预算 {INDEX_MAX_LINES} 行")
    if "最近变更" not in text:
        report.error(where, "INDEX.md 缺少「最近变更」小节")


ABS_PATH_RE = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+")
ABS_PATH_SCAN_DIRS = ["agents", "memory", "skills", "commands", "scripts", "evals"]
ABS_PATH_SUFFIXES = {".md", ".py", ".sh", ".json", ".yaml", ".yml"}


def check_abs_paths(report: Report, root: Path) -> None:
    """仓库文档、脚本与配置不得硬编码家目录绝对路径，一律用 ~ 或相对路径。"""
    paths: list[Path] = []
    for dirname in ABS_PATH_SCAN_DIRS:
        base = root / dirname
        if base.is_dir():
            paths.extend(sorted(base.rglob("*")))
    # 根目录文档与配置（AGENTS.md / README.md / ONBOARDING.md / *.json 等）
    paths.extend(sorted(p for p in root.iterdir() if p.is_file()))
    for path in paths:
        if not path.is_file() or path.suffix not in ABS_PATH_SUFFIXES:
            continue
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if ABS_PATH_RE.search(line):
                report.error(rel, f"第 {lineno} 行含硬编码家目录绝对路径，改用 ~ 或相对路径")


def check_agents(report: Report, agents_dir: Path) -> None:
    if not agents_dir.is_dir():
        report.error("agents/", "目录不存在")
        return
    for path in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{path.name}"
        text = path.read_text(encoding="utf-8")
        front = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not front:
            report.error(rel, "缺少 frontmatter")
            continue
        body = front.group(1)
        name = re.search(r"^name:\s*(.+)$", body, re.MULTILINE)
        if not name:
            report.error(rel, "frontmatter 缺少 name")
        elif name.group(1).strip() != path.stem:
            report.error(rel, f"name={name.group(1).strip()!r} 与文件名不一致")
        if not re.search(r"^description:\s*\S", body, re.MULTILINE):
            report.error(rel, "frontmatter 缺少 description")
        # 捕获 `tools:` 所在行及其缩进续行，避免折叠/列表写法把 Agent 藏在下一行
        tools = re.search(r"^tools:\s*(.*(?:\n[ \t]+.*)*)", body, re.MULTILINE)
        if not tools:
            report.error(rel, "frontmatter 缺少 tools（不能依赖默认继承全部工具）")
        elif re.search(r"\bAgent\b", tools.group(1)):
            report.error(rel, "tools 含 Agent：子 agent 不允许再 spawn 子 agent")


def check_rejected(report: Report, path: Path, role_names: set[str]) -> None:
    """`memory/rejected.md`：丢弃候选的一行格式与角色名必须合法。"""
    where = f"memory/{path.name}"
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ">", "```")):
            continue
        match = REJECTED_RE.match(stripped)
        if not match:
            report.error(
                where,
                f"第 {lineno} 行不符合丢弃格式：{stripped[:60]}",
            )
            continue
        role = stripped.split("|")[1].strip()
        if role not in role_names:
            report.error(where, f"第 {lineno} 行的角色不存在：{role}")


def check_role_pairing(report: Report, root: Path) -> None:
    """角色卡与知识库必须一一配对（AGENTS.md 新增角色规则）。"""
    memory = root / "memory"
    agents_dir = root / "agents"
    if not memory.is_dir() or not agents_dir.is_dir():
        return
    memory_roles = {
        p.name for p in memory.iterdir() if p.is_dir() and not p.name.startswith(".")
    }
    agent_names = {p.stem for p in agents_dir.glob("*.md")}
    for name in sorted(agent_names - memory_roles):
        report.error(f"agents/{name}.md", f"缺少对应知识库 memory/{name}/")
    for name in sorted(memory_roles - agent_names):
        report.error(f"memory/{name}/", f"缺少对应角色卡 agents/{name}.md")


def lint(root: Path, strict: bool, external_root: Path | None = None) -> int:
    report = Report()
    external_root = external_root or root.parent
    memory = root / "memory"
    if not memory.is_dir():
        report.error("memory/", "目录不存在")
        return finish(report, strict)

    for role_dir in sorted(p for p in memory.iterdir() if p.is_dir()):
        role = role_dir.name
        for fname in ROLE_FILES:
            if not (role_dir / fname).is_file():
                report.error(f"memory/{role}/", f"缺少 {fname}")
        where_rules = f"memory/{role}/rules.md"
        where_pb = f"memory/{role}/playbooks.md"
        where_cases = f"memory/{role}/cases.md"

        rules: list[dict] = []
        rule_ids: set[str] = set()
        if (role_dir / "rules.md").is_file():
            rules = check_rules(report, role_dir / "rules.md", where_rules, external_root)
            rule_ids = {e["id"] for e in rules}
            count = len((role_dir / "rules.md").read_text(encoding="utf-8").splitlines())
            if count > RULES_MAX_LINES:
                report.error(
                    where_rules,
                    f"{count} 行，超过预算 {RULES_MAX_LINES} 行（合并同主题规则或把项目细节下沉到 .team/knowledge/）",
                )
        if (role_dir / "playbooks.md").is_file():
            check_playbooks(report, role_dir / "playbooks.md", where_pb, external_root)
        if (role_dir / "cases.md").is_file():
            check_cases(report, role_dir / "cases.md", where_cases, rule_ids, external_root)
        if (role_dir / "inbox.md").is_file():
            check_inbox(report, role_dir / "inbox.md", f"memory/{role}/inbox.md")
        if (role_dir / "INDEX.md").is_file():
            check_index(report, role_dir / "INDEX.md", f"memory/{role}/INDEX.md")

    check_agents(report, root / "agents")
    check_role_pairing(report, root)
    if (memory / "rejected.md").is_file():
        role_names = {
            p.name for p in memory.iterdir() if p.is_dir() and not p.name.startswith(".")
        }
        check_rejected(report, memory / "rejected.md", role_names)
    check_abs_paths(report, root)
    return finish(report, strict)


def finish(report: Report, strict: bool) -> int:
    for line in report.errors:
        print(f"ERROR  {line}")
    for line in report.warnings:
        print(f"WARN   {line}")
    print()
    print(f"{len(report.errors)} error(s), {len(report.warnings)} warning(s)")
    if report.errors:
        return 1
    if strict and report.warnings:
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="校验角色知识库结构与治理约束")
    parser.add_argument("--strict", action="store_true", help="warning 也视为失败")
    parser.add_argument("--root", default=None, help="仓库根目录（默认取脚本上级目录）")
    parser.add_argument(
        "--external-root",
        default=None,
        help="外部项目仓库所在目录（默认取 --root 的上级目录）",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    external_root = Path(args.external_root).resolve() if args.external_root else root.parent
    return lint(root, args.strict, external_root)


if __name__ == "__main__":
    sys.exit(main())
