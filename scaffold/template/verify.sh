#!/usr/bin/env bash
# One command, one verdict. Every layer this repo can check, one line each.
#
# cookbook §7 (from cookbook to enforced standard) · §9 (evals in CI) · status: Adopting · purpose: The make verify a scaffolded repo is born with: one line per layer, one verdict
#
# The point is not the layers, it is that there is ONE command. If checking takes
# more than one, it stops happening, and then the enforce layer is prose again.
#
# Add a layer by writing a function that returns 0 or 1 and adding it to LAYERS.
# Keep every layer under a few seconds; a verify nobody waits for is a verify
# nobody runs. Anything slower belongs in CI only, gated behind VERIFY_FULL=1.
#
# Obsolete when: the repo's own test runner covers all of this, in one command.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

if [ -t 1 ]; then G=$'\e[32m'; R=$'\e[31m'; D=$'\e[2m'; Z=$'\e[0m'; else G=; R=; D=; Z=; fi
note=""

# The steering file exists and says which baseline it was cut from. This does NOT
# check freshness: comparing against the current baseline needs the kit, which a
# CI runner does not have. The sweep that flags stale repos is
# ai-engineer-kit/checks/baseline-version.sh, run at the bi-weekly refresh.
layer_baseline() {
  [ -f CLAUDE.md ] || { note="no CLAUDE.md"; return 1; }
  grep -qE 'BASELINE v[0-9]+' CLAUDE.md || { note="CLAUDE.md carries no BASELINE stamp"; return 1; }
  note="$(grep -m1 -oE 'BASELINE v[0-9]+' CLAUDE.md)"
}

# Fails CLOSED by design: a committed secret is unbounded damage, and unlike the
# staging guard there is no recoverable-mistake argument for letting it through.
layer_secrets() {
  local hits
  hits=$(git ls-files -- '.env' '.env.*' '*.pem' '*.key' '*.p12' '*.pfx' 2>/dev/null | grep -v '\.example$' || true)
  [ -z "$hits" ] || { note="tracked: $(printf '%s' "$hits" | tr '\n' ' ')"; return 1; }
  note="no secret-shaped files tracked"
}

layer_hooks() {
  if [ ! -x .claude/hooks/tests/run-all.sh ]; then note="none installed"; return 0; fi
  local out; out=$(.claude/hooks/tests/run-all.sh 2>&1) || { note="$(printf '%s' "$out" | tail -1)"; return 1; }
  note="$(printf '%s' "$out" | tail -1)"
}

# Delegates. A scaffold cannot know your test command, and guessing wrong is worse
# than saying nothing: a green line for a suite that never ran is the exact lie
# this file exists to prevent.
layer_tests() {
  if   [ -f package.json ] && grep -q '"test"' package.json; then note="npm test"; npm test --silent >/dev/null 2>&1 || return 1
  elif [ -f pyproject.toml ] || [ -f pytest.ini ];            then note="pytest";   python3 -m pytest -q >/dev/null 2>&1 || return 1
  elif [ -f go.mod ];                                         then note="go test";  go test ./... >/dev/null 2>&1 || return 1
  else note="none detected; wire yours into layer_tests"; fi
}

LAYERS="baseline secrets hooks tests"
worst=0
for l in $LAYERS; do
  note=""
  if "layer_$l"; then printf '  %sok  %s %-9s %s%s%s\n' "$G" "$Z" "$l" "$D" "$note" "$Z"
  else                printf '  %sFAIL%s %-9s %s\n' "$R" "$Z" "$l" "$note"; worst=1
  fi
done

echo
if [ "$worst" = 0 ]; then printf '%sVERIFY OK%s\n' "$G" "$Z"; else printf '%sVERIFY FAILED%s\n' "$R" "$Z"; fi
exit "$worst"
