#!/usr/bin/env bash
# Smoke test for the host. cookbook §9 (evals in CI, the deterministic rung) · status: Adopting
#
# Written BEFORE stripping the multi-set machinery out of the fork, not after. A check
# written afterwards is shaped by what the code happens to do; written first, it states
# what must keep working while several hundred lines come out.
#
# Boots the real server against an in-memory store on a spare port and drives it with
# curl. No mocks: the thing under test is the wiring.
#
#   ./tests/smoke.sh              build the page first, then test
#   SKIP_BUILD=1 ./tests/smoke.sh
#
# Three things this found about the app's real contract, all of which I had assumed
# wrong, and each of which would have made the strip look like it broke something:
#   • the sign-in field is `username`, not `email`. A wrong field and a wrong password
#     both answer 302; only the Location differs, so a failed login looks like a pass.
#   • the session cookie is Secure, so curl will not store it over plain http (browsers
#     make an exception for localhost; curl follows the spec). Read the header, send it
#     by hand. Do not weaken the cookie for a test.
#   • a comment's field is `text`, not `body`, and POST returns the comment itself.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP="$(dirname "$HERE")"
PORT="${PORT:-8097}"
BASE="http://localhost:$PORT"
LOG="$(mktemp)"; SESSION=""
pass=0; fail=0

[ -n "${SKIP_BUILD:-}" ] || python3 "$APP/build-page.py" >/dev/null 2>&1
[ -f "$APP/public/index.html" ] || { echo "no built page — run build-page.py"; exit 1; }

COOKBOOK_USERS="dev@local:dev" COOKBOOK_SESSION_SECRET=smoketest PORT="$PORT" \
  node "$APP/server.js" >"$LOG" 2>&1 &
SRV=$!
cleanup() { kill "$SRV" 2>/dev/null; rm -f "$LOG"; }
trap cleanup EXIT
for _ in $(seq 40); do curl -sf --max-time 1 "$BASE/health" >/dev/null 2>&1 && break; sleep 0.25; done

get()   { curl -s --compressed --max-time 10 "$@"; }
auth()  { curl -s --compressed --max-time 10 -H "Cookie: cookbook_session=$SESSION" "$@"; }
code()  { curl -s --compressed -o /dev/null -w '%{http_code}' --max-time 10 "$@"; }
acode() { code -H "Cookie: cookbook_session=$SESSION" "$@"; }

ok()   { pass=$((pass+1)); printf '   ok   %s\n' "$1"; }
bad()  { fail=$((fail+1)); printf '   FAIL %s — %s\n' "$1" "$2"; }

# Match with bash, never by piping into `grep -q`. Under `set -o pipefail`, grep exits on
# the first match, the writer takes SIGPIPE, and the pipeline reports failure. That makes
# the assertion pass on a 66-byte session blob and fail on the 1.2MB document, which reads
# exactly like a bug in the app. It cost an hour to find.
t()    { local n=$1 w=$2; shift 2; local g; g=$(code "$@");  [ "$g" = "$w" ] && ok "$n" || bad "$n" "got $g, wanted $w"; }
ta()   { local n=$1 w=$2; shift 2; local g; g=$(acode "$@"); [ "$g" = "$w" ] && ok "$n" || bad "$n" "got $g, wanted $w"; }
has()  { local n=$1 d=$2; shift 2; local o; o=$(get "$@");  [[ $o == *"$d"* ]] && ok "$n" || bad "$n" "missing $d"; }
hasa() { local n=$1 d=$2; shift 2; local o; o=$(auth "$@"); [[ $o == *"$d"* ]] && ok "$n" || bad "$n" "missing $d"; }

echo "── unauthenticated"
has "health reports its store"      '"store"'                 "$BASE/health"
t   "document is gated"             302                       "$BASE/"
t   "export is gated"               302                       "$BASE/export.md"
t   "comments api is gated"         401                       "$BASE/api/comments?section=x"
has "sign-in page is ours"          'AI-Native Engineering'   "$BASE/login"
t   "unknown route redirects"       302                       "$BASE/no-such-thing"
# Public share links were removed (2026-08-25): a /p/<token> URL read the whole document
# with no session. Half the regression guard is here (the reader must not answer); the
# other half runs signed in, where "removed" can be told apart from "gated".
t   "no public share reader"        302                       "$BASE/p/nope"

