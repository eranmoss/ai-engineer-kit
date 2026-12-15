#!/usr/bin/env bash
# Fixtures for the corpus generators. cookbook §7 (a guard without fixtures is theatre)
#
# scrub.py is the one that has to be right: it is the last thing between a credential in
# someone else's repository and a committed artifact. It is not load-bearing yet, because
# nothing generated so far emits file CONTENT. It becomes load-bearing the moment the
# extraction step quotes a document, so it is tested now rather than then.
#
# Coverage rule, same as the hooks: something it must catch, something it must NOT catch,
# and every near-miss the matching could get wrong.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRUB="$HERE/../scrub.py"
pass=0; fail=0
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT

must()  { printf '%s\n' "$2" > "$T/c"; if ! "$SCRUB" "$T/c" >/dev/null 2>&1; then pass=$((pass+1)); printf '   ok   catches %s\n' "$1"; else fail=$((fail+1)); printf '   FAIL missed %s\n' "$1"; fi; }
must_not() { printf '%s\n' "$2" > "$T/c"; if "$SCRUB" "$T/c" >/dev/null 2>&1; then pass=$((pass+1)); printf '   ok   allows %s\n' "$1"; else fail=$((fail+1)); printf '   FAIL false positive on %s\n' "$1"; fi; }
redacts() { printf '%s\n' "$2" > "$T/c"; out=$(python3 -c "
import sys; sys.path.insert(0,'$HERE/..')
from scrub import scrub
print(scrub(open('$T/c').read())[0])")
  if printf '%s' "$out" | grep -qF "$3"; then fail=$((fail+1)); printf '   FAIL %s survived redaction\n' "$1"; else pass=$((pass+1)); printf '   ok   redacts %s\n' "$1"; fi; }

echo "── must catch"
must "credential in a postgres URL" 'DATABASE_URL=postgresql://svc:hunter2hunter2@db.example.com/app'
must "credential in an https URL"   'curl https://admin:s3cr3tp4ssw0rd@internal.example.com/x'
must "GitHub PAT"                   'GH=ghp_abcdefghijklmnopqrstuvwxyz012345'
must "OpenAI-style key"             'key = "sk-abcdefghijklmnopqrstuvwxyz123456"'
must "JWT"                          'auth: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0'
must "AWS access key id"            'AKIAIOSFODNN7EXAMPLE is the id'
must "private key block"            '-----BEGIN RSA PRIVATE KEY-----'
must "Azure storage AccountKey"     'AccountKey=abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGH=='
must "assigned api_key"             'api_key: 9f8e7d6c5b4a39281706afbe'

echo "── must NOT catch (these are the ones that make a guard get disabled)"
must_not "an env var NAME"          'AI_CHAT_KEY is read from the environment'
must_not "process.env reference"    'const key = process.env.AI_CHAT_BULK_KEY;'
must_not "a placeholder"            'password: changeme'
must_not "an example value"         'api_key = "your-api-key-here"'
must_not "a plain hostname"         'It calls https://api.partner.example for rates.'
must_not "prose about secrets"      'Every secret lives in Key Vault and is referenced from there.'
must_not "a redacted string"        'DATABASE_URL=postgresql://svc:***@db.example.com/app'
must_not "a terraform reference"    'value = var.cookbook_session_secret'

echo "── redaction removes the value, not just the report"
redacts "the password" 'url = postgresql://svc:hunter2hunter2@db/app' 'hunter2hunter2'
redacts "the token"    'GH=ghp_abcdefghijklmnopqrstuvwxyz012345'       'ghp_abcdefghijklmnopqrstuvwxyz012345'

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
