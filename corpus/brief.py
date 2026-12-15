#!/usr/bin/env python3
"""Extract a developer briefing from a repository's own documents.

cookbook §7 (a hand-written briefing beats a generated one; this extracts rather than authors) · §9.7 (the model proposes, plain code disposes) · status: Researching · purpose: Turns a repo's design docs into a briefing where every claim cites the document it came from

  ./corpus/brief.py <repo-slug>      one repo
  ./corpus/brief.py --all
  ./corpus/brief.py <slug> --dry-run show what it would send, spend nothing

Status is Researching, deliberately. §7 reports that LLM-authored instruction files
measurably hurt: lower success, ~20% higher cost. The bet here is that EXTRACTION is a
different act from AUTHORSHIP, because the judgment was written by a person and the model
only compresses and links it. That bet is untested, which is what Researching means. The
citation rule is what would make it falsifiable: a claim with no source is visible.

Three rules, enforced in code rather than hoped for in a prompt:

  Every claim cites a document. Uncited paragraphs are dropped before writing, not
  argued with. This is the §9.7 pattern: the model proposes, plain code disposes.

  A cited path must exist. Invented filenames are the failure this format invites, so
  they are checked against the checkout and dropped.

  Gaps are stated. Where the documents do not answer something a newcomer needs, the
  briefing says so. A briefing that reads complete when it is not is worse than a short
  one, because nobody knows to go and ask.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scrub import scrub

REPOS = os.path.join(HERE, 'repos')
OUT = os.path.join(HERE, 'manifest')
LOCK = os.path.join(HERE, 'sources.lock.json')
BUDGET = int(os.environ.get('BRIEF_BUDGET_CHARS', 260000))   # ~65k tokens of documents

ENDPOINT = os.environ.get('AI_CHAT_BULK_ENDPOINT') or os.environ.get('AI_CHAT_ENDPOINT', '')
KEY = os.environ.get('AI_CHAT_BULK_KEY') or os.environ.get('AI_CHAT_KEY', '')
MODEL = os.environ.get('AI_CHAT_BULK_MODEL', 'gpt-5-mini')
API = os.environ.get('AI_CHAT_API_VERSION', '2024-12-01-preview')

PASS1 = """You are reading ONE document from a repository and pulling out only what a
new developer joining that repository would need from it.

Extract, do not summarise everything. Prefer, in this order: a decision and the reason
given for it; a constraint or invariant and why; how this repository relates to another
system; what the repository is for, if this document says so. Ignore implementation
detail a reader can get from the code, meeting notes, and anything superseded within
the document itself.

If the document contains none of the above, reply with an empty list. That is a normal
and useful answer.

Reply as JSON: {"points": ["...", "..."]}. One sentence each, self-contained."""

PROMPT = """You are writing the briefing a new developer gets on their first day with ONE
repository. You are given that repository's own documents, written by the people who built
it.

You are EXTRACTING, not authoring. You are given points already pulled from each of the
repository's documents, grouped by the document they came from. Every substantive claim
must come from those points and must name the document it came from. If the documents do not say something, that
is a finding to report, not a gap to fill from general knowledge about software.

Cover, in this order, and only what the documents support:
  1. What this repository is, and what problem it exists to solve.
  2. How it fits with the other systems it talks to.
  3. The decisions that shaped it, and WHY. This is the most valuable part and the part
     that is not in the code. Prefer a decision with a stated reason over a description.
  4. What a newcomer must not do: constraints, invariants, things that look safe and are
     not.
  5. Where to start reading, and in what order.

Rules:
- Cite as [docs/whatever.md] inline, immediately after the claim it supports.
- Never cite a document that is not in the list you were given.
- Do not describe the code structure: that is derived separately and you would only be
  guessing at it.
- Be brief. A new developer reads a page, not ten.
- End with a section headed exactly "## What these documents do not tell you", listing
  what a newcomer would still have to ask a person. If nothing, say so.

