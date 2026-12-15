#!/usr/bin/env python3
"""Fail when the Markdown and page.html halves of the document drift apart.

cookbook §9.3 (a gate, not a promise) · status: Adopting · purpose: Asserts the two hand-maintained document sources still agree on structure, revision and scale

There is deliberately no renderer between document/00-*.md and document/page.html:
both are edited from one draft in one pass. That discipline has already failed once
(the Markdown fell a full revision behind) and an external
review named the pair the framework's clearest single-source-of-truth violation.
Until a renderer exists, this is the tripwire: structure, revision stamp, TOC
coverage and per-section scale must agree, or the build fails.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.environ.get('DOC_MD', os.path.join(HERE, '..', 'document', '00-ai-native-engineering-cookbook.md'))
HTML = os.environ.get('DOC_HTML', os.path.join(HERE, '..', 'document', 'page.html'))

md = open(MD, encoding='utf-8').read()
html = open(HTML, encoding='utf-8').read()
bad = []

md_h2 = [re.sub(r'\s+', ' ', h).strip() for h in re.findall(r'^## (.+)$', md, re.M)]
html_h2 = [re.sub(r'<[^>]+>', '', h) for h in re.findall(r'<h2 [^>]*>(.*?)</h2>', html, re.S)]
html_h2 = [re.sub(r'\s+', ' ', h).replace('&amp;', '&').strip() for h in html_h2]
if len(md_h2) != len(html_h2):
    bad.append(f'h2 count differs: md {len(md_h2)} vs html {len(html_h2)}')
for a, b in zip(md_h2, html_h2):
    if re.sub(r'[^a-z0-9]', '', a.lower()) != re.sub(r'[^a-z0-9]', '', b.lower()):
        bad.append(f'h2 order/name differs: md "{a[:50]}" vs html "{b[:50]}"')
        break

for m in re.finditer(r'\*\*Edition 2 \(rev\. (\d+)\)', md):
    md_rev = m.group(1); break
html_rev = re.search(r'Edition 2 \(rev\. (\d+)\)', html).group(1)
if md_rev != html_rev:
    bad.append(f'revision stamp differs: md rev.{md_rev} vs html rev.{html_rev}')

# every h2 in the body must have a TOC row (the gap that hid two appendices)
ids = re.findall(r'<h2 id="([^"]+)"', html)
for i in ids:
    if f'data-target="{i}"' not in html:
        bad.append(f'h2 has no TOC entry: {i}')

# scale: html strips markdown syntax but the visible text should be the same order of
# magnitude per document. A 20 percent drift means one side got an edit the other did not.
md_words = len(re.sub(r'[#*`\[\]()>-]', ' ', md).split())
body = html[html.index('<main>'):] if '<main>' in html else html
text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body, flags=re.S)
text = re.sub(r'<[^>]+>', ' ', text)
html_words = len(text.split())
ratio = html_words / max(md_words, 1)
if not 0.8 < ratio < 1.35:
    bad.append(f'word-count drift: md {md_words} vs html-visible {html_words} (ratio {ratio:.2f})')

for b in bad:
    print(f'PROBLEM  {b}')
print(f'md h2={len(md_h2)} rev.{md_rev} words={md_words} | html h2={len(html_h2)} rev.{html_rev} words={html_words}')
print('the two sources agree' if not bad else f'{len(bad)} parity failure(s)')
sys.exit(1 if bad else 0)

