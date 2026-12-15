#!/usr/bin/env bash
# Refuses any session access to the confidential store: partner business data, personal
# data, raw supplier cases. Tests may read it (they are processes, not tool calls); the
# agent may not, so nothing from it ever enters a model's context.
#
# cookbook §9.9 · enforcement appendix ("What may reach a model") · status: Adopting · purpose: Refuses a session any read or write under the confidential paths
# PreToolUse on Read, Write, Edit, Grep, Glob, Bash. Exit 2 = deny.
# Fails CLOSED: a missing jq denies with a reason, because the cost of a miss is a
# partner's data in a model.
# Obsolete when: the confidential store is on a volume the session's identity cannot
# mount at all, which makes this a second lock, not the first.
#
# Paths: $HOME/confidential-store always; plus one path per line in
# $HOME/.claude/confidential-paths (relative fragments match anywhere).
set -uo pipefail
# FAIL CLOSED FOR REAL: Claude Code treats any exit other than 2 as a non-blocking error and
# runs the tool. So every internal failure (a crash, an unset variable, a bad regex) becomes
# a deny, and the fixture "a crash becomes a deny" proves it. Only a timeout escapes this,
# which is why the guard stays small and fast.
on_err() { printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"guard-confidential failed internally and fails closed: fix the guard before continuing"}}\n'; exit 2; }
trap on_err ERR
[ "${GUARD_SELFTEST_CRASH:-0}" = "1" ] && { false; }
deny() {
  local reason="${1//\"/\\\"}"
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
  exit 2
}
command -v jq >/dev/null 2>&1 || deny "guard-confidential: jq is missing; install it (this guard fails closed)"
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
HOME_DIR="${HOME:-/root}"
STORE="${CONFIDENTIAL_STORE:-$HOME_DIR/confidential-store}"
LIST="${CONFIDENTIAL_PATHS_FILE:-$HOME_DIR/.claude/confidential-paths}"
frags=("$STORE" "confidential-store" "fixtures/data_templates" "partner-source-docs")
if [ -f "$LIST" ]; then
  while IFS= read -r l; do [ -n "$l" ] && [ "${l#\#}" = "$l" ] && frags+=("$l"); done < "$LIST"
fi
hit() {  # $1 = text; prints the fragment that matched, if any
  local t="$1" f
  for f in "${frags[@]}"; do
    case "$t" in *"$f"*) printf '%s' "$f"; return 0;; esac
  done
  return 1
}
# the resolved path for the path-taking tools (symlinks into the store count)
paths=""
case "$TOOL" in
  Read|Write|Edit|MultiEdit|NotebookEdit) paths=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty');;
  Grep|Glob) paths=$(printf '%s' "$INPUT" | jq -r '.tool_input.path // empty');;
  Bash) paths=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty');;
  *) exit 0;;
esac
[ -z "$paths" ] && exit 0
# A session writing a script that reads the store is the loophole: it runs it a minute later
# and the output lands in its context. Such a write asks a person, who checks that the script
# prints counts and field names, never values. The anonymiser is exactly this kind of script.
case "$TOOL" in Write|Edit|MultiEdit)
  BODY=$(printf '%s' "$INPUT" | jq -r '.tool_input.content // .tool_input.new_string // empty')
  if [ -n "$BODY" ]; then
    for f in "${frags[@]}" CONFIDENTIAL_STORE; do
      case "$BODY" in *"$f"*)
        printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"guard-confidential: this file references the confidential store (%s). A person confirms it prints counts and field names, never values, and that its output goes to a file a person reads."}}\n' "$f"
        exit 0;;
      esac
    done
  fi;;
esac
if [ "$TOOL" != "Bash" ] && [ -e "$paths" ]; then
  real=$(readlink -f -- "$paths" 2>/dev/null || printf '%s' "$paths")
  m=$(hit "$real") && deny "guard-confidential: '$paths' resolves into the confidential store ($m). A session never reads or writes partner or personal data; tests read it through CONFIDENTIAL_STORE, and you work on the anonymised copies."
fi
if [ "$TOOL" = "Bash" ]; then
  # Judge the command's PATH-LIKE tokens, not its prose: a heredoc or a commit message
  # that names the store is not a read of it. Heredoc bodies are dropped first.
  stripped=$(printf '%s\n' "$paths" | awk '
    inhd { if ($0 == term) { inhd = 0 }; next }
    { line = $0
      if (match(line, /<<-?[ \t]*["'"'"']?[A-Za-z_][A-Za-z0-9_]*["'"'"']?/)) {
        term = substr(line, RSTART, RLENGTH); sub(/^<<-?[ \t]*/, "", term); gsub(/["'"'"']/, "", term); inhd = 1 }
      print line }')
  prev=""
  for tok in $stripped; do
    tok="${tok#\"}"; tok="${tok%\"}"; tok="${tok#\'}"; tok="${tok%\'}"
    case "$tok" in
      */*|~*|.*|"$STORE"*) m=$(hit "$tok") && deny "guard-confidential: '$tok' is in the confidential store ($m). A session never reads, lists or writes partner or personal data; tests read it through CONFIDENTIAL_STORE, and you work on the anonymised copies.";;
      *) # a bare name is a path only when a file-reading program precedes it; in prose it is a word
         case "$prev" in
           ls|cat|less|more|head|tail|cp|mv|rsync|tar|zip|unzip|open|xdg-open|file|wc|strings|python|python3|node|grep|rg|find|du|tree|-r|-R|-rn|-rl)
             for f in "${frags[@]}"; do [ "$tok" = "$f" ] && deny "guard-confidential: '$tok' is the confidential store ($f). A session never reads, lists or writes partner or personal data; tests read it through CONFIDENTIAL_STORE."; done;;
         esac;;
    esac
    prev="$tok"
  done
  exit 0
fi
m=$(hit "$paths") && deny "guard-confidential: this touches the confidential store ($m). A session never reads, lists or writes partner or personal data; tests read it through CONFIDENTIAL_STORE, and you work on the anonymised copies."
exit 0
