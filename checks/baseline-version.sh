#!/usr/bin/env bash
# Flags repos whose steering file is pinned to an old baseline.
#
# cookbook §7 (keeping baselines in sync) · status: Adopting · purpose: Flags repos whose CLAUDE.md carries an older baseline version than the kit's
#
#   ./checks/baseline-version.sh              the repo you are standing in
#   ./checks/baseline-version.sh ~/work/* sweep every repo under a root
#
# The baseline is one source of truth, but each repo holds a working copy, so the
# copies go stale silently. This is the "lightweight check" §7 names: it does not
# update anything, it tells you which repos owe a pull-forward. Run it at the
# bi-weekly refresh (§15).
#
# Exit 0 = every repo current. Exit 1 = at least one stale, unstamped, or missing.
#
# Obsolete when: repos consume the baseline by reference rather than by copy.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASELINE="$HERE/../baseline/CLAUDE.md"

stamp_of() { grep -m1 -oE 'BASELINE v[0-9]+' "$1" 2>/dev/null | grep -oE '[0-9]+'; }

CURRENT="${BASELINE_VERSION:-$(stamp_of "$BASELINE")}"
if [ -z "$CURRENT" ]; then
  echo "cannot read the current baseline version from $BASELINE" >&2
  echo "(set BASELINE_VERSION=<n> to check against a known version instead)" >&2
  exit 1
fi

targets=("$@"); [ ${#targets[@]} -eq 0 ] && targets=(.)
bad=0; n=0
printf 'baseline v%s is current\n\n' "$CURRENT"

for repo in "${targets[@]}"; do
  [ -d "$repo" ] || continue
  # A directory with no steering file is not a repo we govern; only report ones
  # that look like a repo, or the sweep drowns in noise.
  if [ ! -e "$repo/CLAUDE.md" ]; then
    [ -d "$repo/.git" ] && { printf '   NO CLAUDE.md  %s\n' "$repo"; bad=$((bad+1)); n=$((n+1)); }
    continue
  fi
  n=$((n+1))
  v=$(stamp_of "$repo/CLAUDE.md")
  if   [ -z "$v" ];            then printf '   NO STAMP      %s  (add: BASELINE v%s)\n' "$repo" "$CURRENT"; bad=$((bad+1))
  elif [ "$v" -lt "$CURRENT" ]; then printf '   STALE v%-6s %s  (current v%s)\n' "$v" "$repo" "$CURRENT"; bad=$((bad+1))
  elif [ "$v" -gt "$CURRENT" ]; then printf '   AHEAD v%-6s %s  (kit says v%s; is the kit behind?)\n' "$v" "$repo" "$CURRENT"; bad=$((bad+1))
  else                              printf '   ok            %s\n' "$repo"
  fi
done

printf '\n%s checked, %s to pull forward\n' "$n" "$bad"
[ "$bad" -eq 0 ]
