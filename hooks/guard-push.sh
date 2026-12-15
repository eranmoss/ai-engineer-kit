#!/usr/bin/env bash
# A push leaves the machine; it happens on instruction, never as a side effect.
#
# cookbook enforcement appendix (Layer A) · workspace rule "push only on explicit instruction" · status: Adopting · purpose: Every git push asks, unless the user released it for this session
# PreToolUse on Bash. JSON "ask" makes the user confirm even in auto mode; PUSH_OK=1 in
# the environment (the user's deliberate choice for a session) allows it.
# Fails OPEN on a missing jq. Obsolete when: never.
set -uo pipefail
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat)
CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty'); [ -z "$CMD" ] && exit 0
[ "${PUSH_OK:-0}" = "1" ] && exit 0
# git push in any spelling: git push, git -C dir push, git -c x=y push, after a separator
if printf '%s' "$CMD" | grep -Eq '(^|[;&|[:space:]])git([[:space:]]+-[A-Za-z]([[:space:]]+[^[:space:]]+)?)*[[:space:]]+push([[:space:]]|$)'; then
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"guard-push: a push leaves the machine and publishes the commit. Confirm you asked for it; set PUSH_OK=1 for a session where pushing is the job."}}\n'
  exit 0
fi
exit 0
