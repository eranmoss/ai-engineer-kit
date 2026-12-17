#!/usr/bin/env python3
"""Fetch the declared corpus from GitHub, stamped with the commit each file came from.

cookbook §9.8 (stamp hand-carried artifacts) · §7 (one source of truth) · status: Adopting · purpose: Fetches the declared repositories from their remotes and records the sha each file came from

  ./corpus/sync.py            fetch everything in sources.json
  ./corpus/sync.py --check    fail if the working copy is stale against the remotes
  ./corpus/sync.py --dry-run  resolve shas and sizes, write nothing

Reads from REMOTES, never from a working copy on this machine. A working copy is one
person's checkout at one moment: it can be a branch, mid-edit, or six months behind, and
none of that is visible to whatever reads it afterwards. The remote at a named ref is a
fact two people can agree on.

Every file lands with the repo, ref, commit sha and fetch time recorded next to it, so an
answer built from it can say which state of the world it came from. That is §9.8's rule
about stamped artifacts, applied to the thing the bot reads.

Auth is whatever login this repository itself pushes with (its own git credential helper),
so the corpus can read what its owner can and nothing from another account signed in on the
same machine. No token is handled, written or logged here.
"""
import fnmatch
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources.json')
FILES = os.path.join(HERE, 'files')
LOCK = os.path.join(HERE, 'sources.lock.json')
REPOS = os.path.join(HERE, 'repos')
# Never carried into the manifest, whatever the include patterns say. A file
# whose whole purpose is to hold credentials has no business in a document
# describing a repository, and not fetching it beats redacting it later.
NEVER = re.compile(r'^(\.env($|\.)|.*\.(pem|key|p12|pfx|jks|keystore)$|id_(rsa|ed25519)$)', re.I)
CHECK = '--check' in sys.argv
DRY = '--dry-run' in sys.argv


def own_helper():
    r = subprocess.run(['git', '-C', HERE, 'config', '--get-all', 'credential.https://github.com.helper'],
                       capture_output=True, text=True)
    found = [x for x in r.stdout.splitlines() if x]
    return found[-1] if found else '!gh auth git-credential'


def git(*args, cwd=None):
    # Two auth paths: a person's machine uses this repository's own helper; a job has no
    # helper and passes GITHUB_TOKEN instead. An inline helper echoes it, so the token
    # never lands in a URL, an argv, or a file.
    if os.environ.get('GITHUB_TOKEN'):
        cred = "!f(){ echo username=x-access-token; echo password=$GITHUB_TOKEN; };f"
    else:
        cred = own_helper()
    # the empty value first drops every other helper on the machine: a second account's
    # login must not answer for this one
    key = 'credential.https://github.com.helper'
    r = subprocess.run(('git', '-c', 'credential.helper=', '-c', f'{key}=', '-c', f'{key}={cred}') + args,
                       cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1][:200])
    return r.stdout.strip()


def replace_dir(staged, target):
    """Atomically replace a persistent directory with a staged one, §9.9-compliant.

    Rule 1 says a recursive delete targets only /tmp or a directory this run created.
    A persistent corpus dir is neither — so it is never deleted in place. It is MOVED
    into a graveyard this run created (a rename, not a delete), the staged dir takes
    its place, and the graveyard — which this run owns — is deleted. Every step
    asserts, nothing is silenced, and a failure leaves either the old or the new dir
    intact, never neither. Rewritten after an external review found the previous
    version doing exactly what §9.9 forbids, in the repo that wrote §9.9.
    """
    target = os.path.abspath(target)
    assert target.startswith(HERE + os.sep), f'refusing to touch outside corpus/: {target}'
    graveyard = tempfile.mkdtemp(prefix='corpus-old-')
    assert graveyard.startswith(tempfile.gettempdir() + os.sep)
    if os.path.exists(target):
        shutil.move(target, os.path.join(graveyard, os.path.basename(target)))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.move(staged, target)
    shutil.rmtree(graveyard)


