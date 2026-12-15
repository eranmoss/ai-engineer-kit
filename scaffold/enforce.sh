#!/usr/bin/env bash
# Install the kit's guards on this machine: the enforcement appendix's Layer A, file-based.
#
# cookbook enforcement appendix (Layer A) · status: Adopting · purpose: Copies the guards to ~/.claude/hooks, wires them and the deny rules into the user settings, and writes the managed settings file when run with sudo
#   scaffold/enforce.sh            user level: ~/.claude/hooks + ~/.claude/settings.json (merged, nothing removed)
#   sudo scaffold/enforce.sh --managed   also /etc/claude-code/managed-settings.json, which no user or project setting can override
# Idempotent: run it again after a kit update. Prints what it changed.
set -euo pipefail
KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
USER_HOME=${SUDO_USER:+$(getent passwd "$SUDO_USER" | cut -d: -f6)}; USER_HOME=${USER_HOME:-$HOME}
HOOKS_DIR="$USER_HOME/.claude/hooks"
mkdir -p "$HOOKS_DIR"
for g in guard-confidential guard-destructive guard-push guard-secrets guard-self guard-shared-staging; do
  install -m 0755 "$KIT/hooks/$g.sh" "$HOOKS_DIR/$g.sh"
done
[ -f "$USER_HOME/.claude/confidential-paths" ] || cat > "$USER_HOME/.claude/confidential-paths" <<'P'
# One path fragment per line. Any tool call whose path or command contains it is refused.
# $HOME/confidential-store is always included.
fixtures/data_templates
partner-source-docs
P
echo "guards installed in $HOOKS_DIR; confidential paths in $USER_HOME/.claude/confidential-paths"
HOOKS_JSON=$(cat <<J
{
  "PreToolUse": [
    { "matcher": "Bash",                    "hooks": [ { "type": "command", "command": "$HOOKS_DIR/guard-confidential.sh", "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-destructive.sh",  "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-push.sh",         "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-self.sh",         "timeout": 10 } ] },
    { "matcher": "Read|Grep|Glob",          "hooks": [ { "type": "command", "command": "$HOOKS_DIR/guard-confidential.sh", "timeout": 10 } ] },
    { "matcher": "Write|Edit|MultiEdit|NotebookEdit", "hooks": [ { "type": "command", "command": "$HOOKS_DIR/guard-confidential.sh", "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-destructive.sh",  "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-secrets.sh",      "timeout": 10 },
                                                       { "type": "command", "command": "$HOOKS_DIR/guard-self.sh",         "timeout": 10 } ] }
  ]
}
J
)
DENY='["Bash(git push --force*)","Bash(git push -f*)","Bash(terraform destroy*)","Read(**/.env)","Read(**/.env.*)","Read(**/*.pem)","Read(**/*.key)","Write(**/.env)","Write(**/.env.*)"]'
# The sandbox: an OS-level read deny on the store for every shell command and its children,
# which closes the loophole a hook cannot (a script the session wrote reading the store).
# Written into the settings but OFF until bubblewrap and socat are installed and the network
# allowlist has been tested against the deploy scripts: --sandbox turns it on.
SANDBOX_ON=0; [ "${2:-}" = "--sandbox" ] || [ "${1:-}" = "--sandbox" ] && SANDBOX_ON=1
merge() {  # $1 = settings file
  python3 - "$1" "$HOOKS_JSON" "$DENY" <<'PY'
import json, sys, os
path, hooks, deny = sys.argv[1], json.loads(sys.argv[2]), json.loads(sys.argv[3])
s = json.load(open(path)) if os.path.exists(path) and os.path.getsize(path) else {}
changed = []
h = s.setdefault("hooks", {}); pre = h.setdefault("PreToolUse", [])
for entry in hooks["PreToolUse"]:
    have = next((e for e in pre if e.get("matcher") == entry["matcher"]), None)
    if have is None: pre.append(entry); changed.append("hooks " + entry["matcher"]); continue
    cmds = {x.get("command") for x in have.get("hooks", [])}
    for x in entry["hooks"]:
        if x["command"] not in cmds: have.setdefault("hooks", []).append(x); changed.append("hook " + os.path.basename(x["command"]))
p = s.setdefault("permissions", {}); d = p.setdefault("deny", [])
for r in deny:
    if r not in d: d.append(r); changed.append("deny " + r)
sb = s.setdefault("sandbox", {})
fs = sb.setdefault("filesystem", {})
store = os.path.expanduser("~/confidential-store")
for key, val in (("denyRead", [store]), ("denyWrite", [store])):
    cur = fs.setdefault(key, [])
    if store not in cur: cur.append(store); changed.append("sandbox " + key)
if os.environ.get("SANDBOX_ON") == "1" and not sb.get("enabled"): sb["enabled"] = True; changed.append("sandbox enabled")
if "excludedCommands" not in sb: sb["excludedCommands"] = ["*/scaffold/run-real-tests.sh *"]; changed.append("sandbox excludedCommands (the real-tests runner)")
os.makedirs(os.path.dirname(path), exist_ok=True)
json.dump(s, open(path, "w"), indent=2); open(path, "a").write("\n")
print(f"{path}: " + (", ".join(changed) if changed else "already current"))
PY
}
SANDBOX_ON=$SANDBOX_ON merge "$USER_HOME/.claude/settings.json"
if [ "${1:-}" = "--managed" ]; then
  [ "$(id -u)" = 0 ] || { echo "--managed needs sudo (writes /etc/claude-code/managed-settings.json)"; exit 1; }
  mkdir -p /etc/claude-code
  SANDBOX_ON=$SANDBOX_ON merge /etc/claude-code/managed-settings.json
  python3 - <<PY
import json
p = "/etc/claude-code/managed-settings.json"; s = json.load(open(p))
s["permissions"]["disableBypassPermissionsMode"] = "disable"
s["claudeMd"] = open("$KIT/baseline/managed-CLAUDE.md").read() if __import__("os").path.exists("$KIT/baseline/managed-CLAUDE.md") else s.get("claudeMd", "")
json.dump(s, open(p, "w"), indent=2); open(p, "a").write("\n"); print(p + ": bypass mode disabled, managed CLAUDE.md set")
PY
  chmod 0644 /etc/claude-code/managed-settings.json
fi
echo "done. Start a new session; /hooks lists the guards."
