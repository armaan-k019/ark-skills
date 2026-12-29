#!/bin/bash
# Check that live pages answer the way they should. Read only.
# Usage: check-live.sh <base url> <path>=<code>[:<text that must be on the page>] ...
#   check-live.sh https://armaankazi.com /=200 "/setup=200:screenshot-proof" /api/private=401
# Prints one line per path and exits 1 if any differs. Redirects are not
# followed, so a page that redirects is written as 307, 308, and so on.
set -uo pipefail

[ $# -ge 2 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
base="${1%/}"; shift
body="$(mktemp)"; trap 'rm -f "$body"' EXIT
bad=0

# The page as one line, without React's <!-- --> markers and with the common
# entities decoded, so "Armaan's lab" matches however the server wrote it.
readable() {
  tr '\n' ' ' <"$1" | sed -e 's/<!--[^>]*-->//g' -e "s/&#x27;/'/g" -e "s/&#39;/'/g" \
    -e 's/&quot;/"/g' -e 's/&lt;/</g' -e 's/&gt;/>/g' -e 's/&amp;/\&/g'
}

for spec in "$@"; do
  if ! [[ "$spec" =~ ^(/.*)=([0-9]{3})(:(.*))?$ ]]; then
    echo "FAIL cannot read '$spec': write it as /path=200 or /path=200:text"; bad=1; continue
  fi
  path="${BASH_REMATCH[1]}"; code="${BASH_REMATCH[2]}"; text="${BASH_REMATCH[4]:-}"
  for try in 1 2 3; do # 000 is a dropped connection, which one retry often clears
    got="$(curl -s -o "$body" -w '%{http_code} %{redirect_url}' --max-time 30 "$base$path")"
    [ "${got%% *}" = "000" ] && [ "$try" != 3 ] && sleep 2 && continue
    break
  done
  mark="ok  "; note=""
  if [ "${got%% *}" != "$code" ]; then mark="FAIL"; note=" (expected $code)"; bad=1
  elif [ -n "$text" ] && ! readable "$body" | grep -F -- "$text" >/dev/null; then mark="FAIL"; note=" (page does not contain: $text)"; bad=1
  fi
  echo "$mark $path $got$note"
done
exit $bad
