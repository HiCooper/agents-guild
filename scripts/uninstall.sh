#!/usr/bin/env bash
# 只删除指向本仓库的软链，绝不删除源码或用户自己的真实文件。
# 用法:
#   ./scripts/uninstall.sh                  # 全局卸载
#   ./scripts/uninstall.sh --project <dir>  # 从某个项目卸载
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="global"
PROJECT=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --project)
      MODE="project"
      PROJECT="${2:?--project 需要一个项目目录}"
      shift 2
      ;;
    -h|--help)
      echo "用法: uninstall.sh [--project <dir>]"
      exit 0
      ;;
    *)
      echo "未知参数: $1" >&2
      exit 2
      ;;
  esac
done

if [ "$MODE" = "global" ]; then
  BASE="$HOME/.claude"
  EXTRA_SKILLS="$HOME/.agents/skills"
else
  BASE="$(cd "$PROJECT" && pwd)/.claude"
  EXTRA_SKILLS=""
fi

remove_link() {
  local dest="$1"
  [ -L "$dest" ] || return 0
  local target
  target="$(readlink "$dest")"
  case "$target" in
    "$REPO"/*)
      rm "$dest"
      echo "removed  $dest"
      ;;
    *)
      echo "skip:    $dest -> $target（不指向本仓库）"
      ;;
  esac
}

for f in "$REPO"/agents/*.md; do
  remove_link "$BASE/agents/$(basename "$f")"
done
remove_link "$BASE/skills/team-mode"
remove_link "$BASE/skills/portfolio"
if [ -n "$EXTRA_SKILLS" ]; then
  remove_link "$EXTRA_SKILLS/team-mode"
  remove_link "$EXTRA_SKILLS/portfolio"
fi
remove_link "$BASE/commands/learn.md"

echo "卸载完成。源码仍在 ${REPO}。"
