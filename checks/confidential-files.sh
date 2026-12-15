#!/usr/bin/env bash
# Sweep: a tracked file under a confidential-looking name in any repository fails.
# cookbook enforcement appendix ("What may reach a model") · status: Adopting · purpose: Finds partner contracts, rate sheets, signed agreements and raw cases committed to a repository
#   checks/confidential-files.sh [workspace-root]
set -uo pipefail
ROOT=${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}
PAT='(agreement|rate[ _-]?sheet|contract|raw[ _-]?case|supplier[ _-]?case|partner-source-docs|data_templates|\.pem$|\.key$|id_rsa)'
bad=0
for r in "$ROOT"/*/; do
  [ -d "$r/.git" ] || continue
  hits=$(git -C "$r" ls-files | grep -Ei "$PAT" | grep -Ev 'fixtures/demo-|test|spec|\.(md|ts|js|mjs|py|json|sql|png|svg)$' || true)
  if [ -n "$hits" ]; then
    echo "!! $(basename "$r"): confidential-looking tracked files:"; printf '%s\n' "$hits" | sed 's/^/     /'; bad=1
  fi
done
[ "$bad" = 0 ] && echo "no confidential-looking tracked files" || exit 1
