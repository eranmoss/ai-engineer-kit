#!/usr/bin/env python3
"""Validate the golden question set against the document it claims to test.

cookbook §9.3 (evals-in-CI) · §9.6 (golden rulings) · status: Adopting · purpose: Checks every expected heading in the question set still exists in the document

The set is data, and data rots. A golden keyed to a heading that was renamed at the
last refresh does not fail loudly; it fails as a permanently-unreachable case that
quietly stops testing anything. This runs before there is a bot, and keeps running
after, which is the point: the gate exists before the thing it gates.

Deliberately checks IDENTITY, not text. Heading ids are stable across a rewrite of
the prose under them; the prose is not. Same rule as §9.7.

  ./check-set.py            check against ../../document/page.html
  PAGE=<path> ./check-set.py

Exit 0 = every case resolvable. Exit 1 = at least one broken.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.join(HERE, 'questions.json')
PAGE = os.environ.get('PAGE', os.path.join(HERE, '..', '..', 'document', 'page.html'))

if not os.path.exists(PAGE):
    # This used to be a SKIP, back when the document lived in another repo behind a
    # gitignored symlink that might not exist. It does not any more: the document is
    # committed here, so its absence is a broken repo and not a missing convenience.
    # A check that cannot run and says so is fine; one that passes is not.
    sys.exit(f'FAIL  no document at {PAGE}')

ids = set(re.findall(r'<h[1-6] id="([^"]+)"', open(PAGE, encoding='utf-8').read()))
cases = json.load(open(SET, encoding='utf-8'))['cases']

problems, seen = [], set()
for c in cases:
    cid = c.get('id', '?')
    if cid in seen:
        problems.append(f'{cid}: duplicate id')
    seen.add(cid)
    for field in ('kind', 'q', 'why'):
        if not c.get(field):
            problems.append(f'{cid}: missing {field}')

    wanted = [c.get('expected_heading')] + list(c.get('also_acceptable', []))
    wanted = [w for w in wanted if w]

    if c.get('kind') == 'out-of-scope':
        # The whole point of these is that no heading answers them. An expected
        # heading here means the case was miscategorised, not that it is stricter.
        if c.get('expected_heading'):
            problems.append(f'{cid}: out-of-scope case names an expected_heading')
    elif not c.get('expected_heading'):
        problems.append(f'{cid}: no expected_heading and not out-of-scope')

    for w in wanted:
        if w not in ids:
            problems.append(f'{cid}: heading "{w}" does not exist in the document')

kinds = {}
for c in cases:
    kinds[c.get('kind', '?')] = kinds.get(c.get('kind', '?'), 0) + 1

for p in problems:
    print(f'PROBLEM  {p}')
print(f'{len(cases)} cases: ' + ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())))

# A set with no abstention cases scores a bot only where it is easy. Fail loudly:
# in-scope-only is the shape that makes a confidently-wrong bot look excellent.
oos = kinds.get('out-of-scope', 0)
if oos < len(cases) // 8:
    print(f'PROBLEM  only {oos} out-of-scope cases; the set cannot detect a bot that never declines')
    problems.append('too few abstention cases')

print(f'{len(problems)} problem(s)' if problems else 'every case resolves against the document')
sys.exit(1 if problems else 0)
