#!/usr/bin/env bash
# No secret value in a tracked file, ever (workspace rule; cookbook §9.5, §9.9 copy rule).
#
# cookbook §9.5 · status: Adopting · purpose: Refuses a write that puts a key-shaped string into a file; asks on the medium-confidence shapes
# PreToolUse on Write, Edit. deny for the shapes that are only ever secrets (PEM blocks,
# vendor key prefixes, cloud connection strings with keys); ask for generic password=
# assignments with a long value (fixtures and docs trip this; a human decides).
# Fails CLOSED on a missing jq. Obsolete when: a pre-commit secret scanner and a CI scan
# both exist and are required; even then this is the one that stops the write.
set -uo pipefail
# FAIL CLOSED FOR REAL: Claude Code treats any exit other than 2 as a non-blocking error and
# runs the tool. So every internal failure (a crash, an unset variable, a bad regex) becomes
# a deny, and the fixture "a crash becomes a deny" proves it. Only a timeout escapes this,
# which is why the guard stays small and fast.
on_err() { printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"guard-secrets failed internally and fails closed: fix the guard before continuing"}}\n'; exit 2; }
trap on_err ERR
[ "${GUARD_SELFTEST_CRASH:-0}" = "1" ] && { false; }
out() { local r="${2//\"/\\\"}"; printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"%s","permissionDecisionReason":"%s"}}\n' "$1" "$r"; [ "$1" = deny ] && exit 2; exit 0; }
command -v jq >/dev/null 2>&1 || out deny "guard-secrets: jq is missing; install it (this guard fails closed)"
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
if [ "$TOOL" = "Bash" ]; then
  CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty')
  # dumping the environment prints every secret the shell loaded: refused; reading one named
  # variable is allowed, because that is how a script is told where things are
  if printf '%s' "$CMD" | grep -Eq '(^|[;&|[:space:]])(printenv|env|export -p|declare -x|set)[[:space:]]*($|[;&|])|process\.env\)|os\.environ\)|os\.environ\.items|dict\(os\.environ|cat +/proc/[0-9a-z]+/environ|printenv +[A-Z_]*(KEY|SECRET|TOKEN|PASSWORD|PASS|URL)'; then
    out deny "guard-secrets: this prints the shell's environment, which holds every secret the session loaded. Read one named variable if a script needs it; never dump them all."
  fi
  exit 0
fi
case "$TOOL" in Write|Edit|MultiEdit) ;; *) exit 0;; esac
FILE=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // empty')
BODY=$(printf '%s' "$INPUT" | jq -r '.tool_input.content // .tool_input.new_string // empty')
[ -z "$BODY" ] && exit 0
case "$FILE" in *.env|*.env.*|*.example|*hooks/guard-secrets.sh|*fixtures/guard-secrets/*) exit 0;; esac
if printf '%s' "$BODY" | grep -Eq -- '-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AccountKey=[A-Za-z0-9+/=]{40,}|SharedAccessSignature=|sig=[A-Za-z0-9%+/=]{30,}'; then
  out deny "guard-secrets: this writes a secret value (a private key, a vendor API key or a cloud connection string) into $FILE. Secrets live in Key Vault and are referenced by name; a committed secret is compromised the moment it is pushed."
fi
if printf '%s' "$BODY" | grep -Eiq '(password|passwd|secret|token|api[_-]?key)[[:space:]]*[=:][[:space:]]*["'"'"']?[A-Za-z0-9+/_.-]{16,}'; then
  out ask "guard-secrets: $FILE gets a password/secret/token assignment with a long value. If it is a real value, stop: it belongs in Key Vault. If it is a placeholder or a test fixture, confirm."
fi
exit 0