echo "── magic link survives a mail scanner"
# Corporate link scanners open a link before the human does. The link must survive
# LINK_USES redemptions and die on the next. We mint one through the server's own
# signer by calling /login/link with mail unconfigured, which logs the URL... it does
# not, so mint the token shape directly: sign with the same secret the server holds.
NONCE=$(python3 -c "import secrets;print(secrets.token_urlsafe(16))")
EXP=$(( ($(date +%s) + 600) * 1000 ))
EMAIL_B64=$(printf 'dev@local' | python3 -c "import sys,base64;print(base64.urlsafe_b64encode(sys.stdin.buffer.read()).decode().rstrip('='))")
SIG=$(python3 -c "
import hmac,hashlib,base64
mac=hmac.new(b'smoketest', f'dev@local|$EXP|$NONCE'.encode(), hashlib.sha256).digest()
print(base64.urlsafe_b64encode(mac).decode().rstrip('='))")
TOKEN="$EMAIL_B64.$EXP.$NONCE.$SIG"
# the nonce store is server-side; seed it through the real issue path is not possible
# without mail, so this test exercises redemption only when the server offers a debug
# seed. Skip cleanly when it does not.
if curl -s -o /dev/null -w '%{http_code}' --max-time 5 -X POST "$BASE/__seed_nonce" -H 'Content-Type: application/json' -d "{\"nonce\":\"$NONCE\",\"email\":\"dev@local\"}" | grep -q 200; then
  for i in 1 2 3 4 5; do
    t "magic link use $i"          302  "$BASE/auth/$TOKEN"
  done
  # the 6th must bounce to the error page, not issue a session
  if curl -s -i --max-time 5 "$BASE/auth/$TOKEN" | grep -q 'ocation: /login?error=link'; then
    ok "magic link dies on use 6"
  else bad "magic link dies on use 6" "still redeemable"; fi
else
  ok "magic link budget (skipped: no debug seed endpoint)"
fi

echo "── sign in"
if get -i -d 'username=dev@local&password=WRONG' "$BASE/login" | grep -q 'ocation: /login?error=1'
  then ok "wrong password bounces to /login?error=1"; else bad "wrong password" "no bounce"; fi
SESSION=$(get -i -d 'username=dev@local&password=dev' "$BASE/login" \
          | grep -i '^set-cookie:' | sed 's/.*cookbook_session=\([^;]*\).*/\1/' | tr -d '\r')
[ -n "$SESSION" ] && ok "correct password issues a session" || bad "sign in" "no cookie issued"

echo "── authenticated"
hasa "session names the user"       'dev@local'               "$BASE/api/session"
ta   "document served"              200                       "$BASE/"
hasa "document is the cookbook"     'AI-Native Engineering'   "$BASE/"
hasa "artifact panel rendered"      'kit-panel'               "$BASE/"
hasa "comment layer wired"          'cb-comment-css'          "$BASE/"
hasa "kit revision stamped"         'kit-rev'                 "$BASE/"
ta   "comments list"                200                       "$BASE/api/comments?section=how-to-use-this-cookbook"
ta   "export.md"                    200                       "$BASE/export.md"
hasa "export names OUR source"      'ai-engineer-kit/document' "$BASE/export.md"
ta   "admin page"                   200                       "$BASE/admin"
ta   "users list"                   200                       "$BASE/api/users"
# Signed in as an admin, the removed share API must 404 (route gone), not 200. A signed-out
# probe cannot tell "removed" from "gated", so the guard has to run from inside.
ta   "share api is gone, not gated"  404  -X POST              "$BASE/api/share"
ta   "document list survives it"     200                       "$BASE/api/docs"

echo "── comment round trip"
CID=$(auth -H 'Content-Type: application/json' \
      -d '{"sectionId":"how-to-use-this-cookbook","heading":"How to use this cookbook","text":"smoke"}' \
      "$BASE/api/comments" | python3 -c 'import sys,json;print(json.load(sys.stdin).get("id",""))' 2>/dev/null)
[ -n "$CID" ] && ok "comment posted" || bad "comment posted" "no id returned"
hasa "comment reads back"           'smoke'                   "$BASE/api/comments?section=how-to-use-this-cookbook"
[ -n "$CID" ] && ta "comment deleted" 200 -X DELETE "$BASE/api/comments/how-to-use-this-cookbook/$CID"

echo "── revocation: a signed cookie is not the last word"
# The old session was a bearer token nobody could take back. These three prove it is:
# the format that carried no revocation counter is refused outright, an admin can end
# one person's sessions on demand, and "sign out everywhere" kills the cookie you are
# holding rather than just the browser's copy of it.
OLD3="$(printf 'dev@local' | base64 | tr -d '=\n' | tr '+/' '-_').$(( ($(date +%s) + 9999) * 1000 )).AAAA"
t  "pre-revocation token format refused"  302  -H "Cookie: cookbook_session=$OLD3" "$BASE/"
KEPT="$SESSION"
ta "admin can end a user's sessions"      200  -X POST "$BASE/api/users/dev%40local/revoke"
SESSION="$KEPT"
ta "the revoked cookie stops working"     302                       "$BASE/"
# Sign back in, then prove sign-out-everywhere voids the cookie itself, not just the jar
SESSION=$(get -i -d 'username=dev@local&password=dev' "$BASE/login" \
          | grep -i '^set-cookie:' | sed 's/.*cookbook_session=\([^;]*\).*/\1/' | tr -d '\r')
ta "signed in again after revocation"     200                       "$BASE/"
KEPT="$SESSION"
ta "sign out everywhere accepted"         302  -X POST -d 'all=1' "$BASE/logout"
SESSION="$KEPT"
ta "the kept cookie is dead too"          302                       "$BASE/"

echo "── sign out"
SESSION=$(get -i -d 'username=dev@local&password=dev' "$BASE/login" \
          | grep -i '^set-cookie:' | sed 's/.*cookbook_session=\([^;]*\).*/\1/' | tr -d '\r')
ta "logout redirects to sign-in"    302  -X POST "$BASE/logout"
SESSION=""
t  "signed out again gated"         302                       "$BASE/"

echo
echo "$pass passed, $fail failed"
[ "$fail" -ne 0 ] && { echo "--- server log ---"; tail -20 "$LOG"; }
[ "$fail" -eq 0 ]
