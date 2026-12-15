#!/usr/bin/env bash
# Scaffolds a repo that is compliant from its first commit.
#
# cookbook §7 (new repo, ~30 seconds) · status: Adopting · purpose: Creates a repo born with the baseline steering file, make verify, CI and the deny-list already wired
#
#   ./scaffold/new-repo.sh <path> [--shared] [--force]
#
#     --shared   also wire the bulk-staging guard: for repos where more than one
#                session or person commits at the same time. Off by default,
#                because a guard you do not need only costs trust when it fires.
#     --force    write into a directory that already has files.
#
# The steering file, the settings and the hooks are COPIED FROM THE KIT at scaffold
# time, never restated here. This script owns the layout; it owns none of the content.
# That is the §7 rule applied to the scaffold itself: one source of truth per rule.
#
# The copies then drift, which is what the version stamp is for:
# checks/baseline-version.sh flags every repo pinned to an older baseline.
#
# Obsolete when: a real template repo exists on the remote and `gh repo create
# --template` does this in one call.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TPL="$KIT/scaffold/template"
DEST=""; SHARED=0; FORCE=0

for a in "$@"; do
  case "$a" in
    --shared) SHARED=1 ;;
    --force)  FORCE=1 ;;
    -*)       echo "unknown flag: $a" >&2; exit 2 ;;
    *)        DEST="$a" ;;
  esac
done
[ -n "$DEST" ] || { sed -n '4,9p' "$0" | sed 's/^# \?//'; exit 2; }

mkdir -p "$DEST"
DEST="$(cd "$DEST" && pwd)"
if [ "$FORCE" = 0 ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  echo "$DEST is not empty. Re-run with --force if you meant to write into it." >&2
  exit 1
fi

NAME="$(basename "$DEST")"
mkdir -p "$DEST/.claude"

# 1. the steering file: the baseline verbatim, stamp and all, plus the repo's name
#    on the repo-specific half so the first thing you see is what you owe.
cp "$KIT/baseline/CLAUDE.md" "$DEST/CLAUDE.md"
printf '\n# %s\n\n**Commands.** _the exact build, test and lint invocations. Highest-value section; fill it first._\n\n**Map.** _where things live, enough to prevent a structural mistake._\n\n**Conventions that differ from the language default.** _only these. The counterintuitive rule is the valuable one._\n\n**Do not touch.** _generated files, another team'"'"'s code, sensitive areas._\n' "$NAME" >> "$DEST/CLAUDE.md"

# 2. the template layer
cp "$TPL/Makefile" "$TPL/verify.sh" "$DEST/"
cp "$TPL/gitignore"   "$DEST/.gitignore"
cp "$TPL/env.example" "$DEST/.env.example"
mkdir -p "$DEST/.github/workflows"
cp "$TPL/.github/workflows/verify.yml" "$DEST/.github/workflows/verify.yml"
chmod +x "$DEST/verify.sh"

# 3. settings: the deny-list always, the hook wiring only when asked for
python3 - "$KIT/settings.example.json" "$DEST/.claude/settings.json" "$SHARED" <<'PY'
import json, sys
src, dst, shared = sys.argv[1], sys.argv[2], sys.argv[3] == '1'
s = json.load(open(src))
s['_comment'] = 'Scaffolded from ai-engineer-kit/settings.example.json. cookbook §7.'
if not shared:
    s.pop('hooks', None)
json.dump(s, open(dst, 'w'), indent=2)
open(dst, 'a').write('\n')
PY

# 4. the guard and its fixtures, only for repos that share a working tree
if [ "$SHARED" = 1 ]; then
  mkdir -p "$DEST/.claude/hooks/tests/fixtures/guard-shared-staging"
  cp "$KIT/hooks/guard-shared-staging.sh" "$DEST/.claude/hooks/"
  cp "$KIT/hooks/tests/run-all.sh"        "$DEST/.claude/hooks/tests/"
  cp "$KIT/hooks/tests/fixtures/guard-shared-staging/"*.json \
     "$DEST/.claude/hooks/tests/fixtures/guard-shared-staging/"
  chmod +x "$DEST/.claude/hooks/guard-shared-staging.sh" "$DEST/.claude/hooks/tests/run-all.sh"
fi

[ -d "$DEST/.git" ] || git -C "$DEST" init -q

echo "scaffolded $DEST"
echo
# A repo "born compliant" that fails its own verification is a lie at birth. The
# || true that used to sit here let the scaffold print success over a red verify —
# found by external review, contradicting this kit's own no-silenced-failures rule.
( cd "$DEST" && ./verify.sh ) || { echo; echo "SCAFFOLD FAILED: the new repo does not pass its own verify. Fix before using it."; exit 1; }
cat <<EOF

next, in this order:
  1. fill the repo-specific half of $DEST/CLAUDE.md. It is the only part nobody can
     scaffold for you, and it is the part that pays.
  2. make verify, until it is green.
  3. commit. Then make verify a required status check, or step 3 of §7 has not happened.
EOF
