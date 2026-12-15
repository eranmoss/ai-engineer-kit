#!/usr/bin/env bash
# Run a command that reads the confidential store, with its output kept OUT of the session.
#
# cookbook enforcement appendix ("Real data on a developer's machine") · status: Adopting · purpose: Runs store-backed tests or scripts; everything they print goes to a log in the store, and the session sees one summary line
#   scaffold/run-real-tests.sh <command...>
# The command runs with CONFIDENTIAL_STORE exported. stdout and stderr go to
# $CONFIDENTIAL_STORE/.runs/<timestamp>.log, which a person reads; the session gets the exit
# code, the line count, and the last line if it looks like a test summary (counts only).
set -uo pipefail
STORE="${CONFIDENTIAL_STORE:-$HOME/confidential-store}"
[ -d "$STORE" ] || { echo "no confidential store at $STORE"; exit 1; }
mkdir -p "$STORE/.runs"
LOG="$STORE/.runs/$(date -u +%Y%m%dT%H%M%SZ).log"
CONFIDENTIAL_STORE="$STORE" "$@" >"$LOG" 2>&1; rc=$?
lines=$(wc -l <"$LOG")
last=$(tail -n 1 "$LOG")
case "$last" in *passed*|*failed*|*tests*|*Tests:*|*ok*|*"not ok"*) summary="$last";; *) summary="(last line withheld: not a test summary)";; esac
echo "exit $rc · $lines lines · log: $LOG"
echo "summary: $summary"
exit $rc
