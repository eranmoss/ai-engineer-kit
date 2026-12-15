#!/usr/bin/env python3
"""Refuse to write a secret into a generated artifact.

cookbook §7 (a secrets guard fails CLOSED) · status: Adopting · purpose: Redacts credential-shaped strings from generated output and fails the run rather than publishing one

  from scrub import scrub          text, findings = scrub(text)
  ./corpus/scrub.py <file>...      check files, non-zero if anything is found

The repo manifest is derived from other people's repositories, and a repository can
contain a credential its author never meant to publish. This file is the last thing
between that and a committed artifact.

Fails CLOSED, unlike the staging guard. That is a deliberate difference and the hooks
doctrine states the rule: a missed block on bulk staging is a recoverable git mistake, so
it fails open; a missed secret is unbounded, so it fails closed. A run that cannot check
must stop, not continue quietly.

Redaction alone is not enough and never the whole answer: if a credential reached here it
is in the source repository too, and it needs rotating there. The report says so.
"""
import re
import sys

PATTERNS = [
    # The password half must not already be a redaction marker. Flagging `svc:***@host`
    # as a leak is how a guard earns a reputation for crying wolf and then gets disabled,
    # at which point you have neither the guard nor the practice it was protecting.
    ('credential in a URL',   re.compile(
        r'(?<![\w.])[a-z][a-z0-9+.-]*://[^/\s:@]+:'
        r'(?!(?:\*+|x{3,}|\.{3,}|redacted|hidden|secret|<[^>]*>|%[sd]|\$\{[^}]*\}|\[[^\]]*\])@)'
        r'[^/\s@]+@', re.I)),
    ('assigned secret',       re.compile(r'\b(?:pass(?:word|wd)?|secret|token|api[_-]?key|access[_-]?key|client[_-]?secret|auth)\b\s*[:=]\s*["\']?(?!\s*$)(?!(?:null|none|true|false|undefined|process\.|<|\$|\{|\*{3}|x{3}|your|example|changeme|placeholder)\b)[A-Za-z0-9/_+=.-]{12,}', re.I)),
    ('JWT',                   re.compile(r'\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')),
    ('OpenAI-style key',      re.compile(r'\bsk-[A-Za-z0-9]{20,}')),
    ('GitHub token',          re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}')),
    ('AWS access key id',     re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('Azure storage key',     re.compile(r'\bAccountKey=[A-Za-z0-9+/=]{40,}')),
    ('private key block',     re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),
    ('Slack token',           re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}')),
]


def scrub(text):
    """Returns (redacted_text, [(kind, sample), ...]). Sample is truncated, never whole."""
    findings = []
    out = text
    for kind, rx in PATTERNS:
        def take(m):
            raw = m.group(0)
            # Keep enough to find it in the source, never enough to use it.
            findings.append((kind, raw[:12] + '…'))
            return f'[REDACTED: {kind}]'
        out = rx.sub(take, out)
    return out, findings


def main(argv):
    bad = 0
    for path in argv:
        try:
            text = open(path, encoding='utf-8', errors='ignore').read()
        except OSError as err:
            print(f'PROBLEM  {path}: {err}')
            bad += 1
            continue
        _, found = scrub(text)
        for kind, sample in found:
            print(f'SECRET   {path}: {kind} ({sample})')
            bad += 1
    print('no credential-shaped strings found' if not bad else
          f'{bad} finding(s). Redacting is not the fix: rotate it in the source repository.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
