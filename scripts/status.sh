#!/usr/bin/env bash
# 查看安装状态：哪些软链存在、指向哪里、源码是否完整。
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE="$HOME/.claude"
EXTRA_SKILLS="$HOME/.agents/skills"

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
check_link "$BASE/skills/portfolio"
check_link "$EXTRA_SKILLS/team-mode"
check_link "$EXTRA_SKILLS/portfolio"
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