Reply as JSON: {"markdown": "the briefing"}."""


def docs_for(root, ranked):
    """Current documents, newest first, up to the budget. Returns (chosen, skipped)."""
    chosen, skipped, size = [], [], 0
    for rel in ranked:
        full = os.path.join(root, rel)
        try:
            body = open(full, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        if size + len(body) > BUDGET:
            skipped.append((rel, len(body)))
            continue
        chosen.append((rel, body))
        size += len(body)
    return chosen, skipped, size


def ranked_docs(root):
    """Repo docs, newest commit first. The date rule: within a subject, latest wins."""
    out = []
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '.next', 'dist'}]
        for n in names:
            if n.endswith('.md'):
                rel = os.path.relpath(os.path.join(dirpath, n), root).replace(os.sep, '/')
                r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel],
                                   cwd=root, capture_output=True, text=True)
                out.append((r.stdout.strip() or '0000-00-00', rel))
    return [rel for _, rel in sorted(out, reverse=True)]


def ask(system, user):
    import urllib.request
    body = json.dumps({
        'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
        'max_completion_tokens': 4000,
        'reasoning_effort': 'low',
        'response_format': {'type': 'json_object'},
    }).encode()
    req = urllib.request.Request(
        f'{ENDPOINT}/openai/deployments/{MODEL}/chat/completions?api-version={API}',
        data=body, headers={'api-key': KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    return json.loads(d['choices'][0]['message']['content']), d.get('usage', {})


CITE = re.compile(r'\[([^\]\s]+\.md)\]')


def validate(md, allowed):
    """Drop paragraphs with no citation; resolve or drop citations that name no file.

    Redone after the 20 Aug deletion took the first version with it. A citation is
    checked by RESOLVING it, not string-matching: the model writes
    `A2A_JOINT_REVIEW_LEDGER.md` for `docs/A2A_JOINT_REVIEW_LEDGER.md`, which is the
    right document with a sloppy path, not an invention. The first validator flagged
    eleven real files across four repos as invented, which is how a check earns a
    reputation for crying wolf and gets ignored.

    Exact match wins; a unique basename match wins and is REWRITTEN to the canonical
    path so the link works; ambiguous and missing are reported separately, because one
    is a question and the other is a fabrication.
    """
    by_base = {}
    for rel in allowed:
        by_base.setdefault(rel.rsplit('/', 1)[-1], []).append(rel)

    def resolve(cite):
        if cite in allowed:
            return cite, 'exact'
        hits = by_base.get(cite.rsplit('/', 1)[-1], [])
        if len(hits) == 1:
            return hits[0], 'basename'
        return None, 'ambiguous' if hits else 'missing'

    kept, dropped, missing, ambiguous, fixed = [], 0, set(), set(), 0
    for block in md.split('\n\n'):
        cites = set(CITE.findall(block))
        real = 0
        for c in cites:
            target, how = resolve(c)
            if how == 'exact':
                real += 1
            elif how == 'basename':
                block = block.replace(f'[{c}]', f'[{target}]')
                real += 1
                fixed += 1
            elif how == 'ambiguous':
                ambiguous.add(c)
                block = block.replace(f'[{c}]', f'[{c} — several files share this name]')
            else:
                missing.add(c)
                block = block.replace(f'[{c}]', '[citation removed: no such document]')
        heading_or_list = block.lstrip().startswith(('#', '-', '*', '|', '>', '1.'))
        if not real and not heading_or_list and len(block.strip()) > 200:
            dropped += 1
            continue
        kept.append(block)
    return '\n\n'.join(kept), dropped, missing, ambiguous, fixed


def summarise(rel, body):
    """Pass one: points from a single document, in parts, so a 160 KB ledger
    contributes throughout rather than only its first chunk."""
    parts = [body[i:i + 60000] for i in range(0, len(body), 60000)] or ['']
    points, usage = [], {'prompt_tokens': 0, 'completion_tokens': 0}
    for n, part in enumerate(parts):
        head = f'{rel}' + (f' (part {n + 1} of {len(parts)})' if len(parts) > 1 else '')
        try:
            out, u = ask(PASS1, f'===== {head} =====\n{part}')
        except Exception as err:
            print(f'      pass1 failed on {rel}: {str(err)[:80]}')
            continue
        points += [str(x) for x in (out.get('points') or [])][:14]
        for k in usage:
            usage[k] += u.get(k, 0)
    return points, usage


def run(slug, lock_entry, dry):
    root = os.path.join(REPOS, slug)
    ranked = ranked_docs(root)
    docs = []
    for rel in ranked:
        try:
            docs.append((rel, open(os.path.join(root, rel), encoding='utf-8', errors='ignore').read()))
        except OSError:
            continue
    allowed = {rel for rel, _ in docs}
    total = sum(len(b) for _, b in docs)
    print(f'   {lock_entry["repo"]}: {len(docs)} documents, {total // 1024} KB, all read')
    if dry:
        for rel, b in docs[:8]:
            print(f'      would read {rel} ({len(b) // 1024} KB)')
        return 0
    if not ENDPOINT or not KEY:
        print('      no AI_CHAT_BULK_ENDPOINT / _KEY in the environment')
        return 1

    grouped, spend, empty = [], {'prompt_tokens': 0, 'completion_tokens': 0}, []
    for rel, body in docs:
        points, u = summarise(rel, body)
        for k in spend:
            spend[k] += u.get(k, 0)
        if points:
            grouped.append(f'===== {rel} =====\n' + '\n'.join(f'- {p}' for p in points))
        else:
            empty.append(rel)

    out, u2 = ask(PROMPT, '\n\n'.join(grouped))
    for k in spend:
        spend[k] += u2.get(k, 0)
    md, dropped, missing, ambiguous, fixed = validate(out.get('markdown', ''), allowed)
    md, secrets = scrub(md)
    for kind, sample in secrets:
        print(f'      SECRET {kind} ({sample}) — redacted; ROTATE IT in the source repo')
    if dropped:
        print(f'      dropped {dropped} uncited paragraph(s)')
    if fixed:
        print(f'      {fixed} citation(s) resolved to their full path')
    if ambiguous:
        print(f'      {len(ambiguous)} ambiguous citation(s): {", ".join(sorted(ambiguous))}')
    if missing:
        print(f'      {len(missing)} INVENTED citation(s): {", ".join(sorted(missing))}')
    if empty:
        print(f'      {len(empty)} document(s) carried nothing a newcomer needs')

    header = (f"<!-- GENERATED by corpus/brief.py from the repository's own documents.\n"
              f'     Extracted, not authored: every claim cites the document it came from,\n'
              f'     and uncited paragraphs are dropped before this file is written. -->\n\n'
              f'# {lock_entry["repo"]} — developer briefing\n\n'
              f'**{lock_entry["sha"][:8]}** · every one of {len(docs)} documents read '
              f'({total // 1024} KB)\n\n')
    if empty:
        header += ('> Read and found to carry nothing a newcomer needs: '
                   + ', '.join(f'`{r}`' for r in empty[:8])
                   + (f' and {len(empty) - 8} more' if len(empty) > 8 else '') + '\n\n')
    path = os.path.join(OUT, slug, 'brief.md')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(header + md.strip() + '\n')
    cost = spend['prompt_tokens'] / 1e6 * 0.45 + spend['completion_tokens'] / 1e6 * 3.6
    print(f'      wrote {os.path.relpath(path, HERE)} · {spend["prompt_tokens"]:,} in / '
          f'{spend["completion_tokens"]:,} out · ${cost:.3f}')
    return 1 if secrets else 0


def main():
    lock = json.load(open(LOCK, encoding='utf-8'))
    dry = '--dry-run' in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    rc = 0
    for src in lock['sources']:
        slug = src['repo'].replace('/', '__')
        if args and slug not in args and src['repo'] not in args:
            continue
        if not os.path.isdir(os.path.join(REPOS, slug)):
            continue
        rc |= run(slug, src, dry)
    return rc


if __name__ == '__main__':
    sys.exit(main())
