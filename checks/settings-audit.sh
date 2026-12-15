#!/usr/bin/env bash
# Flags Claude Code settings that pre-approve irreversible or outward operations.
#
# cookbook §9.9 (destructive operations) · §7 (an instruction file nudges; only a check guarantees) · status: Adopting · purpose: Flags settings allow-lists that pre-approve push, deploy, secret writes or shared-database access
#
#   ./checks/settings-audit.sh              the repo you are standing in
#   ./checks/settings-audit.sh ~/work/* sweep every repo under a root
#
# Exists because an agent proposed exactly this (2026-08-21): a standing allow for
# git push, terraform, az keyvault secret set, ./deploy.sh and psql — the precise
# operations the workspace requires a human for, each time, and several of which
# reach SHARED infrastructure (the vault, the Postgres serving four databases).
# The friction of the prompt is the control; an allow-list is its silent removal.
#
# Checks committed settings (.claude/settings.json); settings.local.json is personal
# and gitignored, so it is reported when present but cannot be enforced from here.
#
# Obsolete when: the platform gains org-managed permission policy that overrides
# repo-level allows.
set -uo pipefail

# One pattern per line: an allow matching any of these is a finding. The match is on
# the allow ENTRY, so "Bash(git push:*)" and "Bash(git push origin main)" both hit.
DANGEROUS='git push
terraform
az keyvault secret set
az keyvault secret delete
az acr build
az containerapp update
az containerapp delete
az containerapp create
deploy.sh
psql
pg_dump
pg_restore
az postgres
rm -rf
az redis'

# Read-only forms that must NOT trip their parent pattern. Checked first, because a
# guard that flags `terraform plan` is a guard that gets disabled, and then the
# `terraform apply` allow sails through with it (the hooks doctrine's cry-wolf rule).
SAFE='terraform plan
terraform show
terraform output
terraform validate
az containerapp show
az containerapp logs
az containerapp list
az postgres flexible-server list
az postgres flexible-server show
git push --dry-run'

targets=("$@"); [ ${#targets[@]} -eq 0 ] && targets=(.)
bad=0; checked=0

for repo in "${targets[@]}"; do
  [ -d "$repo" ] || continue
  for f in "$repo/.claude/settings.json" "$repo/.claude/settings.local.json"; do
    [ -f "$f" ] || continue
    checked=$((checked+1))
    local_note=""
    [[ "$f" == *settings.local.json ]] && local_note=" (personal, not committed — flag it to its owner)"
    hits=$(python3 - "$f" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception as e:
    print(f"UNPARSEABLE {e}")
    raise SystemExit
for a in (d.get('permissions') or {}).get('allow') or []:
    print(a)
PY
)
    while IFS= read -r allow; do
      [ -z "$allow" ] && continue
      if [ "${allow#UNPARSEABLE}" != "$allow" ]; then
        printf '   PROBLEM  %s: %s\n' "$f" "$allow"; bad=$((bad+1)); continue
      fi
      safe=0
      while IFS= read -r pat; do
        [ -z "$pat" ] && continue
        case "$allow" in *"$pat"*) safe=1; break ;; esac
      done <<< "$SAFE"
      [ "$safe" = 1 ] && continue
      while IFS= read -r pat; do
        [ -z "$pat" ] && continue
        case "$allow" in *"$pat"*)
          printf '   DANGEROUS ALLOW  %s: %s%s\n' "$f" "$allow" "$local_note"
          bad=$((bad+1)); break ;;
        esac
      done <<< "$DANGEROUS"
    done <<< "$hits"
  done
done

echo
echo "$checked settings file(s) checked, $bad dangerous allow(s)"
if [ "$bad" -gt 0 ]; then
  echo "The prompt is the control: pushes, deploys, secret writes and shared-DB access"
  echo "need a human per action (workspace rules; cookbook §9.9). Allow the read-only"
  echo "halves instead: terraform plan, az containerapp show/logs, git status."
fi
[ "$bad" -eq 0 ]
