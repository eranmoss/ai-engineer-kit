#!/usr/bin/env python3
"""Split the synced corpus into chunks that keep their heading.

cookbook §9.7 (identity, never content) · status: Adopting · purpose: Splits synced Markdown into heading-scoped chunks with stable identity

  ./corpus/chunk.py            write corpus/chunks.jsonl
  ./corpus/chunk.py --stats    counts only, write nothing

Split on headings, not on a character count. A chunk that begins mid-sentence under no
heading is a chunk whose citation cannot say where it came from, and a citation that
cannot be checked is the failure this whole design exists to avoid. Markdown already
tells us where the semantic boundaries are; using a sliding window would be throwing that
away and then paying an embedding model to guess it back.

Identity is (repo, path, ordinal). Ordinal counts headings in file order, so the same
section keeps its identity when the prose under it is rewritten. Content hashes are for
staleness only.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'files')
LOCK = os.path.join(HERE, 'sources.lock.json')
OUT = os.path.join(HERE, 'chunks.jsonl')
MAX_CHARS = 4000     # ~1k tokens: big enough to hold an argument, small enough to be one answer
MIN_CHARS = 120      # below this a chunk is a heading with nothing under it

HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*$', re.M)


def chunks_for(text):
    """Yield (heading_path, body) per heading section, splitting oversized ones."""
    marks = [(m.start(), len(m.group(1)), m.group(2)) for m in HEADING.finditer(text)]
    if not marks:
        yield ('', text.strip())
        return
    # Preamble above the first heading is real content in a README; do not drop it.
    if marks[0][0] > MIN_CHARS:
        yield ('', text[:marks[0][0]].strip())
    stack = []
    for i, (pos, level, title) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        body = text[pos:end].strip()
        stack = stack[:level - 1] + [title]
        # Carry the ancestor headings: "API guide > Authentication > Rotating a key"
        # reads as a location. "Rotating a key" alone does not.
        path = ' > '.join(stack)
        if len(body) <= MAX_CHARS:
            if len(body) >= MIN_CHARS:
                yield (path, body)
            continue
        # Oversized section: split on blank lines, never mid-paragraph.
        buf = []
        size = 0
        for para in re.split(r'\n\s*\n', body):
            if size + len(para) > MAX_CHARS and buf:
                yield (path, '\n\n'.join(buf))
                buf, size = [], 0
            buf.append(para)
            size += len(para) + 2
        if buf and size >= MIN_CHARS:
            yield (path, '\n\n'.join(buf))


def main():
    if not os.path.exists(LOCK):
        sys.exit('no corpus/sources.lock.json — run ./corpus/sync.py first')
    man = json.load(open(LOCK, encoding='utf-8'))
    rows, skipped = [], 0
    for src in man['sources']:
        slug = src['repo'].replace('/', '__')
        for f in src['files']:
            full = os.path.join(FILES, slug, f['path'])
            try:
                text = open(full, encoding='utf-8').read()
            except OSError:
                skipped += 1
                continue
            for n, (heading, body) in enumerate(chunks_for(text)):
                rows.append({
                    'repo': src['repo'], 'path': f['path'], 'ordinal': n,
                    'heading': heading, 'content': body,
                    'tokens': len(body) // 4,
                    'commit_sha': src['sha'], 'git_ref': src['ref'],
                    'content_sha': hashlib.sha256(body.encode()).hexdigest()[:16],
                    'synced_at': src['fetched_at'],
                })
    if '--stats' not in sys.argv:
        with open(OUT, 'w', encoding='utf-8') as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')

    by_repo = {}
    for r in rows:
        by_repo[r['repo']] = by_repo.get(r['repo'], 0) + 1
    for repo in sorted(by_repo):
        print(f'   {repo:<42} {by_repo[repo]:>4} chunks')
    tok = sum(r['tokens'] for r in rows)
    big = [r for r in rows if len(r['content']) > MAX_CHARS]
    print(f'\n   {len(rows)} chunks, ~{tok // 1000}k tokens, '
          f'median {sorted(len(r["content"]) for r in rows)[len(rows) // 2]} chars')
    if big:
        print(f'   {len(big)} chunk(s) still over {MAX_CHARS} chars (a single paragraph that long)')
    if skipped:
        print(f'   {skipped} file(s) in the manifest were missing on disk — re-run sync.py')
    return 0


if __name__ == '__main__':
    sys.exit(main())
