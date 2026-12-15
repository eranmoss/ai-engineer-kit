#!/usr/bin/env python3
"""Score /api/ask's repos corpora against the golden set. Same discipline as
cookbook-qa: identity-scored where possible, refusals half the point.

  BASE=http://localhost:8099 ./run.py [--runs=N]
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('BASE', 'http://localhost:8099')
USER = os.environ.get('ASK_USER', 'dev@local'); PW = os.environ.get('ASK_PASS', 'dev')
RUNS = 3
for a in sys.argv[1:]:
    if a.startswith('--runs='): RUNS = max(1, int(a.split('=')[1]))

def curl(*args, t=120):
    return subprocess.run(['curl', '-s', '--max-time', str(t), *args],
                          capture_output=True, text=True).stdout

m = re.search(r'cookbook_session=([^;\s]+)',
              curl('-i', '-d', f'username={USER}&password={PW}', f'{BASE}/login'))
if not m: sys.exit(f'cannot sign in at {BASE}')
CK = f'cookbook_session={m.group(1)}'

cases = json.load(open(os.path.join(HERE, 'questions.json')))['cases']
passed = failed = 0
for c in cases:
    hits = 0; whys = []
    for _ in range(RUNS):
        raw = curl('-H', f'Cookie: {CK}', '-H', 'Content-Type: application/json',
                   '-d', json.dumps({'question': c['q'], 'corpus': c['corpus']}),
                   f'{BASE}/api/ask')
        try: r = json.loads(raw)
        except ValueError: whys.append('no response'); continue
        named = [x['repo'] for x in r.get('repos') or []]
        if c['expected_repos'] is None:
            ok = r.get('answered') is False and not named
            if not ok: whys.append(f'answered, naming {named or "nothing"}')
        else:
            ok = any(e in named for e in c['expected_repos'])
            if not ok: whys.append(f'named {named or "nothing"}')
        hits += ok
    ok = hits == RUNS
    passed += ok; failed += (not ok)
    tag = 'ok  ' if ok else ('FLAKY' if hits else 'FAIL ')
    print(f'   {tag} {c["id"]} [{c["kind"]}] {c["q"][:56]}' + ('' if ok else f' [{hits}/{RUNS}]'))
    for w in dict.fromkeys(whys): print(f'        {w}')
print(f'\n   {passed}/{len(cases)} passed')
sys.exit(1 if failed else 0)
