#!/usr/bin/env bash
# Fixture runner for the hooks. cookbook §9 (the deterministic rung of the eval
# pyramid) · status: Adopting
#
#   ./hooks/tests/run-all.sh [hook-name]
#
# A fixture is one JSON file under fixtures/<hook-name>/:
#   {
#     "name": "human-readable case",
#     "stdin": { ... the tool payload the hook will receive ... },
#     "env":   { "VAR": "value" },              optional
#     "expect_exit": 0,                          0 = allow, 2 = block
#     "expect_stdout_contains":     ["..."],     optional
#     "expect_stdout_not_contains": ["..."]      optional
#   }
#
# Coverage rule for a new hook — all three, or the guard is theatre:
#   (a) at least one case it must allow,
#   (b) at least one case it must block,
#   (c) every adversarial shape its own matching could get wrong: quoted forms,
#       combined flags, commands after a separator, near-misses that must NOT fire.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOOKS="$(dirname "$HERE")"
ONLY="${1:-}"
pass=0; fail=0

command -v jq >/dev/null 2>&1 || { echo "jq is required to run the fixtures"; exit 1; }

for dir in "$HERE"/fixtures/*/; do
  hook_name="$(basename "$dir")"
  [ -n "$ONLY" ] && [ "$ONLY" != "$hook_name" ] && continue
  script="$HOOKS/$hook_name.sh"
  if [ ! -x "$script" ]; then
    echo "MISSING  $hook_name.sh (fixtures exist but the hook does not)"; fail=$((fail+1)); continue
  fi
  echo "── $hook_name"
  for fx in "$dir"*.json; do
    [ -e "$fx" ] || continue
    name=$(jq -r '.name // "unnamed"' "$fx")
    want=$(jq -r '.expect_exit // 0' "$fx")
    payload=$(jq -c '.stdin // {}' "$fx")

    # env{} from the fixture, applied to this invocation only
    envs=()
    while IFS= read -r kv; do [ -n "$kv" ] && envs+=("$kv"); done < <(jq -r '(.env // {}) | to_entries[] | "\(.key)=\(.value)"' "$fx")

    got_out=$(printf '%s' "$payload" | env "${envs[@]}" "$script" 2>/dev/null)
    got=$?

    ok=1; why=""
    [ "$got" != "$want" ] && { ok=0; why="exit $got, wanted $want"; }
    while IFS= read -r needle; do
      [ -z "$needle" ] && continue
      printf '%s' "$got_out" | grep -qF -- "$needle" || { ok=0; why="$why; missing '$needle'"; }
    done < <(jq -r '(.expect_stdout_contains // [])[]' "$fx")
    while IFS= read -r needle; do
      [ -z "$needle" ] && continue
      printf '%s' "$got_out" | grep -qF -- "$needle" && { ok=0; why="$why; unexpected '$needle'"; }
    done < <(jq -r '(.expect_stdout_not_contains // [])[]' "$fx")

    if [ "$ok" = 1 ]; then
      pass=$((pass+1)); printf '   ok   %s\n' "$name"
    else
      fail=$((fail+1)); printf '   FAIL %s — %s\n' "$name" "${why#; }"
    fi
  done
done

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
