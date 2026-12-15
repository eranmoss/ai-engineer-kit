#!/usr/bin/env bash
# Fixtures for the checks. A check that has never been run against the input it is
# supposed to flag is theatre, same rule as the hooks.
#
# Cases are built in a temp tree rather than committed, because the input here is a
# directory shape, not a payload.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="$HERE/../baseline-version.sh"
pass=0; fail=0

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mk() { mkdir -p "$T/$1"; [ -n "${2:-}" ] && printf '%s\n' "$2" > "$T/$1/CLAUDE.md"; mkdir -p "$T/$1/.git"; }

mk current   '<!-- BASELINE v3 · steering -->'
mk stale     '<!-- BASELINE v1 · steering -->'
mk ahead     '<!-- BASELINE v9 · steering -->'
mk unstamped '# Working agreements'
mk norepo    ''                                   # a repo with no CLAUDE.md at all
mk wrapped   '<!--
BASELINE v3 · the stamp is not on the first line -->'
mkdir -p "$T/notarepo"                            # no .git, no CLAUDE.md: must be silent

t() { # t <name> <want-exit> <want-substring> <args...>
  local name=$1 want=$2 needle=$3; shift 3
  local out; out=$(BASELINE_VERSION=3 "$CHECK" "$@" 2>&1); local got=$?
  if [ "$got" = "$want" ] && printf '%s' "$out" | grep -qF -- "$needle"; then
    pass=$((pass+1)); printf '   ok   %s\n' "$name"
  else
    fail=$((fail+1)); printf '   FAIL %s (exit %s, wanted %s)\n%s\n' "$name" "$got" "$want" "$out"
  fi
}
tnot() { # tnot <name> <unwanted-substring> <args...>
  local name=$1 needle=$2; shift 2
  local out; out=$(BASELINE_VERSION=3 "$CHECK" "$@" 2>&1)
  if printf '%s' "$out" | grep -qF -- "$needle"; then
    fail=$((fail+1)); printf '   FAIL %s (unexpected %s)\n%s\n' "$name" "$needle" "$out"
  else
    pass=$((pass+1)); printf '   ok   %s\n' "$name"
  fi
}

echo "── baseline-version"
t "current repo passes"          0 "ok " "$T/current"
t "stale repo is flagged"        1 "STALE v1"       "$T/stale"
t "ahead of the kit is flagged"  1 "AHEAD v9"       "$T/ahead"
t "unstamped repo is flagged"    1 "NO STAMP"       "$T/unstamped"
t "repo with no CLAUDE.md"       1 "NO CLAUDE.md"   "$T/norepo"
t "stamp below line 1 is found"  0 "ok "            "$T/wrapped"
t "one bad in a sweep fails all" 1 "STALE v1"       "$T/current" "$T/stale"
tnot "a non-repo dir is silent"    "notarepo"       "$T/notarepo"
tnot "a missing path is silent"    "nosuchdir"      "$T/nosuchdir"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]

# ── settings-audit ─────────────────────────────────────────────────────────────
SAUDIT="$HERE/../settings-audit.sh"
echo
echo "── settings-audit"
T2=$(mktemp -d); trap 'rm -rf "$T" "$T2"' EXIT
mkset() { mkdir -p "$T2/$1/.claude"; printf '%s\n' "$2" > "$T2/$1/.claude/settings.json"; }

mkset clean   '{"permissions":{"allow":["Bash(git status:*)","Bash(terraform plan:*)","Bash(az containerapp show:*)"],"deny":["Read(**/.env)"]}}'
mkset pushy   '{"permissions":{"allow":["Bash(git push:*)"]}}'
mkset secrets '{"permissions":{"allow":["Bash(az keyvault secret set:*)"]}}'
mkset dbwide  '{"permissions":{"allow":["Bash(psql:*)","Bash(pg_dump:*)"]}}'
mkset broken  '{"permissions":{"allow":['
mkset nofile  '{}'; rm "$T2/nofile/.claude/settings.json"

t2() { local name=$1 want=$2; shift 2
  "$SAUDIT" "$@" >/dev/null 2>&1; local got=$?
  if [ "$got" = "$want" ]; then pass=$((pass+1)); printf '   ok   %s\n' "$name"
  else fail=$((fail+1)); printf '   FAIL %s — exit %s, wanted %s\n' "$name" "$got" "$want"; fi
}
t2 "read-only allows pass"            0 "$T2/clean"
t2 "git push allow is flagged"        1 "$T2/pushy"
t2 "secret-set allow is flagged"      1 "$T2/secrets"
t2 "wide psql allow is flagged"       1 "$T2/dbwide"
t2 "unparseable settings is flagged"  1 "$T2/broken"
t2 "no settings file passes"          0 "$T2/nofile"
t2 "one bad repo fails a sweep"       1 "$T2/clean" "$T2/pushy"
# the near-misses, one per family: the read-only form must never trip its parent
mkset nearmiss '{"permissions":{"allow":["Bash(terraform plan:*)","Bash(az containerapp logs:*)","Bash(git push --dry-run:*)"]}}'
t2 "read-only forms are never flagged" 0 "$T2/nearmiss"
mkset applytoo '{"permissions":{"allow":["Bash(terraform plan:*)","Bash(terraform apply:*)"]}}'
t2 "plan does not shield apply"        1 "$T2/applytoo"
