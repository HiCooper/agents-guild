#!/usr/bin/env bash
# 安装 git pre-commit 钩子：每次提交前校验暂存区里的知识库与角色卡。
# 用法: ./scripts/install-hooks.sh
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! git -C "$REPO" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "不是 git 仓库：$REPO" >&2
  exit 1
fi

# 尊重 core.hooksPath，并在 linked worktree 中落到共享 hooks 目录
HOOKS_DIR="$(git -C "$REPO" config --get core.hooksPath || true)"
if [ -z "$HOOKS_DIR" ]; then
  HOOKS_DIR="$(git -C "$REPO" rev-parse --git-path hooks)"
fi
case "$HOOKS_DIR" in
  /*) ;;
  *) HOOKS_DIR="$REPO/$HOOKS_DIR" ;;
esac
HOOK="$HOOKS_DIR/pre-commit"
mkdir -p "$HOOKS_DIR"

MARKER="由 agents-guild/scripts/install-hooks.sh 生成"
if [ -e "$HOOK" ] && ! grep -qF "$MARKER" "$HOOK"; then
  BACKUP="$HOOK.bak.$(date +%Y%m%d%H%M%S)"
  cp "$HOOK" "$BACKUP"
  echo "已备份现有 pre-commit → $BACKUP"
fi

cat > "$HOOK" <<'EOF'
#!/usr/bin/env bash
# 由 agents-guild/scripts/install-hooks.sh 生成
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"

# 校验暂存区而非工作区：改了没 add 的版本不会被误放行，也不会误伤未暂存改动
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git -C "$REPO" checkout-index --all --prefix="$TMP/"

python3 "$REPO/scripts/lint-memory.py" --root "$TMP" --external-root "$REPO/.." || {
  echo
  echo "知识库校验未通过。修完再提交，或 git commit --no-verify 跳过（不推荐）。" >&2
  exit 1
}
EOF

chmod +x "$HOOK"
echo "已安装 pre-commit → $HOOK"
echo "卸载：rm $HOOK"
