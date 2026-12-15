#!/usr/bin/env python3
"""Derive a repository map from the code. No model involved.

cookbook §2 (spend the model only where plain code cannot decide) · §9.8 (stamp what produced a result) · status: Adopting · purpose: Derives routes, tables, env vars and entrypoints from a checkout, deterministically

  ./corpus/map.py             write corpus/manifest/<repo>/map.md for every synced repo
  ./corpus/map.py --stdout    print one repo instead

Everything here is a FACT that can be re-derived and diffed. Nothing is inferred, and
nothing is written that a grep cannot confirm. That is the point: §7's research says
LLM-authored instruction files measurably hurt, and the way out is not a better prompt,
it is not asking a model for something plain code already knows.

The model's turn comes later, over the repo's own design docs, where the judgment was
written by a person and the job is extraction rather than authorship.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scrub import scrub
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPOS = os.path.join(HERE, 'repos')
OUT = os.path.join(HERE, 'manifest')   # the repo manifest: one folder per repo
LOCK = os.path.join(HERE, 'sources.lock.json')
SKIP = {'node_modules', '.next', 'dist', 'build', '.git', 'coverage', '.turbo'}

ROUTE = re.compile(r"""(?:app|router|server)\.(get|post|put|patch|delete|all)\(\s*['"`]([^'"`]+)""")
# A route written as `${P}/session` is not a path, it is a template. Printing it verbatim
# puts a variable name where a URL should be, and the whole value of this file is being
# unimpeachable about facts. Resolve the constant from the same file when it is a plain
# string literal; when it cannot be resolved, say so rather than guessing.
CONST = re.compile(r"""\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*['"]([^'"]+)['"]""")
TEMPLATE = re.compile(r'\$\{([A-Za-z_$][\w$]*)\}')


def resolve(path, consts):
    """Substitute ${NAME} from same-file string constants. Returns (path, resolved?)."""
    if '${' not in path:
        return path, True
    missing = [n for n in TEMPLATE.findall(path) if n not in consts]
    out = TEMPLATE.sub(lambda m: consts.get(m.group(1), m.group(0)), path)
    return out, not missing
NEXT_API = re.compile(r'app/api/(.+?)/route\.(ts|js)$')
TABLE = re.compile(r'create\s+table\s+(?:if\s+not\s+exists\s+)?["`]?([a-z0-9_]+)', re.I)
ENV = re.compile(r'process\.env\.([A-Z][A-Z0-9_]*)')
URL = re.compile(r'https?://([a-z0-9.-]+\.(?:io|com|net|dev|azurecontainerapps\.io))')


def walk(root, exts=None):
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for n in names:
            if exts and os.path.splitext(n)[1] not in exts:
                continue
            yield os.path.join(dirpath, n), os.path.relpath(os.path.join(dirpath, n), root)


def read(p, cap=400000):
    try:
        return open(p, encoding='utf-8', errors='ignore').read(cap)
    except OSError:
        return ''


def derive(root):
    code = {'.js', '.ts', '.tsx', '.jsx', '.mjs', '.cjs'}
    routes, tables, envs, hosts, files = [], [], Counter(), Counter(), 0
    next_pages = 0
    migrations, tests, docs = [], [], []
    for full, rel in walk(root):
        ext = os.path.splitext(rel)[1]
        if ext in code:
            files += 1
            body = read(full)
            consts = dict(CONST.findall(body))
            for verb, path in ROUTE.findall(body):
                path, ok = resolve(path, consts)
                routes.append((verb.upper(), path, rel, ok))
            if re.search(r'app/.+/page\.(tsx|jsx|js|ts)$', rel.replace(os.sep, '/')):
                next_pages += 1
            m = NEXT_API.search(rel.replace(os.sep, '/'))
            if m:
                routes.append(('*', '/api/' + m.group(1), rel, True))
            for e in ENV.findall(body):
                envs[e] += 1
            for h in URL.findall(body):
                hosts[h] += 1
            if re.search(r'\.(test|spec)\.[jt]sx?$', rel) or '__tests__' in rel:
                tests.append(rel)
        elif ext == '.sql':
            migrations.append(rel)
            tables += [t.lower() for t in TABLE.findall(read(full))]
        elif ext == '.md':
            docs.append((rel, os.path.getsize(full)))
    # Say what kind of thing this is, so the numbers read correctly. Three routes and 143
    # environment variables is not a broken service, it is a pipeline, and a map that does
    # not say so invites the reader to conclude the deriver failed.
    if next_pages:
        kind = 'a web application (Next.js)' + (f', with {len(routes)} API routes' if routes else '')
    elif len(routes) > 15:
        kind = 'an HTTP service'
    elif migrations and len(routes) <= 3:
        kind = 'a batch or pipeline codebase with a database and almost no HTTP surface'
    elif len(routes) <= 3 and len(envs) > 40:
        kind = 'a script or pipeline codebase: little HTTP surface, heavily configured'
    else:
        kind = 'a library or mixed codebase'
    return {'routes': routes, 'tables': sorted(set(tables)), 'envs': envs, 'hosts': hosts,
            'files': files, 'migrations': sorted(migrations), 'tests': tests, 'kind': kind,
            'docs': sorted(docs, key=lambda d: -d[1])}


def entrypoints(root):
    out = []
    pkg = os.path.join(root, 'package.json')
    if os.path.exists(pkg):
        try:
            j = json.loads(read(pkg))
        except ValueError:
            return out
        for k in ('main', 'module'):
            if j.get(k):
                out.append(f"{k}: {j[k]}")
        for k, v in (j.get('scripts') or {}).items():
            if k in ('start', 'dev', 'build', 'test', 'lint', 'migrate'):
                out.append(f"npm run {k}: {v}")
    for f in ('Dockerfile', 'deploy.sh', 'Makefile'):
        if os.path.exists(os.path.join(root, f)):
            out.append(f'{f}: present')
    return out


def render(repo, src, d):
    L = []
    a = L.append
    a(f'<!-- GENERATED by corpus/map.py. Do not edit: every line below is derived from')
    a(f'     the code and will be overwritten. The judgment half lives in the repo\'s own')
    a(f'     docs and in its CLAUDE.md. -->')
    a('')
    a(f'# {repo} — repository map')
    a('')
    a(f"**{src['sha'][:8]}** on `{src['ref']}` · derived {src['fetched_at']} · "
      f"{d['files']} source files")
    a('')
    a('Everything here is derived, not described: re-run `corpus/map.py` and diff it. '
      'Nothing in this file is a model\'s opinion.')
    a('')

    a(f'**Shape:** {d["kind"]}.')
    a('')

    ep = entrypoints(os.path.join(REPOS, repo.replace('/', '__')))
    if ep:
        a('## How to run it')
        a('')
        for e in ep:
            a(f'- `{e}`')
        a('')

    if d['routes']:
        a(f"## HTTP surface — {len(d['routes'])} routes")
        a('')
        groups, unresolved = {}, 0
        for verb, path, rel, ok in d['routes']:
            if not ok:
                unresolved += 1
            key = '/'.join(path.split('/')[:3]) or '/'
            groups.setdefault(key, []).append((verb, path, rel))
        for key in sorted(groups):
            rows = groups[key]
            a(f'**`{key}`** — {len(rows)} route{"s" if len(rows) > 1 else ""}, '
              f'e.g. `{rows[0][0]} {rows[0][1]}` in `{rows[0][2]}`')
        if unresolved:
            a('')
            a(f'> {unresolved} route path(s) are built from a variable this deriver could not '
              f'resolve, and are shown with the `${{...}}` left in. They are real routes at an '
              f'address it cannot state.')
        a('')

    if d['tables']:
        a(f"## Data — {len(d['tables'])} tables, {len(d['migrations'])} migrations")
        a('')
        a('  ' + ', '.join(f'`{t}`' for t in d['tables'][:24]))
        if len(d['tables']) > 24:
            a(f"  … and {len(d['tables']) - 24} more")
        if d['migrations']:
            a('')
            a(f"  Latest: `{d['migrations'][-1]}`")
        a('')

    if d['envs']:
        a(f'## Configuration — {len(d["envs"])} environment variables')
        a('')
        secretish = [e for e in d['envs'] if re.search(r'KEY|SECRET|TOKEN|PASSWORD|URL|CONN', e)]
        a(f"  Credentials or endpoints ({len(secretish)}): "
          + ', '.join(f'`{e}`' for e in sorted(secretish)[:12]))
        rest = [e for e in d['envs'] if e not in secretish]
        if rest:
            a('')
            a(f"  Other ({len(rest)}): " + ', '.join(f'`{e}`' for e in sorted(rest)[:12]))
        a('')

    if d['hosts']:
        a('## Talks to')
        a('')
        for h, n in d['hosts'].most_common(8):
            a(f'- `{h}` ({n} references)')
        a('')

    a('## Evidence available to a repo manifest')
    a('')
    a(f"- {len(d['docs'])} markdown files, {sum(s for _, s in d['docs']) // 1024} KB")
    for rel, size in d['docs'][:8]:
        a(f'  - `{rel}` ({size // 1024} KB)')
    a(f"- {len(d['tests'])} test files")
    if not d['docs']:
        a('- **No markdown in this repository.** A brief for it can only be derived from '
          'code, commit messages and pull requests, and must say so.')
    a('')
    return '\n'.join(L) + '\n'


def main():
    problems = False
    man = json.load(open(LOCK, encoding='utf-8'))
    for src in man['sources']:
        slug = src['repo'].replace('/', '__')
        root = os.path.join(REPOS, slug)
        if not os.path.isdir(root):
            print(f"   SKIP {src['repo']} — no checkout, run ./corpus/sync.py")
            continue
        d = derive(root)
        text = render(src['repo'], src, d)
        # Fail closed. This artifact is derived from someone else's repository and a
        # repository can carry a credential its author never meant to publish.
        text, found = scrub(text)
        if found:
            for kind, sample in found:
                print(f'   SECRET  {src["repo"]}: {kind} ({sample}) — redacted here, '
                      f'but ROTATE IT in the source repository')
            problems = True
        if '--stdout' in sys.argv:
            print(text)
            return 1 if problems else 0
        path = os.path.join(OUT, slug, 'map.md')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(text)
        print(f"   ok   {src['repo']:<42} {len(d['routes']):>4} routes  "
              f"{len(d['tables']):>3} tables  {len(d['envs']):>3} env  {len(d['docs']):>3} docs")
    return 0


if __name__ == '__main__':
    sys.exit(main())