def fetch(source, dest):
    """Shallow clone of one source at a named ref. Returns (sha, [(relpath, abspath)]).

    A FULL checkout, not a sparse one. The repo manifest is derived from the code (routes,
    tables, env vars) as much as from the docs, and you cannot derive a route list from
    files you did not fetch. 20 MB and three seconds a repo; the sparse version saved
    neither enough to matter.
    """
    url = f"https://github.com/{source['repo']}.git"
    # Blobless rather than --depth 1. Shallow gives every file the same commit date, which
    # makes "which of these two designs is current" unanswerable. Full history with lazy
    # blobs costs about six seconds and 8 MB, and buys a real last-modified per file.
    git('clone', '--filter=blob:none', '--branch', source.get('ref', 'main'), url, dest)
    sha = git('rev-parse', 'HEAD', cwd=dest)
    picked = []
    for root, dirs, names in os.walk(dest):
        dirs[:] = [d for d in dirs if d != '.git']
        for n in names:
            full = os.path.join(root, n)
            rel = os.path.relpath(full, dest)
            # sparse-checkout is a filter, not a guarantee: it can bring along siblings.
            # Match again, so what lands is exactly what was declared.
            if NEVER.match(os.path.basename(rel)):
                continue
            if any(fnmatch.fnmatch(rel, pat) for pat in source['include']):
                picked.append((rel, full))
    return sha, sorted(picked)


def main():
    sources = json.load(open(SRC, encoding='utf-8'))['sources']
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    old = {}
    if os.path.exists(LOCK):
        old = {s['repo']: s for s in json.load(open(LOCK, encoding='utf-8'))['sources']}

    entries, problems, total = [], [], 0
    staged = tempfile.mkdtemp(prefix='corpus-')
    try:
        for s in sources:
            tmp = os.path.join(tempfile.mkdtemp(prefix='clone-'), 'r')
            try:
                sha, picked = fetch(s, tmp)
            except RuntimeError as err:
                problems.append(f"{s['repo']}: {err}")
                print(f"   FAIL {s['repo']}: {err}")
                continue

            was = old.get(s['repo'], {}).get('sha')
            moved = was and was != sha
            files = []
            for rel, full in picked:
                size = os.path.getsize(full)
                total += size
                files.append({'path': rel, 'bytes': size})
                if not DRY:
                    out = os.path.join(staged, s['repo'].replace('/', '__'), rel)
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    shutil.copy2(full, out)
            entry = {'repo': s['repo'], 'ref': s.get('ref', 'main'), 'sha': sha,
                     'fetched_at': now, 'why': s.get('why', ''), 'files': files}
            if s.get('deployed'):
                entry['deployed'] = s['deployed']
            entries.append(entry)
            if not DRY:
                # The working checkout, for the derivers. Gitignored: it is a cache of
                # someone else's repository at a sha we already recorded, so committing
                # it would be a second copy that can disagree with the first.
                keep = os.path.join(REPOS, s['repo'].replace('/', '__'))
                staged_keep = os.path.join(tempfile.mkdtemp(prefix='keep-'), 'r')
                shutil.copytree(tmp, staged_keep, ignore=shutil.ignore_patterns('node_modules'))
                replace_dir(staged_keep, keep)
            flag = '  (moved)' if moved else ('  (new)' if not was else '')
            print(f"   ok   {s['repo']:<42} {sha}  {len(files):>2} files{flag}")
            if CHECK and moved:
                problems.append(f"{s['repo']} moved {was} -> {sha}: the corpus is stale")
            # §9.9, written in this repo's own blood: prove disposability before deleting.
            # This exact line, handed a real path by a later change, deleted the workspace
            # on 2026-08-20. The assert makes that class of change fail loudly instead.
            doomed = os.path.dirname(tmp)
            assert doomed.startswith(tempfile.gettempdir() + os.sep),                 f'refusing to delete outside the temp dir: {doomed}'
            shutil.rmtree(doomed)

        if not DRY and not problems:
            replace_dir(staged, FILES)
            with open(LOCK, 'w', encoding='utf-8') as fh:
                json.dump({'synced_at': now, 'sources': entries}, fh, indent=2, ensure_ascii=False)
                fh.write('\n')
    finally:
        # staged was created this run under the temp dir: rule 1 permits deleting it,
        # and a failure here must be heard, not swallowed.
        if os.path.isdir(staged):
            assert staged.startswith(tempfile.gettempdir() + os.sep)
            shutil.rmtree(staged)

    n = sum(len(e['files']) for e in entries)
    print(f"\n   {len(entries)} source(s), {n} files, {total // 1024} KB (~{total // 4000}k tokens)")
    # The whole corpus goes into one prompt today. Say when that stops being true rather
    # than finding out as a truncated answer nobody can spot.
    if total > 400000:
        print('   !! over ~100k tokens: this no longer fits comfortably in one prompt.')
        print('      That is the trigger to add retrieval, not a reason to trim quietly.')
    for p in problems:
        print(f'   PROBLEM  {p}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
