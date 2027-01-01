#!/bin/bash
# One scheduled look at a live site. Quiet unless something changed. Read only.
# Usage: watch.sh <state file> <base url> <path>=<code>[:<text>] ...   (checks as in ship-live's check-live.sh)
# Prints DOWN after two failed looks in a row and UP when it recovers, otherwise nothing.
# Exits 1 when it prints DOWN, 2 if it could not run, 0 otherwise.
set -uo pipefail

[ $# -ge 3 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
state="$1"; shift
check="$(cd "$(dirname "$0")/../../ship-live/scripts" 2>/dev/null && pwd)/check-live.sh"
[ -x "$check" ] || { echo "cannot find ship-live/scripts/check-live.sh" >&2; exit 2; }

was="$(cat "$state" 2>/dev/null || echo up)"   # up, failed-once, or down
out="$("$check" "$@")"; code=$?
case "$code" in
  0) now=up ;;
  1) if [ "$was" = up ]; then now=failed-once; else now=down; fi ;;
  *) echo "$out" >&2; exit 2 ;;
esac
printf '%s\n' "$now" >"$state" || { echo "cannot write $state, so a repeat failure would be missed" >&2; exit 2; }

if [ "$now" = down ] && [ "$was" != down ]; then
  echo "DOWN $1"; grep '^FAIL' <<<"$out"; exit 1
elif [ "$now" = up ] && [ "$was" = down ]; then
  echo "UP $1"
fi
exit 0
