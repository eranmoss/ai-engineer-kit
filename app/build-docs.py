#!/usr/bin/env python3
"""Put the owner's own Markdown pages in the app, beside the cookbook.

cookbook §9.8 (a page is built from its source, never by hand) · status: Adopting · purpose: Renders the guide, HOW-I-WORK.md and SUGGESTIONS.md as documents of the app, with comments and questions

The cookbook keeps a hand-written page.html. These pages do not: the Markdown is the only
source, rendered here in the cookbook's own styles, then passed to build-page.py like any
other document set. Adding a page is one line in PAGES. A folder is one page: its README.md,
then every NN-name.md in order, each a chapter.

Needs markdown-it-py (pip install markdown-it-py).
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
PAGES = [   # set name, source file, words above the title
    ('guide', 'guide', 'AI Engineer Workbook'),
    ('how-i-work', 'HOW-I-WORK.md', 'AI Engineer Workbook'),
    ('suggestions', 'SUGGESTIONS.md', 'AI Engineer Workbook'),
]
# Where a link between the Markdown files goes once they are pages.
ROUTES = {name: f'/d/{s}' for s, name, _ in PAGES}
ROUTES['guide/README.md'] = '/d/guide'
ROUTES['document/00-ai-native-engineering-cookbook.md'] = '/?cookbook'

try:
    from markdown_it import MarkdownIt
except ImportError:
    sys.exit('build-docs.py needs markdown-it-py: pip install markdown-it-py')


def anchor(text):
    """GitHub's rule, so a #link works in the repo and in the app alike."""
    return re.sub(r'[^\w\- ]', '', text.lower()).strip().replace(' ', '-')


def render(md_text, chapter=None):
    """(title, intro html, body html, [(id, text)] for the side menu)

    As a chapter, its headings go one level down and their ids start with the chapter's name,
    not its number: comments hang on those ids and must survive a new chapter being put before it.
    """
    md = MarkdownIt('commonmark', {'html': False}).enable('table')
    tokens = md.parse(md_text)
    title, nav, seen = '', [], {}
    for i, t in enumerate(tokens):
        if chapter and t.type in ('heading_open', 'heading_close'):
            if t.type == 'heading_open':
                text = ''.join(c.content for c in tokens[i + 1].children if c.type in ('text', 'code_inline'))
                if t.tag == 'h1':
                    title = text
                    nav.append((chapter, text))
                t.attrSet('id', chapter if t.tag == 'h1' else f'{chapter}--{anchor(text)}')
                if t.attrGet('id') in seen:
                    sys.exit(f'chapter {chapter} has two headings called "{text}"')
                seen[t.attrGet('id')] = 1
            t.tag = f'h{int(t.tag[1]) + 1}'
        elif t.type == 'heading_open':
            text = ''.join(c.content for c in tokens[i + 1].children if c.type in ('text', 'code_inline'))
            if t.tag == 'h1' and not title:
                title = text
                continue
            a = anchor(text)
            seen[a] = seen.get(a, 0) + 1
            t.attrSet('id', a if seen[a] == 1 else f'{a}-{seen[a] - 1}')
            if t.tag == 'h2':
                nav.append((t.attrGet('id'), text))
        for c in t.children or []:
            if c.type == 'link_open':
                href, _, frag = (c.attrGet('href') or '').partition('#')
                part = re.fullmatch(r'\d+-([\w-]+)\.md', href)
                if part:
                    c.attrSet('href', f'#{part[1]}--{frag}' if frag else f'#{part[1]}')
                if chapter and not href and frag:
                    c.attrSet('href', f'#{chapter}--{frag}')
                if href in ROUTES:
                    c.attrSet('href', ROUTES[href] + (f'#{frag}' if frag else ''))
    if not title:
        sys.exit('a page needs one "# title"')
    body = md.renderer.render(tokens, md.options, {})
    if chapter:
        return title, '', tick(body), nav
    body = re.sub(r'^\s*<h1>.*?</h1>\s*', '', body, count=1, flags=re.S)
    body = tick(body)
    first = re.search(r'(<hr />\s*)?<h2', body)
    if not first:
        return title, body, '', nav
    return title, body[:first.start()], body[first.start():].replace('<hr />', '', 1) if body[first.start():].startswith('<hr') else body[first.start():], nav


def tick(body):
    """Task lists: the boxes are for reading, not for clicking."""
    return body.replace('<li>[ ] ', '<li class="task">&#9744; ').replace('<li>[x] ', '<li class="task done">&#9745; ')


def render_folder(folder):
    title, intro, body, nav = render(open(os.path.join(folder, 'README.md'), encoding='utf-8').read())
    for name in sorted(os.listdir(folder)):
        part = re.fullmatch(r'\d+-([\w-]+)\.md', name)
        if part:
            _, _, b, n = render(open(os.path.join(folder, name), encoding='utf-8').read(), chapter=part[1])
            body, nav = body + b, nav + n
    return title, intro, body, nav


def page(title, eyebrow, intro, body, nav, styles):
    links = ''.join(f'<a href="#{i}" class="nav-link" data-target="{i}"><span class="nav-label">'
                    f'{html.escape(re.sub(r"^([0-9]+)[.] ", r"\1 · ", t))}</span></a>' for i, t in nav)
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n{styles}\n'
            f'<style>.doc-header h1{{max-width:none}} main .intro{{margin-bottom:34px}} main .intro p:first-child{{margin-top:0}}</style>\n'
            f'</head>\n<body>\n<header class="doc-header"><div class="inner"><p class="eyebrow">{html.escape(eyebrow)}</p>'
            f'<h1>{html.escape(title)}</h1></div></header>\n<div class="wrap">\n<aside><details open><summary>Contents</summary>'
            f'<nav>{links}</nav></details></aside>\n<main>\n<div class="intro">{intro}</div>\n{body}\n</main>\n</div>\n</body>\n</html>\n')


def main():
    cookbook = open(os.path.join(KIT, 'document', 'page.html'), encoding='utf-8').read()
    styles = '\n'.join(re.findall(r'<style>.*?</style>', cookbook.split('</head>')[0], re.S))
    for name, source, eyebrow in PAGES:
        src = os.path.join(KIT, source)
        work = tempfile.mkdtemp(prefix='workbook-page-')
        try:
            folder = os.path.isdir(src)
            title, intro, body, nav = render_folder(src) if folder else render(open(src, encoding='utf-8').read())
            if not nav:
                sys.exit(f'{source} needs at least one section')
            with open(os.path.join(work, 'page.html'), 'w', encoding='utf-8') as fh:
                fh.write(page(title, eyebrow, intro, body, nav, styles))
            if folder:   # the whole folder as one Markdown file: what the question box reads
                parts = ['README.md'] + sorted(n for n in os.listdir(src) if re.match(r'\d+-.*\.md$', n))
                with open(os.path.join(work, f'{name}.md'), 'w', encoding='utf-8') as fh:
                    fh.write('\n\n'.join(open(os.path.join(src, n), encoding='utf-8').read() for n in parts))
            else:
                shutil.copyfile(src, os.path.join(work, source))
            subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, 'build-page.py')], check=True, stdout=subprocess.DEVNULL,
                           env={**os.environ, 'DOC_SET': name, 'DOC_DIR': work, 'COOKBOOK_SOURCE': os.path.join(work, 'page.html')})
            print(f'built page /d/{name} from {source} ({len(nav)} sections)')
        finally:
            assert work.startswith(tempfile.gettempdir() + os.sep), f'refusing to delete outside the temp dir: {work}'
            shutil.rmtree(work)


if __name__ == '__main__':
    main()
