#!/usr/bin/env bash
# The disposability proof as a hook (cookbook §9.9, rules 1 and 2), bought on 2026-08-20.
#
# cookbook §9.9 · status: Adopting · purpose: A recursive delete outside the temp directory asks; a silenced destructive call is refused; a script that writes such a call is refused
# PreToolUse on Bash, Write, Edit. Exit 2 = deny; JSON "ask" = a human confirms.
#   deny: a destructive call silenced with 2>/dev/null, || true, -f on a path outside temp
#         with no way to report, ignore_errors=True on rmtree, onerror swallowing;
#         git push --force, git reset --hard, git clean -f, terraform destroy, az * delete
#         when silenced.
#   ask:  rm -r / rm -rf / rmtree / git clean / git reset --hard / terraform destroy /
#         az ... delete whose target is not under /tmp, $TMPDIR or a *scratch* path.
#   allow: targets under the temp directory; everything that is not destructive.
# Fails OPEN on a missing jq (a blocked engineer is worse than a recoverable git mistake;
# the confidential and secrets guards are the ones that fail closed).
# Obsolete when: never; this is the rule the workspace lost a day to.
set -uo pipefail
out() {  # $1 decision $2 reason
  local reason="${2//\"/\\\"}"
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"%s","permissionDecisionReason":"%s"}}\n' "$1" "$reason"
  [ "$1" = "deny" ] && exit 2; exit 0
}
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
TMPD="${TMPDIR:-/tmp}"
# paths a repository or a person has declared disposable, one per line:
#   $CLAUDE_PROJECT_DIR/.claude/disposable-paths   (committed with the repository)
#   ~/.claude/disposable-paths                      (this machine)
declared=()
for f in "${CLAUDE_PROJECT_DIR:-.}/.claude/disposable-paths" "${HOME:-/root}/.claude/disposable-paths"; do
  [ -f "$f" ] && while IFS= read -r l; do [ -n "$l" ] && [ "${l#\#}" = "$l" ] && declared+=("$l"); done < "$f"
done
is_declared() { local d; for d in "${declared[@]+"${declared[@]}"}"; do case "${1#./}" in "$d"|"$d"/*|*/"$d"|*/"$d"/*) return 0;; esac; done; return 1; }
is_temp() { local t="${1#./}"; is_declared "$t" && return 0; case "$t" in /tmp/*|/tmp|"$TMPD"/*|*/scratchpad/*|*/scratchpad|*/.cache/*|node_modules|node_modules/*|*/node_modules|*/node_modules/*|.next|.next/*|*/.next|*/.next/*|dist|dist/*|*/dist|*/dist/*|build|build/*|*/build|*/build/*|.terraform|*/.terraform) return 0;; esac; return 1; }
case "$TOOL" in
  Bash)
    CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty'); [ -z "$CMD" ] && exit 0
    FLAG=""; ASK_WHAT=""
    # judge each part between separators on its own: a part is destructive only when it
    # STARTS with the destructive program, so `grep "rm -rf" docs/` is not one
    while IFS= read -r part; do
      p=$(printf '%s' "$part" | sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//; s/^sudo[[:space:]]+//'); [ -z "$p" ] && continue
      case "$p" in
        rm\ *-*[rR]*|git\ clean\ *|git\ reset\ --hard*|terraform\ destroy*|az\ *\ delete*|python*rmtree*|*shutil.rmtree*) ;;
        *) continue;;
      esac
      FLAG=1
      case "$p" in *"2>/dev/null"*|*"|| true"*|*"ignore_errors=True"*) FLAG=DENY;; esac
      tgt=""
      for a in $p; do case "$a" in -*|rm|git|clean|reset|terraform|destroy|az|delete|python|python3) ;; *) tgt="$a";; esac; done
      case "$p" in
        rm\ *) if [ -n "$tgt" ] && ! is_temp "$tgt"; then [ "$FLAG" = DENY ] || FLAG=ASK; ASK_WHAT="$p"; fi;;
        *) [ "$FLAG" = DENY ] || FLAG=ASK; ASK_WHAT="$p";;
      esac
      [ "$FLAG" = DENY ] && break
    done < <(printf '%s\n' "$CMD" | sed -E 's/[[:space:]]*(&&|\|\||;|\|&|\|)[[:space:]]*/\n/g')
    # a redirect or || true after a separator still silences the destructive part
    if [ -n "$FLAG" ]; then case "$CMD" in *"2>/dev/null"*|*"|| true"*|*"ignore_errors=True"*) FLAG=DENY;; esac; fi
    case "$CMD" in *"git push"*"--force"*|*"git push -f"*|*"git push"*"-f "*) [ "$FLAG" = DENY ] || { FLAG=ASK; ASK_WHAT="git push --force"; };; esac
    case "$FLAG" in
      DENY) out deny "guard-destructive: a destructive call that cannot report what it deleted (2>/dev/null, || true, ignore_errors) is a deletion nobody authorised (cookbook §9.9 rule 2). Remove the silencing and let it fail loudly.";;
      ASK)  out ask "guard-destructive: this deletes, resets or destroys something outside the temp directory. Confirm the target is disposable (§9.9 rule 1): $(printf '%s' "$ASK_WHAT" | cut -c1-120)";;
    esac
    exit 0;;
  Write|Edit|MultiEdit)
    BODY=$(printf '%s' "$INPUT" | jq -r '.tool_input.content // .tool_input.new_string // empty')
    [ -z "$BODY" ] && exit 0
    case "$BODY" in
      *"rmtree("*"ignore_errors=True"*|*"rm -rf"*"2>/dev/null"*|*"rm -rf"*"|| true"*|*"onerror=lambda"*)
        out deny "guard-destructive: this file writes a destructive call that silences its own errors (§9.9 rule 2). A delete must report what it deleted; write it so it fails loudly, and assert the target is disposable before deleting (rule 1).";;
      *"shutil.rmtree(os.path.dirname("*|*"rm -rf \"\$(dirname"*|*"rm -rf \$(dirname"*)
        out deny "guard-destructive: dirname() of anything is never a deletion target (§9.9 rule 1). This is the exact shape that deleted the workspace on 2026-08-20.";;
    esac
    exit 0;;
esac
exit 0
