#!/usr/bin/env bash
# The guard cannot be editable by what it guards (hooks/README.md).
#
# cookbook §7 (enforce layer) · status: Adopting · purpose: An edit to a hook, a settings file that wires hooks, or the managed settings asks a human
# PreToolUse on Write, Edit, Bash. JSON "ask". Fails OPEN on a missing jq.
set -uo pipefail
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
T=""
case "$TOOL" in
  Write|Edit|MultiEdit) T=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // empty');;
  Bash) T=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty');;
  *) exit 0;;
esac
case "$T" in
  *"/.claude/hooks/"*|*"/hooks/guard-"*|*"/.claude/settings.json"*|*"/.claude/settings.local.json"*|*"/etc/claude-code/"*|*"managed-settings"*|*"/.claude/confidential-paths"*)
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"guard-self: this changes a guard or the settings that wire it. A guarantee the subject can edit is not one; a human confirms."}}\n';;
esac
exit 0
