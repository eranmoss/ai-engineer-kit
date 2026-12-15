#!/usr/bin/env bash
# Blocks bulk git staging in repos worked by more than one session.
#
# cookbook §7 (enforce layer) · §14 (agent coordination) · status: Adopting · purpose: Blocks bulk git staging in repos several sessions share
# Written fresh for v0 — not harvested. It exists because bulk staging swept one
# session's in-flight work into another session's commit three times in one week;
# once badly enough that edits had to be split back out and were left dangling.
#
# PreToolUse hook on Bash. Exit 2 = block, exit 0 = allow.
# Obsolete when: only one session ever works these repos, or the platform gains
# per-session working trees.
#
# Escape hatch: BULK_STAGE_OK=1 for a genuine bulk add (a first commit, a vendored
# import). Deliberately an env var and not a flag, so it is a decision, not a habit.

set -uo pipefail

emit_deny() {
  local reason="${1//\"/\\\"}"
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
  exit 2
}

# Fail OPEN on tooling gaps: a missing jq must not stop work. The cost of a missed
# block here is a recoverable git mistake, not a security breach — contrast the
# secret-protection hooks, which fail closed.
command -v jq >/dev/null 2>&1 || exit 0

INPUT=$(cat)
COMMAND=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null || true)
[ -z "$COMMAND" ] && exit 0
[ "${BULK_STAGE_OK:-0}" = "1" ] && exit 0

ADVICE="Stage by explicit path instead: git add path/one path/two. Other sessions work these repos at the same time and bulk staging commits their in-flight work as if it were yours. Set BULK_STAGE_OK=1 only for a deliberate bulk add."

# Two normalisations, because quoted text means different things to the two commands.
#
# CMD_PATHS — quotes stripped. For `git add`, a quoted argument IS a path, so
#   `git add "."` must still be seen as a bulk add.
# CMD_FLAGS — quoted segments REMOVED entirely. For `git commit`, a quoted argument
#   is usually a message, and a message may legitimately contain "-a"; scanning it
#   for flags blocks an innocent commit. (Caught by fixture 09 — the first version
#   of this hook stripped quotes globally and did exactly that.)
CMD_PATHS=$(printf '%s' "$COMMAND" | tr -d "'\"" | tr -s '[:space:]' ' ')
CMD_FLAGS=$(printf '%s' "$COMMAND" | sed 's/"[^"]*"//g; s/'"'"'[^'"'"']*'"'"'//g' | tr -s '[:space:]' ' ')

# ── git add -A / --all / . / :/  ────────────────────────────────────────────
# Matches at the start of a command or after a separator, so it still catches the
# second half of `cd foo && git add -A`.
if printf '%s' "$CMD_FLAGS" | grep -qE '(^| |[;&|]) *git +add +([^ ]+ +)*(-A|--all|-[a-zA-Z]*A[a-zA-Z]*)( |$)'; then
  emit_deny "Blocked: 'git add -A' stages every change in the repo, including other sessions'. $ADVICE"
fi
if printf '%s' "$CMD_PATHS" | grep -qE '(^| |[;&|]) *git +add +([^ ]+ +)*(\.|:/)( |$)'; then
  emit_deny "Blocked: 'git add .' stages everything under the current directory, including other sessions' work. $ADVICE"
fi

# ── git commit -a / -am  ────────────────────────────────────────────────────
# The same failure with no 'git add' in sight: -a stages every modified tracked
# file at commit time. Easy to miss when guarding only the staging command.
if printf '%s' "$CMD_FLAGS" | grep -qE '(^| |[;&|]) *git +commit +([^ ]+ +)*-[a-zA-Z]*a[a-zA-Z]*( |$)'; then
  emit_deny "Blocked: 'git commit -a' commits every modified tracked file, including other sessions'. Stage the paths you changed, then commit without -a. $ADVICE"
fi

exit 0
