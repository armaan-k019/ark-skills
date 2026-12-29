#!/bin/bash
# Facts for a status report, read only: no checkout, pull, or edit. It does run
# git fetch, so "behind" is current.
# Usage: status.sh [repo dir ...]     default: every git repo directly in ~/dev
set -uo pipefail

one() {
  local d="$1" head base n url
  echo "== $(basename "$d")  ($d)"
  git -C "$d" fetch -q --prune origin 2>/dev/null || echo "  fetch failed: numbers below may be old"
  head="$(git -C "$d" branch --show-current)"
  base="$(git -C "$d" symbolic-ref -q --short refs/remotes/origin/HEAD || echo origin/main)"
  echo "  on ${head:-a detached commit}, last commit $(git -C "$d" log -1 --format='%cs %s' 2>/dev/null | cut -c1-90)"
  if git -C "$d" rev-parse -q --verify "$base" >/dev/null; then
    echo "  $base: $(git -C "$d" log -1 --format='%cs %s' "$base" | cut -c1-90)"
    echo "  this checkout is $(git -C "$d" rev-list --count "HEAD..$base") behind $base, $(git -C "$d" rev-list --count "$base..HEAD") ahead"
  fi
  n="$(git -C "$d" status --porcelain | wc -l | tr -d ' ')"
  [ "$n" = 0 ] || { echo "  uncommitted: $n"; git -C "$d" status --porcelain | head -5 | sed 's/^/    /'; }
  # Per branch, because a squash merge leaves the branch's own commits behind.
  git -C "$d" for-each-ref --format='%(refname:short)' refs/heads | while IFS= read -r b; do
    n="$(git -C "$d" rev-list --count "$b" --not --remotes)"
    [ "$n" = 0 ] && continue
    pr="$(cd "$d" && gh pr list --state merged --head "$b" --limit 1 --json number,headRefOid --jq '.[0] | select(. != null) | "\(.number) \(.headRefOid)"' 2>/dev/null)"
    if [ -n "$pr" ] && [ "${pr#* }" = "$(git -C "$d" rev-parse "$b")" ]; then continue; fi
    echo "  only on this Mac: $n commits on $b, last $(git -C "$d" log -1 --format='%cs %s' "$b" | cut -c1-70)${pr:+ (PR #${pr%% *} merged an earlier version)}"
  done
  git -C "$d" worktree list | tail -n +2 | sed 's/^/  worktree: /'

  url="$(git -C "$d" remote get-url origin 2>/dev/null)"
  case "$url" in
    *github.com*)
      if ! (cd "$d" && gh pr list --limit 20 --json number,title,isDraft,mergeable,createdAt \
        --jq '.[] | "  open PR #\(.number) \(.createdAt[0:10])\(if .isDraft then " draft" else "" end) \(.mergeable): \(.title)"' 2>/dev/null); then
        echo "  open PRs: could not read (gh failed)"
      fi
      n="$(cd "$d" && gh api "repos/{owner}/{repo}/commits/${base#origin/}/status" \
        --jq '.statuses | unique_by(.context)[] | "  \(.context) on the main branch: \(.state)"' 2>/dev/null)" && [ -n "$n" ] && echo "$n" ;;
    *) echo "  no GitHub remote" ;;
  esac

  for f in PROGRESS.md progress.md TODO.md docs/PROGRESS.md docs/context.md docs/project-state.md; do
    # The Mac's file system ignores case, so ask git for the exact name.
    [ -n "$(git -C "$d" ls-files -- "$f")" ] || continue
    echo "  $f (changed $(git -C "$d" log -1 --format=%cs -- "$f")):"
    grep -n -i -E 'blocked|needs? (you|human|armaan|review)|human_review|open question|next action|todo|waiting (on|for)' "$d/$f" | head -8 | cut -c1-180 | sed 's/^/    /'
  done
}

if [ $# -gt 0 ]; then
  repos=("$@")
else
  repos=()
  for d in "$HOME"/dev/*/; do [ -d "${d}.git" ] && repos+=("${d%/}"); done # worktrees have a .git file: listed under their repo
fi
[ ${#repos[@]} -gt 0 ] || { echo "no git repos found"; exit 1; }

out="$(mktemp -d)"; trap 'rm -rf "$out"' EXIT
i=100
for d in "${repos[@]}"; do i=$((i + 1)); one "$d" >"$out/$i" 2>&1 & done
wait
cat "$out"/*
