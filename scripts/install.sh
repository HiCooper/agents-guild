#!/usr/bin/env bash
# 把角色、team-mode skill、/learn 命令以软链方式安装。
# 用法:
#   ./scripts/install.sh                  # 全局安装到 ~/.claude，所有项目可用
#   ./scripts/install.sh --project <dir>  # 只安装到某个项目的 .claude
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EXPECTED="$HOME/Projects/agents-guild"
if [ "$REPO" != "$EXPECTED" ]; then
  echo "警告：仓库不在 $EXPECTED，角色卡/skill 中的固定路径可能失效。" >&2
  echo "      建议移到该路径，或同步修改文档中的 ~/Projects/agents-guild。" >&2
fi
MODE="global"
PROJECT=""

usage() {
  cat <<'EOF'
用法:
  install.sh                  全局安装（~/.claude + ~/.agents/skills）
  install.sh --project <dir>  安装到指定项目的 .claude/
  install.sh --help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --project)
      MODE="project"
      PROJECT="${2:?--project 需要一个项目目录}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "未知参数: $1" >&2
      usage
      exit 2
      ;;
  esac
done

if [ "$MODE" = "global" ]; then
  BASE="$HOME/.claude"
  EXTRA_SKILLS="$HOME/.agents/skills"
else
  mkdir -p "$PROJECT"
  BASE="$(cd "$PROJECT" && pwd)/.claude"
  EXTRA_SKILLS=""
fi

AGENTS_DIR="$BASE/agents"
SKILLS_DIR="$BASE/skills"
COMMANDS_DIR="$BASE/commands"
mkdir -p "$AGENTS_DIR" "$SKILLS_DIR" "$COMMANDS_DIR"
if [ -n "$EXTRA_SKILLS" ]; then
  mkdir -p "$EXTRA_SKILLS"
fi

link() {
  local src="$1" dest="$2"
  if [ -L "$dest" ]; then
    local current
    current="$(readlink "$dest")"
    case "$current" in
      "$REPO"/*)
        ln -sfn "$src" "$dest"
        echo "updated  $dest"
        ;;
      *)
        echo "skip: $dest 已是指向 $current 的软链（不是本仓库），未覆盖。" >&2
        ;;
    esac
  elif [ -e "$dest" ]; then
    echo "skip: $dest 已存在且不是软链。先确认内容并移走，再重跑。" >&2
  else
    ln -s "$src" "$dest"
    echo "linked   $dest"
  fi
}

for f in "$REPO"/agents/*.md; do
  link "$f" "$AGENTS_DIR/$(basename "$f")"
done

link "$REPO/skills/team-mode" "$SKILLS_DIR/team-mode"
if [ -n "$EXTRA_SKILLS" ]; then
  link "$REPO/skills/team-mode" "$EXTRA_SKILLS/team-mode"
fi

link "$REPO/commands/learn.md" "$COMMANDS_DIR/learn.md"

echo
echo "安装完成（源码: ${REPO}）。"
echo "新开一个 Claude Code 会话生效；用 /agents 查看角色，用 /team-mode 进入协调模式。"
