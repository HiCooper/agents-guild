#!/usr/bin/env bash
# 查看安装状态：哪些软链存在、指向哪里、源码是否完整。
# 用法:
#   ./scripts/status.sh                  # 查看全局安装
#   ./scripts/status.sh --project <dir>  # 查看某个项目的安装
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
      echo "用法: status.sh [--project <dir>]"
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
  [ -d "$PROJECT" ] || { echo "项目目录不存在：$PROJECT" >&2; exit 1; }
  BASE="$(cd "$PROJECT" && pwd)/.claude"
  EXTRA_SKILLS=""
fi

printf '%-46s %s\n' "安装位置" "状态"
printf '%-46s %s\n' "------------------------------------------------" "--------"

check_link() {
  local dest="$1"
  if [ -L "$dest" ]; then
    printf '%-46s linked -> %s\n' "$dest" "$(readlink "$dest")"
  elif [ -e "$dest" ]; then
    printf '%-46s REAL FILE（不是软链）\n' "$dest"
  else
    printf '%-46s missing\n' "$dest"
  fi
}

for f in "$REPO"/agents/*.md; do
  check_link "$BASE/agents/$(basename "$f")"
done
check_link "$BASE/skills/team-mode"
if [ -n "$EXTRA_SKILLS" ]; then
  check_link "$EXTRA_SKILLS/team-mode"
fi
check_link "$BASE/commands/learn.md"

echo
echo "角色源码:"
for f in "$REPO"/agents/*.md; do
  printf '  %-28s %s\n' "$(basename "$f")" "$(grep -m1 '^name:' "$f" || true)"
done

echo
echo "知识库:"
for d in "$REPO"/memory/*/; do
  [ -f "$d/INDEX.md" ] || continue
  rules="$(grep -c '^### R-' "$d/rules.md" 2>/dev/null || true)"
  inbox="$(grep -c '^- ' "$d/inbox.md" 2>/dev/null || true)"
  printf '  %-28s rules=%s inbox=%s\n' "$(basename "$d")" "${rules:-0}" "${inbox:-0}"
done
