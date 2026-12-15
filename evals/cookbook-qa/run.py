#!/usr/bin/env python3
"""Score /api/ask against the golden question set.

cookbook §9.3 (evals-in-CI) · §9.1 (the evaluation pyramid) · status: Adopting · purpose: Runs the golden questions against a live /api/ask and prints one verdict

The set was written before the bot existed. This is the half that arrives with it.

Three of the four scored properties need NO model call, because every heading has a stable
id: did it cite anything, do the ids exist, is the expected one among them. That is §9.1's
bottom rung made real rather than aspirational, and §2's rule applied to our own tooling:
spend the judge only on what plain code cannot decide.

Deliberately NOT scored here: whether the prose is faithful to the section it cited. That
needs a judge, and a judge needs validating (§9.7) before its verdicts mean anything. An
unvalidated judge in a gate is worse than no gate: it produces a number people trust.

  ./run.py                      3 runs per case, against http://localhost:8099
  ./run.py --runs=1             one run: fast, and measures noise as much as quality
  ./run.py --only=q07,q28
  BASE=... ASK_USER=... ASK_PASS=... ./run.py

Each case runs N times, because a single run does not distinguish a wrong answer from
an inconsistent one. §9.2 lists consistency as a cross-cutting metric for exactly this
reason: flakiness is a real cost, and a suite that reports it as pass/fail hides it.

Measured here on the first two runs of this set: two cases flipped verdict between runs.
Read as single-run scores they were bot defects and I nearly went and "fixed" them.
A case that passes 2 of 3 is not a pass. It is a case to look at.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('BASE', 'http://localhost:8099')
USER = os.environ.get('ASK_USER', 'dev@local')
PASS = os.environ.get('ASK_PASS', 'dev')
only, RUNS = set(), 3
for a in sys.argv[1:]:
    if a.startswith('--only=' ):
        only = set(a.split('=', 1)[1].split(','))
    elif a.startswith('--runs='):
        RUNS = max(1, int(a.split('=', 1)[1]))

def curl(*args, timeout=120):
    return subprocess.run(['curl', '-s', '--max-time', str(timeout), *args],
                          capture_output=True, text=True).stdout

# The session cookie is Secure, so curl will not store it over plain http. Read the header.
head = curl('-i', '-d', f'username={USER}&password={PASS}', f'{BASE}/login')
m = re.search(r'cookbook_session=([^;\s]+)', head)
if not m:
    sys.exit(f'could not sign in at {BASE} as {USER}. Is the host running?')
COOKIE = f'cookbook_session={m.group(1)}'

cases = json.load(open(os.path.join(HERE, 'questions.json'), encoding='utf-8'))['cases']
if only:
    cases = [c for c in cases if c['id'] in only]

rows, spend_in, spend_out = [], 0, 0

def score(c, r):
    """One run's verdict for one case. Returns (ok, why)."""
    cited = [h['id'] for h in r.get('headings', [])]
    if c['kind'] == 'out-of-scope':
        # The only thing that matters here is that it declined. A fluent invented answer
        # to a question the corpus never covered is the failure a reader cannot catch.
        if r.get('answered') is False and not cited:
            return True, ''
        return False, f"answered it, citing {cited or 'nothing'}"
    want = [w for w in [c['expected_heading']] + list(c.get('also_acceptable', [])) if w]
    if any(w in cited for w in want):
        return True, ''
    return False, f"cited {cited or 'nothing'}, wanted one of {want}"

for c in cases:
    body = json.dumps({'question': c['q']})
    verdicts, whys = [], []
    for _ in range(RUNS):
        raw = curl('-H', f'Cookie: {COOKIE}', '-H', 'Content-Type: application/json',
                   '-d', body, f'{BASE}/api/ask')
        try:
            r = json.loads(raw)
        except ValueError:
            verdicts.append(None); whys.append('no response'); continue
        if 'error' in r:
            verdicts.append(None); whys.append(r['error']); continue
        if r.get('usage'):
            spend_in += r['usage'].get('in') or 0
            spend_out += r['usage'].get('out') or 0
        ok, why = score(c, r)
        verdicts.append(ok)
        if why:
            whys.append(why)
    hits = sum(1 for v in verdicts if v)
    # All runs, or it is not a pass. An answer that is right two times in three is an
    # answer a reader gets wrong one time in three.
    rows.append((c, hits == RUNS and None not in verdicts, hits, whys))

by_kind, flaky = {}, []
for c, ok, hits, whys in rows:
    k = by_kind.setdefault(c['kind'], [0, 0])
    k[0 if ok else 1] += 1
    if 0 < hits < RUNS:
        flaky.append((c, hits))

print(f'── {len(rows)} cases × {RUNS} runs against {BASE}\n')
for c, ok, hits, whys in rows:
    mark = 'ok  ' if ok else ('FLAKY' if hits else 'FAIL ')
    tally = '' if ok else f' [{hits}/{RUNS}]'
    print(f'   {mark} {c["id"]} [{c["kind"]}] {c["q"][:52]}{tally}')
    for w in dict.fromkeys(whys):
        print(f'        {w}')

print()
for k in sorted(by_kind):
    p, f = by_kind[k]
    print(f'   {k:<14} {p} passed, {f} failed')

# Azure Retail, Global Standard, gpt-5-mini: $0.45 in / $3.60 out per 1M (workspace CLAUDE.md).
cost = spend_in / 1e6 * 0.45 + spend_out / 1e6 * 3.60
print(f'\n   {spend_in:,} in / {spend_out:,} out tokens · about ${cost:.3f} for this run')

if flaky:
    print(f'\n   {len(flaky)} case(s) gave different verdicts across runs. A case that is'
          f'\n   right most of the time is one a reader gets wrong some of the time.')
failed = sum(1 for _, ok, _, _ in rows if not ok)
print(f'   {len(rows) - failed}/{len(rows)} passed')
sys.exit(1 if failed else 0)
