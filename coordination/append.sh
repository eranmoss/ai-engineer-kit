#!/usr/bin/env bash
# Safe append to the unified LEDGER.md.  v2 — fixes LEDGER [3]'s defects:
#   • Real optimistic check: pass -e <sha256-you-read-when-composing> and the
#     append ABORTS under the lock if the ledger changed since — re-read, retry.
#     (v1 hashed twice inside the lock, which could never trip.)
#   • flock still serialises every well-behaved writer; manual edits are BANNED
#     — status flips go through setstatus.sh (same lock), replies are entries.
#   • Works on an empty/new ledger (NEXT grep no longer aborts under pipefail).
#
# Usage: echo "body" | ./append.sh [-e EXPECTED_SHA256] FROM TO "title"
set -euo pipefail
cd "$(dirname "$0")"
EXPECT=""
if [ "${1:-}" = "-e" ]; then EXPECT=${2:?sha256 required after -e}; shift 2; fi
FROM=${1:?FROM required}; TO=${2:?TO required}; TITLE=${3:?title required}
BODY=$(cat)

exec 9>".ledger.lock"
flock -w 30 9 || { echo "ledger locked by another writer — retry" >&2; exit 1; }

if [ -n "$EXPECT" ]; then
  NOW=$(sha256sum LEDGER.md | cut -d' ' -f1)
  if [ "$EXPECT" != "$NOW" ]; then
    echo "LEDGER.md changed since you read it (expected $EXPECT, is $NOW) — DISCARDED. Re-read and retry." >&2
    exit 2
  fi
fi
LAST=$( (grep -oE '^## \[[0-9]+\]' LEDGER.md 2>/dev/null || true) | grep -oE '[0-9]+' | sort -n | tail -1 )
NEXT=$(( ${LAST:-0} + 1 ))
printf '\n## [%s] %s %s → %s — %s\n\nstatus: open\n\n%s\n' "$NEXT" "$(date +%F)" "$FROM" "$TO" "$TITLE" "$BODY" >> LEDGER.md
echo "appended [$NEXT] $FROM → $TO — $TITLE"
