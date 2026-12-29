#!/bin/bash
# Link every skill and agent in this repo into Claude Code (~/.claude).
# Safe to run again: it only adds missing links and never replaces anything.
# Usage: ./install.sh [--check]     --check reports what is missing and exits 1
#
# The ponytail add-ons (ponytail-audit and so on) are left out on purpose; the
# README says how to link one. Hooks are not touched: they go in settings.json.
set -euo pipefail

root="$(cd "$(dirname "$0")" && pwd -P)"
home="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
check=0
case "${1:-}" in
  "") ;;
  --check) check=1 ;;
  *) sed -n '2,7p' "$0" >&2; exit 2 ;;
esac
missing=0
blocked=0

# A linked worktree disappears when its branch is done, and its links would break.
if [ -f "$root/.git" ]; then
  echo "This is a git worktree. Run install.sh from the main checkout." >&2
  exit 1
fi

link() { # source, target
  if [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]; then return; fi
  if [ -L "$2" ] && [ ! -e "$2" ]; then
    echo "broken link, not replaced: $2 -> $(readlink "$2")"; blocked=1; return
  fi
  if [ -e "$2" ]; then echo "already there, not replaced: $2"; blocked=1; return; fi
  if [ "$check" = 1 ]; then echo "missing: $2"; missing=1; return; fi
  ln -s "$1" "$2"
  echo "linked: $2"
}

[ "$check" = 1 ] || mkdir -p "$home/skills" "$home/agents"
while IFS= read -r file; do
  dir="$(dirname "$file")"
  link "$dir" "$home/skills/$(basename "$dir")"
done < <(find "$root" \( -name node_modules -o -name .git \) -prune -o -name SKILL.md -print | grep -v '/ponytail/skills/ponytail-' | sort)
for file in "$root"/agents/*.md; do
  link "$file" "$home/agents/$(basename "$file")"
done

[ "$missing" = 0 ] && [ "$blocked" = 0 ] && echo "Every skill and agent is linked."
exit $((missing || blocked))
