#!/usr/bin/env python3
"""Pull admin-queued repository requests into sources.json.

cookbook §9.8 (a queue nobody drains is a lie in the UI) · status: Adopting · purpose: Merges the admin's queued corpus requests into sources.json at build time

  ./corpus/requests.py           list the queue
  ./corpus/requests.py --merge   add queued repos to sources.json and clear the queue

The admin page queues repo requests in the app's Redis; this drains the queue into
sources.json, where the ordinary pipeline picks them up. Run it at the start of a
manifest build. The queue entry is removed only after the source entry is written, so
a crash between the two leaves the request queued rather than lost.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources.json')


def http_queue():
    """The job's path: drain the queue through the app's own admin API, which already
    enforces auth and validation. Needs COOKBOOK_HOST, COOKBOOK_ADMIN_USER and
    COOKBOOK_ADMIN_PASS in the environment. Returns (pending, remove_fn)."""
    import urllib.request, urllib.parse, http.cookiejar
    host = os.environ['COOKBOOK_HOST'].rstrip('/')
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    body = urllib.parse.urlencode({'username': os.environ['COOKBOOK_ADMIN_USER'],
                                   'password': os.environ['COOKBOOK_ADMIN_PASS']}).encode()
    try:
        op.open(urllib.request.Request(f'{host}/login', data=body), timeout=30)
    except Exception:
        pass   # login answers 302; the cookie is set either way or the next call 401s
    with op.open(f'{host}/api/corpus-requests', timeout=30) as r:
        pending = json.load(r).get('pending', [])

    def remove(repo):
        req = urllib.request.Request(f'{host}/api/corpus-requests/{repo}', method='DELETE')
        op.open(req, timeout=30)

    return pending, remove


def redis_cli(*args):
    url = subprocess.run(
        ['az', 'keyvault', 'secret', 'show', '--vault-name', 'kv-devtest',
         '--name', 'cookbook-redis-url', '--query', 'value', '-o', 'tsv'],
        capture_output=True, text=True).stdout.strip()
    if not url:
        sys.exit('cannot read cookbook-redis-url from Key Vault')
    import urllib.parse as u
    parts = u.urlparse(url)
    host, port, pw = parts.hostname, parts.port or 6380, parts.password
    r = subprocess.run(['redis-cli', '--tls', '-h', host, '-p', str(port), '-a', pw,
                        '--no-auth-warning', *args], capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if l.strip()]


def main():
    over_http = bool(os.environ.get('COOKBOOK_HOST'))
    if over_http:
        pending, remove = http_queue()
    else:
        pending = redis_cli('SMEMBERS', 'cb:corpus:requests')
        remove = lambda repo: remove(repo)
    if not pending:
        print('   queue empty')
        return 0
    for repo in pending:
        print(f'   queued: {repo}')
    if '--merge' not in sys.argv:
        print('   (re-run with --merge to add them to sources.json)')
        return 0
    # The pipeline clones with the workspace github-pat. A repo that credential cannot
    # read would fail at sync with a confusing error two steps later, so check here,
    # where the credential lives, and leave the request queued with a plain reason.
    pat = subprocess.run(
        ['az', 'keyvault', 'secret', 'show', '--vault-name', 'kv-devtest',
         '--name', 'github-pat', '--query', 'value', '-o', 'tsv'],
        capture_output=True, text=True).stdout.strip()

    def readable(repo):
        r = subprocess.run(
            ['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}',
             '-H', f'Authorization: Bearer {pat}',
             f'https://api.github.com/repos/{repo}'],
            capture_output=True, text=True)
        return r.stdout.strip() == '200'

    d = json.load(open(SRC, encoding='utf-8'))
    known = {s['repo'] for s in d['sources']}
    for repo in pending:
        if '/' not in repo or repo in known:
            print(f'   skip {repo} (malformed or already present)')
            remove(repo)
            continue
        if not readable(repo):
            print(f'   HOLD {repo}: not readable with the configured GitHub credential '
                  f'(private elsewhere, or a typo). Stays queued; fix access or remove '
                  f'it in /admin.')
            continue
        d['sources'].append({
            'repo': repo, 'ref': 'main',
            'include': ['CLAUDE.md', 'README.md', 'docs/*.md'],
            'why': 'Added from the admin queue. Set a real why at the next review.',
        })
        json.dump(d, open(SRC, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
        open(SRC, 'a', encoding='utf-8').write('\n')
        remove(repo)
        print(f'   merged {repo} into sources.json')
    print('   now run: sync.py, map.py, docs.py, brief.py, then deploy')
    return 0


if __name__ == '__main__':
    sys.exit(main())
