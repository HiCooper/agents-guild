#!/usr/bin/env python3
"""汇总项目 .team/runs/*.md 的协作指标（只读）。

读取每份复盘的 YAML frontmatter，输出整体与按角色的：
任务数、一次验收率、平均返工轮次、升级次数、知识晋升/下沉/丢弃数。

用法:
  ./scripts/team-metrics.py <project-dir>
  ./scripts/team-metrics.py <project-dir> --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
KNOWLEDGE_KEYS = ("promoted", "sunk", "discarded")


def scalar(value: str):
    value = value.strip().strip('"').strip("'")
    if value == "true":
        return True
    if value == "false":
        return False
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    return value


def as_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def parse_list(value: str) -> list[str]:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return [item.strip().strip('"').strip("'") for item in value.split(",") if item.strip()]


def parse_inline_map(value: str) -> dict:
    value = value.strip()
    if value.startswith("{") and value.endswith("}"):
        value = value[1:-1]
    result = {}
    for part in value.split(","):
        if ":" not in part:
            continue
        key, raw = part.split(":", 1)
        result[key.strip()] = scalar(raw)
    return result


def parse_frontmatter(text: str) -> dict | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    data = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, raw = line.split(":", 1)
        key = key.strip()
        if key == "roles":
            data[key] = parse_list(raw)
        elif key == "knowledge":
            data[key] = parse_inline_map(raw)
        else:
            data[key] = scalar(raw)
    return data


def load_runs(runs_dir: Path) -> list[dict]:
    runs = []
    for path in sorted(runs_dir.glob("*.md")):
        data = parse_frontmatter(path.read_text(encoding="utf-8"))
        if data is None:
            print(f"WARN  {path}: 缺少 frontmatter，已跳过", file=sys.stderr)
            continue
        roles = data.get("roles", [])
        if not isinstance(roles, list):
            roles = [str(roles)]
        knowledge = data.get("knowledge", {})
        if not isinstance(knowledge, dict):
            knowledge = {}
        runs.append(
            {
                "name": path.name,
                "roles": roles,
                "result": data.get("result", "unknown"),
                "first_pass": data.get("first_pass") is True,
                "rework_rounds": as_int(data.get("rework_rounds", 0)),
                "escalated": data.get("escalated") is True,
                "knowledge": {key: as_int(knowledge.get(key, 0)) for key in KNOWLEDGE_KEYS},
                "protocol_issues": as_int(data.get("protocol_issues", 0)),
            }
        )
    return runs


def summarize(runs: list[dict]) -> dict:
    total = len(runs)
    overall = {
        "runs": total,
        "first_pass": sum(1 for run in runs if run["first_pass"]),
        "rework_rounds": sum(run["rework_rounds"] for run in runs),
        "escalated": sum(1 for run in runs if run["escalated"]),
        "protocol_issues": sum(run["protocol_issues"] for run in runs),
        "knowledge": {
            key: sum(run["knowledge"][key] for run in runs) for key in KNOWLEDGE_KEYS
        },
    }
    roles: dict[str, dict] = {}
    for run in runs:
        for role in run["roles"]:
            entry = roles.setdefault(
                role,
                {
                    "tasks": 0,
                    "first_pass": 0,
                    "rework_rounds": 0,
                    "escalated": 0,
                },
            )
            entry["tasks"] += 1
            entry["first_pass"] += 1 if run["first_pass"] else 0
            entry["rework_rounds"] += run["rework_rounds"]
            entry["escalated"] += 1 if run["escalated"] else 0
    return {"overall": overall, "roles": roles}


def main() -> int:
    parser = argparse.ArgumentParser(description="汇总 .team/runs 的协作指标")
    parser.add_argument("project", help="项目根目录（包含 .team/runs/）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    runs_dir = project / ".team" / "runs"
    if not runs_dir.is_dir():
        print(f"找不到 {runs_dir}", file=sys.stderr)
        return 1

    runs = load_runs(runs_dir)
    summary = summarize(runs)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    overall = summary["overall"]
    total = overall["runs"]
    rate = overall["first_pass"] / total * 100 if total else 0.0
    avg_rework = overall["rework_rounds"] / total if total else 0.0
    print(f"# Team Metrics — {project}")
    print()
    print(f"Runs: {total}")
    print(
        f"Overall: first-pass {rate:.1f}% | avg rework {avg_rework:.1f} | "
        f"escalated {overall['escalated']} | protocol issues {overall['protocol_issues']}"
    )
    print(
        "Knowledge: "
        f"promoted {overall['knowledge']['promoted']} / "
        f"sunk {overall['knowledge']['sunk']} / "
        f"discarded {overall['knowledge']['discarded']}"
    )
    if not summary["roles"]:
        print()
        print("没有可用的角色数据（检查 frontmatter 的 roles 字段）。")
        return 0
    print()
    print("| 角色 | 任务 | 一次验收 | 平均返工 | 升级 |")
    print("|---|---:|---:|---:|---:|")
    for role, entry in sorted(summary["roles"].items()):
        role_rate = entry["first_pass"] / entry["tasks"] * 100 if entry["tasks"] else 0.0
        role_rework = entry["rework_rounds"] / entry["tasks"] if entry["tasks"] else 0.0
        print(
            f"| {role} | {entry['tasks']} | {role_rate:.0f}% | {role_rework:.1f} | "
            f"{entry['escalated']} |"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
