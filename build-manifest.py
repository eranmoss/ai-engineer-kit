#!/usr/bin/env python3
"""Derive manifest.json from the artifacts themselves.

The binding between the cookbook and this kit is DERIVED, never maintained. Every
artifact declares its own section, status and purpose in its header; this script
reads those and emits the manifest the cookbook build consumes. Nobody edits a link
table, so the link cannot drift — which matters, because a hand-kept cross-reference
between two repos is exactly what rotted on us before.

Header convention, on one line (comment syntax is whatever the file uses):

    cookbook §7 (agent config files) · §14 · status: Adopting · purpose: One line.

  §N or §N.M   one or more cookbook sections this artifact implements
  status:      Adopting | Researching   (the cookbook's own vocabulary)
  purpose:     one line, shown in the panel

  ./build-manifest.py            write manifest.json
  ./build-manifest.py --check    validate only, non-zero exit on any problem
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'manifest.json')
SKIP_DIRS = {'.git', 'node_modules', 'tests'}
SKIP_ROOT = {'README.md', 'build-manifest.py', 'manifest.json'}   # kit's own tooling; the per-area READMEs ARE artifacts
EXTS = {'.md', '.sh', '.template', '.json', '.py'}

# A header may wrap across lines inside its comment block, so the header is the
# 'cookbook §' line plus lines up to the comment close, at most three in all.
# Deliberately NOT one regex: `^.*cookbook §` under re.S runs greedily to the LAST
# mention in the file, which silently multiplied one artifact's §7 link by three.
def header_of(text):
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if 'cookbook §' not in line:
            continue
        span = [line]
        for j in range(i + 1, min(i + 3, len(lines))):
            if '-->' in span[-1]:
                break
            span.append(lines[j])
        return '\n'.join(span)
    return None

SECTIONS = re.compile(r'§(\d+(?:\.\d+)?)')
STATUS = re.compile(r'status:\s*([A-Za-z]+)', re.M)
PURPOSE = re.compile(r'purpose:\s*(.+?)\s*(?:-->|$)', re.M)   # re.M: a wrapped header means $ must be end-of-LINE


def artifacts():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # sorted, so the same tree always writes the same manifest and a build leaves no diff
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
            if os.path.splitext(name)[1] not in EXTS:
                continue
            if os.path.dirname(rel) == '' and name in SKIP_ROOT:
                continue
            path = os.path.join(dirpath, name)
            try:
                head = open(path, encoding='utf-8').read(4000)
            except (UnicodeDecodeError, OSError):
                continue
            line = header_of(head)
            if line is None:
                continue
            yield rel, line


def build():
    sections, problems, found = {}, [], 0
    for rel, line in artifacts():
        found += 1
        secs = list(dict.fromkeys(SECTIONS.findall(line)))   # an artifact links a section once
        st = STATUS.search(line)
        pu = PURPOSE.search(line)
        if not secs:
            problems.append(f'{rel}: header names no §section')
        if not st:
            problems.append(f'{rel}: header has no status')
        if not pu:
            problems.append(f'{rel}: header has no purpose')
        if not (secs and st and pu):
            continue
        purpose = pu.group(1).rstrip().rstrip(',').rstrip('"').rstrip()
        entry = {'path': rel, 'status': st.group(1), 'purpose': purpose}
        for s in secs:
            sections.setdefault(s, []).append(entry)
    for s in sections:
        sections[s].sort(key=lambda e: e['path'])
    # 'doc' names the document this kit binds to; a build of any other document
    # ignores the manifest rather than reporting every section as missing.
    return {'kit': 'ai-engineer-kit', 'doc': 'cookbook', 'sections': sections}, problems, found


def main():
    manifest, problems, found = build()
    check_only = '--check' in sys.argv

    for p in problems:
        print(f'PROBLEM  {p}')
    if not check_only:
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            f.write('\n')

    # A committed manifest that no longer matches the headers is a link that lies —
    # exactly the drift this derivation exists to prevent. --check catches it.
    if check_only and os.path.exists(OUT):
        current = json.load(open(OUT, encoding='utf-8'))
        if current != manifest:
            print('PROBLEM  manifest.json is stale — run ./build-manifest.py')
            problems.append('stale manifest')

    n_art = sum(len(v) for v in manifest['sections'].values())
    where = ', '.join(f'§{s}' for s in sorted(manifest['sections'], key=lambda x: [int(p) for p in x.split('.')]))
    print(f'{found} artifacts scanned, {n_art} section-links across {where}')
    if problems:
        print(f'{len(problems)} problem(s)')
        return 1
    if not check_only:
        print(f'wrote {os.path.relpath(OUT, ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
