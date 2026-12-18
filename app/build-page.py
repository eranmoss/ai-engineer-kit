#!/usr/bin/env python3
"""Build public/index.html: a document set's page + the review-comment layer.

A document set is a folder under documents/ holding page.html (the self-contained
rendered document — static Gantt SVG, inlined diagrams and images) plus the
Markdown sources that produced it. Pick one with DOC_SET (default: cookbook);
COOKBOOK_SOURCE still overrides the page path for an out-of-tree build.
Re-run this after every document revision, then redeploy.
"""
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
# FORK NOTE. The host this came from served many document sets out of its own repo and
# read the kit across a repo boundary. Here both are local and there is one document, so
# the indirection that made that work is gone: no DOC_DIR checkout, no publish pins, no
# ../ai-engineer-kit. The document and the artifacts that implement it are siblings.
DOC_SET = os.environ.get('DOC_SET', 'cookbook')
DOC_DIR = os.environ.get('DOC_DIR') or os.path.join(KIT, 'document')
SRC = os.environ.get('COOKBOOK_SOURCE', os.path.join(DOC_DIR, 'page.html'))
DEFAULT_SET = os.environ.get('DEFAULT_DOC_SET', 'cookbook')
if DOC_SET == DEFAULT_SET:
    OUT = os.path.join(HERE, 'public', 'index.html')
    DEST_MD = os.path.join(HERE, 'source')
else:
    OUT = os.path.join(HERE, 'public', f'doc-{DOC_SET}.html')
    DEST_MD = os.path.join(HERE, 'source', DOC_SET)

if not os.path.exists(SRC):
    sys.exit(f'source page not found: {SRC}')

content = open(SRC, encoding='utf-8').read()

# --- title out of the body (the artifact runtime used to hoist it) ---------
title = 'The AI-Native Engineering Cookbook'   # fallback only; page.html carries its own
m = re.search(r'<title>(.*?)</title>', content, re.DOTALL)
if m:
    title = m.group(1).strip()
    content = content.replace(m.group(0), '', 1)

# --- kit artifacts: the doctrine's runnable half ---------------------------
# The cookbook decides, the kit implements. The binding is DERIVED, never written:
# every artifact declares its own section in its header, the kit's build-manifest.py
# collects those, and we render a panel under the matching heading. Nobody maintains
# a link table, so the link cannot silently rot — which is the failure mode this
# whole arrangement exists to avoid.
# No kit checked out = no panels, build otherwise unaffected.
KIT_DIR = os.environ.get('KIT_DIR', KIT)   # fork: the kit IS this repo now
KIT_NAME = os.path.basename(os.path.abspath(KIT_DIR))
kit_sections = {}
_manifest = os.path.join(KIT_DIR, 'manifest.json')
if os.path.exists(_manifest):
    try:
        with open(_manifest, encoding='utf-8') as fh:
            _m = json.load(fh)
        # the kit binds to one document; other sets ignore it rather than
        # reporting every section as missing
        if _m.get('doc', DOC_SET) == DOC_SET:
            kit_sections = _m.get('sections', {})
    except (ValueError, OSError) as err:
        print(f'  !! kit manifest unreadable, panels skipped: {err}')

# Which state of the kit produced this page. publish.json pins the DOCUMENT half; the
# kit half has no pin and is always whoever's working tree ran the deploy, so without
# this the page cannot answer "which implementation is this". A dirty tree is stamped
# as dirty rather than hidden: an unreproducible page that says so is honest, one that
# looks clean is the /version endpoint that lied.
def _kit_rev():
    def git(*a):
        return subprocess.run(('git', '-C', KIT_DIR) + a, capture_output=True,
                              text=True, timeout=10).stdout.strip()
    try:
        sha = git('rev-parse', '--short', 'HEAD')
        if not sha:
            return ''
        return sha + (' + uncommitted' if git('status', '--porcelain') else '')
    except (OSError, subprocess.SubprocessError):
        return ''


KIT_REV = _kit_rev() if kit_sections else ''

# A heading earns a panel when its text names a section the kit implements:
#   "Section 7 — ..."        -> "7"
#   "9.6 Golden rulings ..." -> "9.6"
SEC_H2 = re.compile(r'^\s*Section\s+(\d+)\b')
SEC_H3 = re.compile(r'^\s*(\d+\.\d+)\b')
kit_hits = []


def kit_panel(inner):
    """Panel listing the artifacts that implement the section this heading names."""
    if not kit_sections:
        return ''
    text = html.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
    m = SEC_H2.match(text) or SEC_H3.match(text)
    if not m:
        return ''
    items = kit_sections.get(m.group(1))
    if not items:
        return ''
    kit_hits.append(m.group(1))
    rows = []
    for a in items:
        badge = 'adopting' if a.get('status', '').lower() == 'adopting' else 'researching'
        # Embed the artifact itself. A panel that only names files is a table of
        # contents; the point is to read and take the file without leaving the
        # doctrine that justifies it. 27KB total across the kit — free at this page size.
        src, note = '', ''
        full = os.path.join(KIT_DIR, a['path'])
        try:
            if os.path.getsize(full) <= 40000:
                src = open(full, encoding='utf-8').read()
            else:
                note = 'too large to inline — open it in the kit'
        except OSError:
            note = 'not found in the kit checkout'
        body = (f'<pre class="kit-src" hidden><code>{html.escape(src)}</code></pre>'
                if src else f'<div class="kit-src kit-missing" hidden>{html.escape(note)}</div>')
        rows.append(
            '<li class="kit-row">'
            '<button type="button" class="kit-open" aria-expanded="false">'
            '<span class="kit-caret">&#9656;</span><code class="kit-path">{}</code></button>'
            '<span class="kit-badge kit-{}">{}</span>'
            '<span class="kit-purpose">{}</span>'
            '<button type="button" class="kit-copy"{}>copy</button>'
            '{}</li>'.format(
                html.escape(a['path']), badge,
                html.escape(a.get('status', '')), html.escape(a.get('purpose', '')),
                '' if src else ' disabled', body))
    # A div, not an <aside>: host stylesheets style bare `aside` for their own
    # sidebars (the cookbook's is position:sticky, height:100vh), and the panel
    # inherited it and covered the prose. Never borrow a semantic tag the page
    # already claims.
    rev = (' <span class="kit-rev">@ {}</span>'.format(html.escape(KIT_REV))
           if KIT_REV else '')
    return ('<div class="kit-panel" role="complementary" aria-label="Artifacts implementing this section">'
            '<div class="kit-head">Artifacts &middot; <code>{}</code>{}</div>'
            '<ul>{}</ul></div>'.format(html.escape(KIT_NAME), rev, ''.join(rows)))


# --- give every heading a stable id + a comment anchor ---------------------
used = set()


def slug(text, tag, n):
    base = re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', text).lower()).strip('-')[:60]
    base = base or f'{tag}-{n}'
    candidate = base
    i = 2
    while candidate in used:
        candidate = f'{base}-{i}'
        i += 1
    used.add(candidate)
    return candidate


count = [0]


def tag_heading(match):
    count[0] += 1
    tag, attrs, inner = match.group(1), match.group(2), match.group(3)
    id_match = re.search(r'id="([^"]+)"', attrs)
    if id_match:
        sid = id_match.group(1)
        used.add(sid)
    else:
        sid = slug(inner, tag, count[0])
        attrs = f'{attrs} id="{sid}"'
    return f'<{tag}{attrs}>{inner}</{tag}>{kit_panel(inner)}'


content = re.sub(r'<(h[234])([^>]*)>(.*?)</\1>', tag_heading, content, flags=re.DOTALL)

# The heading index, for /api/ask. The bot must cite headings by id, and the only place
# those ids are decided is right here, in tag_heading. Deriving them a second time in the
# server would be two implementations of one rule, drifting from the day they were written.
# So the build, which knows, writes them down.
INDEX = os.path.join(DEST_MD, 'headings.json')
_index = [{'id': i, 'text': re.sub(r'<[^>]+>', '', t).strip()}
          for i, t in re.findall(r'<h[234][^>]*id="([^"]+)"[^>]*>(.*?)</h[234]>', content, re.DOTALL)]
os.makedirs(DEST_MD, exist_ok=True)
with open(INDEX, 'w', encoding='utf-8') as fh:
    json.dump(_index, fh, indent=1, ensure_ascii=False)
print(f'  wrote {len(_index)} headings to {os.path.relpath(INDEX, HERE)}')

COMMENT_CSS = """
<style id="cb-brand-css">
  .brand-logo { display: block; height: 64px; width: auto; border-radius: 8px;
    background: #f7f9fa; padding: 9px 14px; }
  .masthead .brand-logo { margin-bottom: 26px; height: 84px; }
  .brand-mark { margin-bottom: 18px; }
  .brand-mark .brand-logo { height: 46px; padding: 7px 10px; }
  @media (max-width: 900px) { .masthead .brand-logo { height: 60px; } }
  @media print {
    .brand-mark { display: none; }
    .masthead .brand-logo { height: 70px; padding: 0; background: none; margin-bottom: 18px; }
  }
</style>
<style id="cb-kit-css">
  /* Artifacts panel — the runnable half of a section, injected at build time from
     the kit's derived manifest. Quiet by default: it should read as a footnote to
     the doctrine, never compete with it. */
  .kit-panel { position: static; display: block; float: none; clear: both;
    height: auto; max-height: none; overflow: visible; width: auto;
    margin: 10px 0 22px; padding: 10px 14px; border-radius: 8px;
    border: 1px solid var(--line, #d5dde2); border-left: 3px solid var(--accent, #0F6E66);
    background: var(--card, rgba(127,127,127,.05));
    font-family: var(--sans, system-ui); font-size: 13.5px; }
  .kit-head { font-size: 11px; letter-spacing: .12em; text-transform: uppercase;
    color: var(--muted, #5b6d78); margin-bottom: 7px; }
  .kit-head code { font-size: 11px; text-transform: none; letter-spacing: 0; }
  .kit-rev { font-family: var(--mono, ui-monospace, monospace); font-size: 11px;
    text-transform: none; letter-spacing: 0; opacity: .75; }
  .kit-panel ul { list-style: none; margin: 0; padding: 0; }
  .kit-panel li { display: flex; align-items: baseline; gap: 9px; flex-wrap: wrap;
    padding: 3px 0; }
  .kit-path { font-family: var(--mono, ui-monospace, monospace); font-size: 12.5px; }
  .kit-purpose { color: var(--muted, #5b6d78); flex: 1 1 260px; }
  .kit-badge { font-size: 10.5px; font-weight: 700; letter-spacing: .05em;
    text-transform: uppercase; padding: 1px 7px; border-radius: 999px; white-space: nowrap; }
  .kit-adopting { color: #1B7F4B; background: #E6F3EC; }
  .kit-researching { color: #93611A; background: #FBEFD6; }
  .kit-row { flex-wrap: wrap; }
  .kit-open { display: inline-flex; align-items: baseline; gap: 6px; border: 0;
    background: none; padding: 0; cursor: pointer; font: inherit; color: inherit; }
  .kit-open:hover .kit-path { text-decoration: underline; }
  .kit-caret { font-size: 9px; color: var(--muted, #5b6d78); transition: transform .12s; }
  .kit-open[aria-expanded="true"] .kit-caret { transform: rotate(90deg); }
  .kit-copy { border: 1px solid var(--line, #d5dde2); background: transparent;
    color: var(--muted, #5b6d78); border-radius: 999px; font: 11px/1 var(--sans, system-ui);
    padding: 3px 9px; cursor: pointer; opacity: .5; transition: opacity .15s; }
  .kit-row:hover .kit-copy, .kit-copy:focus { opacity: 1; }
  .kit-copy:disabled { cursor: default; opacity: .25; }
  .kit-copy.done { color: #1B7F4B; border-color: #1B7F4B; opacity: 1; }
  /* white ground and full-strength ink: the panel is muted on purpose, but the file
     itself has to be as readable as the document's own code blocks */
  .kit-src { flex-basis: 100%; margin: 8px 0 4px; padding: 12px 14px; max-height: 420px;
    overflow: auto; background: #fff; color: var(--ink, #1B2530);
    border: 1px solid var(--line, #d5dde2);
    border-radius: 6px; font-family: var(--mono, ui-monospace, monospace); font-size: 12px;
    line-height: 1.55; white-space: pre; tab-size: 2; }
  .kit-src code { font: inherit; background: none; padding: 0; color: inherit; }
  .kit-missing { font-family: var(--sans, system-ui); color: var(--muted, #5b6d78);
    white-space: normal; }
  /* --- ask ------------------------------------------------------------------ */
  .cbar .askbtn { display: inline-flex; align-items: center; padding: 2px 6px; }
  .askicon { width: 22px; height: 22px; display: block; }
  .cbar .askbtn:hover .askicon { opacity: .75; }
  .askpanel { position: fixed; right: 14px; bottom: 58px; width: min(440px, calc(100vw - 28px));
    max-height: min(70vh, 640px); overflow: auto; z-index: 60;
    background: var(--card, #fff); color: inherit;
    border: 1px solid var(--rule, #d8dee2); border-radius: 12px;
    box-shadow: 0 12px 40px rgba(0,0,0,.18); padding: 14px 15px 15px; }
  .askscope { width: 100%; box-sizing: border-box; margin-bottom: 8px; font: inherit;
    font-size: 12.5px; padding: 5px 7px; border: 1px solid var(--rule, #d8dee2);
    border-radius: 8px; background: transparent; color: inherit; }
  .askhead { font-size: 11px; letter-spacing: .12em; text-transform: uppercase;
    color: var(--muted, #5b6d78); margin-bottom: 10px; }
  .askclose { float: right; border: 0; background: none; cursor: pointer; font-size: 17px;
    line-height: 1; color: var(--muted, #5b6d78); padding: 0 2px; }
  .askpanel textarea { width: 100%; box-sizing: border-box; font: inherit; font-size: 14px;
    padding: 8px 9px; border: 1px solid var(--rule, #d8dee2); border-radius: 8px;
    resize: vertical; background: transparent; color: inherit; }
  .asksend { margin-top: 8px; padding: 6px 14px; border-radius: 8px; cursor: pointer;
    border: 1px solid var(--rule, #d8dee2); background: var(--accent, #14505f); color: #fff;
    font: inherit; font-size: 13px; }
  .askout { margin-top: 12px; max-height: 42vh; overflow-y: auto; }
  .askq { margin: 12px 0 6px; padding: 6px 10px; border-left: 3px solid var(--accent, #14505f);
    font-size: 13.5px; font-weight: 600; }
  .askq:first-child { margin-top: 0; }
  .askans { margin-bottom: 4px; }
  .askclear { margin-top: 9px; border: 0; background: none; cursor: pointer; font: inherit;
    font-size: 12px; color: var(--muted, #5b6d78); text-decoration: underline; padding: 0; }
  .askhint { margin: 0; font-size: 12.5px; color: var(--muted, #5b6d78); }
  .askans { font-size: 14.5px; line-height: 1.55; white-space: pre-wrap; }
  .askcites a { color: var(--accent-deep, #0A5453); }
  .askcites { margin-top: 10px; padding-top: 9px; border-top: 1px solid var(--rule, #d8dee2);
    font-size: 12.5px; color: var(--muted, #5b6d78); display: flex; flex-wrap: wrap; gap: 4px 10px; }
  .askcl { text-transform: uppercase; letter-spacing: .1em; font-size: 10.5px; }
  @media print { .askpanel { display: none; } }
  /* --- mobile: wide content scrolls in its own box, the page never sideways ------ */
  /* The auditor found horizontal overflow on phones: tables and pre blocks had no
     scroll container of their own, so they stretched the page. Injected here rather
     than in the source page.html so every set built by this host gets it. */
  main { overflow-wrap: break-word; }
  main table { display: block; max-width: 100%; overflow-x: auto;
    -webkit-overflow-scrolling: touch; }
  main pre { max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  main img, main svg { max-width: 100%; height: auto; }
  main p code, main li code { overflow-wrap: anywhere; }
  .kit-src { max-width: 100%; overflow-x: auto; }
  @media print { .kit-panel { break-inside: avoid; } .kit-src { display: none; } }
</style>
<style id="cb-comment-css">
  .cbtn { margin-left: 10px; vertical-align: middle; border: 1px solid var(--line, #d5dde2);
    background: var(--card, #fff); color: #14505f; border-radius: 999px;
    /* Was opacity .45 on the muted grey with a hairline border: the owner could barely
       see them (2026-08-24). Solid dark border, full opacity, a size up. */
    font: 14px/1 var(--sans, system-ui); padding: 3px 9px; cursor: pointer; opacity: .95;
    border: 1.5px solid #14505f;
    transition: opacity .15s, border-color .15s; }
  h2:hover .cbtn, h3:hover .cbtn, h4:hover .cbtn, .cbtn:hover, .cbtn.has { opacity: 1; }
  .cbtn.has { border-color: var(--accent, #0F6E66); color: var(--accent, #0F6E66); font-weight: 700; }
  .cbtn-n:not(:empty) { margin-left: 5px; }
  .cthread { margin: 12px 0 22px; padding: 14px 16px; border: 1px solid var(--line, #d5dde2);
    border-left: 3px solid var(--accent, #0F6E66); border-radius: 8px;
    background: var(--card, rgba(127,127,127,.05)); font-family: var(--sans, system-ui); }
  .cthread[hidden] { display: none; }
  .citem { padding: 9px 0; border-bottom: 1px solid var(--line, #d5dde2); }
  .citem:last-of-type { border-bottom: 0; }
  .cmeta { font-size: 12px; color: var(--muted, #5b6d78); margin-bottom: 3px; }
  .cmeta b { color: var(--fg, inherit); font-weight: 650; }
  .ctext { font-size: 14px; line-height: 1.55; white-space: pre-wrap; }
  .cdel { float: right; border: 0; background: none; color: var(--muted, #5b6d78);
    cursor: pointer; font-size: 12px; }
  .cdel:hover { color: #c0392b; }
  .cform { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }
  .cform textarea { width: 100%; box-sizing: border-box; min-height: 68px; resize: vertical;
    padding: 9px 11px; font: 14px/1.5 var(--sans, system-ui); border-radius: 7px;
    border: 1px solid var(--line, #d5dde2); background: var(--bg, transparent); color: inherit; }
  .cform .row { display: flex; gap: 10px; align-items: center; justify-content: flex-end; }
  .cform button { border: 0; border-radius: 7px; background: var(--accent, #0F6E66); color: #fff;
    font: 600 13px var(--sans, system-ui); padding: 8px 16px; cursor: pointer; }
  .cform button[disabled] { opacity: .5; cursor: default; }
  .cnote { font-size: 12px; color: var(--muted, #5b6d78); margin-right: auto; }
  .cbar { position: fixed; right: 18px; bottom: 18px; z-index: 90; display: flex; gap: 8px;
    align-items: center; font: 12.5px var(--sans, system-ui); background: var(--card, #fff);
    border: 1px solid var(--line, #d5dde2); border-radius: 999px; padding: 7px 14px;
    box-shadow: 0 3px 14px rgba(10,30,40,.14); }
  .cbar a, .cbar button { color: var(--accent, #0F6E66); text-decoration: none; border: 0;
    background: none; cursor: pointer; font: inherit; }
  .cbar span.who { color: var(--muted, #5b6d78); }
  @media (max-width: 600px) { .cbar { max-width: calc(100vw - 36px); box-sizing: border-box; white-space: nowrap; }
    .cbar span.who { display: none; } }
  @media print {
    .cbtn, .cbar, .vpanel, nav.side, .side, .cform, .cdel { display: none !important; }
    .cthread { display: block !important; page-break-inside: avoid; border-left-width: 2px; }
    .cthread[hidden] { display: none !important; }
    body { background: #fff !important; color: #111 !important; }
    .layout, main { display: block !important; margin: 0 !important; padding: 0 !important;
      max-width: none !important; width: auto !important; }
    main { font-size: 10.5pt; }
    h2 { page-break-before: always; break-before: page; }
    h2:first-of-type { page-break-before: avoid; break-before: auto; }
    h2, h3, h4 { page-break-after: avoid; break-after: avoid-page; }
    table, .table-wrap, .reqs li, .tc, .story, figure, .arch-wrap, .mermaid-wrap {
      page-break-inside: avoid; break-inside: avoid; }
    .table-wrap { overflow: visible !important; }
    table { width: 100% !important; font-size: 9pt; }
    a { color: inherit; text-decoration: none; }
    .arch-wrap, .mermaid-wrap { border: 1px solid #ccc; }
    .arch-frame { transform: none !important; width: 100% !important; height: 460px !important;
      position: static !important; }
    .arch-wrap::after { content: none; }
    @page { size: A4; margin: 14mm 12mm; }
  }

  body.editing .cbtn, body.editing .cthread { display: none; }
  body.editing main { outline: 2px dashed var(--accent, #0F6E66); outline-offset: 14px; }
  body.editing [contenteditable="true"]:focus { outline: none; }
  .cbar .state { color: var(--muted, #5b6d78); }
  .cbar .state.live { color: var(--accent, #0F6E66); font-weight: 650; }
  .vpanel { position: fixed; right: 18px; bottom: 62px; z-index: 91; width: min(340px, 88vw);
    max-height: 52vh; overflow: auto; background: var(--card, #fff); border: 1px solid var(--line, #d5dde2);
    border-radius: 10px; padding: 12px 14px; box-shadow: 0 6px 22px rgba(10,30,40,.18);
    font: 13px var(--sans, system-ui); }
  .vpanel[hidden] { display: none; }
  .vpanel h4 { margin: 0 0 8px; font-size: 12px; text-transform: uppercase; letter-spacing: .08em;
    color: var(--muted, #5b6d78); }
  .vrow { display: flex; justify-content: space-between; gap: 10px; align-items: center;
    padding: 6px 0; border-bottom: 1px solid var(--line, #d5dde2); }
  .vrow:last-child { border-bottom: 0; }
  .vrow button { border: 0; background: none; color: var(--accent, #0F6E66); cursor: pointer;
    font: 600 12px var(--sans, system-ui); }
  .vrow span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .vhead { margin: 12px 0 2px; font: 700 12px var(--sans, system-ui); color: var(--fg, inherit); }
  .vhead:first-of-type { margin-top: 4px; }
  .cbar .clink { text-decoration: underline; text-underline-offset: 3px; }
  textarea.cedit { width: 100%; box-sizing: border-box; min-height: 62px; margin: 4px 0 6px;
    padding: 8px 10px; font: 14px/1.5 var(--sans, system-ui); border-radius: 7px;
    border: 1px solid var(--line, #d5dde2); background: var(--bg, transparent); color: inherit; }
</style>
"""

COMMENT_JS = """
<script id="cb-doc-js">
(function () {
  'use strict';
  var me = null, isAdmin = false, store = {}, docCount = 1;
  // A share link serves the same page with no session behind it. Nothing that needs
  // authentication may render, or the reader gets buttons that 401.
  var PUBLIC = !!window.__COOKBOOK_PUBLIC__;
  // Every document is served by the same app: the default set at /, the others under
  // /d/<set>. BASE keeps this page's calls on its own document.
  var BASE = window.__COOKBOOK_BASE__ || '';
  var main = document.querySelector('main');
  var countEl = null, panel = null;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;   // textContent only: never innerHTML for user data
    return n;
  }
  function when(iso) { try { return new Date(iso).toLocaleString(); } catch (e) { return iso; } }
  async function api(url, opts) {
    var res = await fetch(BASE + url, Object.assign({ headers: { 'Content-Type': 'application/json' } }, opts));
    if (res.status === 401) { location.href = '/login'; throw new Error('signed out'); }
    var body = null;
    try { body = await res.json(); } catch (e) {}
    if (!res.ok) { var err = new Error('request failed'); err.body = body; err.status = res.status; throw err; }
    return body;
  }

  // ---------------------------------------------------------------- headings
  function slugify(t) {
    return (t || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  }
  function headings() { return Array.prototype.slice.call(main.querySelectorAll('h2,h3,h4')); }
  function ensureIds() {
    var seen = {};
    headings().forEach(function (h, i) {
      var id = h.id || slugify(h.textContent) || ('section-' + i);
      while (seen[id]) { id = id + '-x'; }
      seen[id] = 1;
      h.id = id;
    });
  }

  // ---------------------------------------------------------------- comments
  function threadFor(h) {
    var next = h.nextElementSibling;
    if (next && next.classList && next.classList.contains('cthread')) return next;
    var box = el('div', 'cthread');
    box.hidden = true;
    h.parentNode.insertBefore(box, h.nextSibling);
    return box;
  }
  function totalComments() {
    return Object.keys(store).reduce(function (n, k) { return n + (store[k] || []).length; }, 0);
  }
  function refreshTotal() {
    if (!countEl) return;
    var n = totalComments();
    countEl.textContent = n ? n + ' comment' + (n === 1 ? '' : 's') : 'no comments';
  }

  function renderCount(h) {
    var btn = h.querySelector('.cbtn');
    if (!btn) return;
    var list = store[h.id] || [];
    btn.querySelector('.cbtn-n').textContent = list.length ? String(list.length) : '';
    btn.classList.toggle('has', list.length > 0);
  }
  function renderThread(h) {
    var box = threadFor(h);
    box.textContent = '';
    (store[h.id] || []).forEach(function (c) {
      var item = el('div', 'citem');
      var meta = el('div', 'cmeta');
      meta.appendChild(el('b', null, c.user));
      meta.appendChild(document.createTextNode(' \\u00b7 ' + when(c.ts) + (c.editedAt ? ' \\u00b7 edited' : '')));
      if (c.user === me) {
        var edit = el('button', 'cdel', 'edit');
        edit.type = 'button';
        edit.addEventListener('click', function () {
          var body = item.querySelector('.ctext');
          if (item.querySelector('.cedit')) return;
          var ta = el('textarea', 'cedit');
          ta.value = c.text;
          ta.maxLength = 4000;
          var save = el('button', null, 'Save');
          save.type = 'button';
          var cancel = el('button', 'cdel', 'cancel');
          cancel.type = 'button';
          var row = el('div', 'row');
          row.appendChild(cancel); row.appendChild(save);
          body.replaceWith(ta);
          item.appendChild(row);
          ta.focus();
          cancel.addEventListener('click', function () { renderThread(h); });
          save.addEventListener('click', function () {
            var text = ta.value.trim();
            if (!text) return;
            save.disabled = true;
            api('/api/comments/' + encodeURIComponent(h.id) + '/' + encodeURIComponent(c.id),
                { method: 'PATCH', body: JSON.stringify({ text: text }) })
              .then(function (updated) {
                c.text = updated.text; c.editedAt = updated.editedAt;
                renderThread(h);
              })
              .catch(function () { alert('Could not save the change.'); save.disabled = false; });
          });
        });
        meta.appendChild(edit);
        var del = el('button', 'cdel', 'delete');
        del.type = 'button';
        del.addEventListener('click', function () {
          if (!confirm('Delete this comment?')) return;
          api('/api/comments/' + encodeURIComponent(h.id) + '/' + encodeURIComponent(c.id), { method: 'DELETE' })
            .then(function () {
              store[h.id] = (store[h.id] || []).filter(function (x) { return x.id !== c.id; });
              renderCount(h); renderThread(h); refreshTotal();
            })
            .catch(function () { alert('Could not delete the comment.'); });
        });
        meta.appendChild(del);
      }
      item.appendChild(meta);
      item.appendChild(el('div', 'ctext', c.text));
      box.appendChild(item);
    });
    var form = el('form', 'cform');
    var ta = el('textarea');
    ta.placeholder = 'Comment on "' + h.textContent.replace(/\\s*\\d*$/, '').trim() + '"';
    ta.maxLength = 4000;
    var row = el('div', 'row');
    row.appendChild(el('span', 'cnote', me ? 'commenting as ' + me : ''));
    var send = el('button', null, 'Post comment');
    send.type = 'submit';
    row.appendChild(send);
    form.appendChild(ta); form.appendChild(row);
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var text = ta.value.trim();
      if (!text) return;
      send.disabled = true;
      api('/api/comments', { method: 'POST', body: JSON.stringify({
        sectionId: h.id, heading: h.textContent.trim(), text: text }) })
        .then(function (created) {
          (store[h.id] = store[h.id] || []).push(created);
          ta.value = ''; renderCount(h); renderThread(h); refreshTotal();
        })
        .catch(function () { alert('Could not post the comment.'); })
        .finally(function () { send.disabled = false; });
    });
    box.appendChild(form);
    box.hidden = false;
    ta.focus();
  }
  function addButtons() {
    headings().forEach(function (h) {
      if (h.querySelector('.cbtn')) return;
      var btn = el('button', 'cbtn');
      btn.type = 'button';
      btn.setAttribute('contenteditable', 'false');
      btn.setAttribute('aria-label', 'Comments on this section');
      btn.textContent = '\\ud83d\\udcac';
      btn.appendChild(el('span', 'cbtn-n'));
      btn.addEventListener('click', function (ev) {
        ev.preventDefault();
        var box = threadFor(h);
        if (!box.hidden) { box.hidden = true; return; }
        renderThread(h);
      });
      h.appendChild(btn);
      renderCount(h);
    });
  }

  // ---------------------------------------------------------------- chrome
  function buildBar() {
    var b = el('div', 'cbar');
    b.appendChild(el('span', 'who', PUBLIC ? 'shared copy — read only' : (me || '')));
    if (!PUBLIC) {
      var askBtn = el('button', 'askbtn', '');
      askBtn.type = 'button';
      askBtn.title = 'Ask a question';
      askBtn.setAttribute('aria-label', 'Ask a question about this document');
      // Galaxy, third attempt, and the lesson from the screenshot: equal-width
      // stroke arms close into a ring and read as a spinner. Spiral arms TAPER —
      // thick where they leave the core, vanishing at the tip — so the arms are
      // filled crescents now, chasing each other around a golden core. No halo
      // (it made a target of it), two stars kept small and far out.
      // Chat bubble with three dots and a sparkle: "chat" and "AI" at 22px. Chosen by
      // the owner (2026-08-24, option E) over the galaxy, which read as a spinner.
      askBtn.innerHTML = '<svg class="askicon" viewBox="0 0 24 24" fill="none" aria-hidden="true">' +
        '<path d="M13.5 5.5H4a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h1.5V20l4-3.5H17a2 2 0 0 0 2-2V12" stroke="#0F6E66" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<circle cx="7" cy="11" r="1.1" fill="#0F6E66"/><circle cx="10.5" cy="11" r="1.1" fill="#0F6E66"/><circle cx="14" cy="11" r="1.1" fill="#0F6E66"/>' +
        '<path d="M19.5 1.9 Q19.5 5.5 23.1 5.5 Q19.5 5.5 19.5 9.1 Q19.5 5.5 15.9 5.5 Q19.5 5.5 19.5 1.9 Z" fill="#6C5CE7"/>' +
        '</svg>';
      askBtn.addEventListener('click', toggleAsk);
      if (window.__ASK__) b.appendChild(askBtn);   // set by the host; off unless it was started with ASK=1
      countEl = el('button', 'clink', '');
      countEl.type = 'button';
      countEl.title = 'All comments';
      countEl.addEventListener('click', toggleIndex);
      b.appendChild(countEl);
    }
    var pdf = el('button', null, 'PDF');
    pdf.type = 'button';
    pdf.title = 'Print or save as PDF';
    pdf.addEventListener('click', function () {
      // Render every thread that has comments so the PDF carries the review, then restore.
      var opened = [];
      headings().forEach(function (h) {
        if ((store[h.id] || []).length) { renderThread(h); opened.push(h); }
      });
      window.print();
      setTimeout(function () {
        opened.forEach(function (h) {
          var box = h.nextElementSibling;
          if (box && box.classList && box.classList.contains('cthread')) box.hidden = true;
        });
      }, 300);
    });
    b.appendChild(pdf);
    if (PUBLIC) { document.body.appendChild(b); return; }
    var exp = el('a', null, 'MD');
    exp.href = BASE + '/export.md';
    exp.title = 'Download the whole document as Markdown, with comments';
    b.appendChild(exp);
    if (docCount > 1) {
      var idx = el('a', null, 'documents');
      idx.href = '/documents';
      idx.title = 'Other documents you can read';
      b.appendChild(idx);
    }
    if (isAdmin && !window.__LOCAL__) {
      var adm = el('a', null, 'admin');
      adm.href = BASE + '/admin';
      b.appendChild(adm);
    }
    var out = el('button', null, 'sign out');
    out.type = 'button';
    out.addEventListener('click', function () {
      var f = document.createElement('form');
      f.method = 'POST'; f.action = '/logout';
      document.body.appendChild(f); f.submit();
    });
    if (!window.__LOCAL__) b.appendChild(out);   // no login on the owner's machine, so nothing to sign out of
    document.body.appendChild(b);
    panel = el('div', 'vpanel');
    panel.hidden = true;
    document.body.appendChild(panel);
  }

  // ---------------------------------------------------------------- ask
  // A question box over this document. It answers only from the document, cites the
  // headings it used, and says so when the document does not cover the question.
  //
  // Citations are rendered as links to the heading, which is the whole point: an answer
  // you cannot check against the source is worse than no answer, because it is quotable.
  var askPanel = null, askBox = null, askOut = null, asking = false, askScope = null;
  // The session: this page's question thread, sent with each ask so follow-ups can
  // say "and in the partner portal?" and be understood. Lives only in the page; closing
  // the tab is the whole lifecycle. No server state, no long-term memory.
  var askThread = [];

  function toggleAsk() {
    if (!askPanel) buildAsk();
    askPanel.hidden = !askPanel.hidden;
    if (!askPanel.hidden) askBox.focus();
  }

  function buildAsk() {
    askPanel = el('div', 'askpanel');
    askPanel.hidden = true;
    var head = el('div', 'askhead', 'Ask the guide');
    var close = el('button', 'askclose', '\u00d7');
    close.type = 'button';
    close.title = 'Close';
    close.addEventListener('click', function () { askPanel.hidden = true; });
    head.appendChild(close);
    askPanel.appendChild(head);

    // The scope picker: where to look. Built from /api/corpora, so a repo added to
    // the corpus appears here with no UI change. The reader choosing the boundary is
    // half the answer's trustworthiness: a wrong answer scoped to the right repo is
    // correctable, an answer that silently searched everything is not.
    askScope = document.createElement('select');
    askScope.className = 'askscope';
    var opt = document.createElement('option');
    opt.value = 'document'; opt.textContent = 'This document';
    askScope.appendChild(opt);
    fetch(BASE + '/api/corpora')
      .then(function (r) { return r.json(); })
      .then(function (d) {
        (d.corpora || []).forEach(function (c) {
          if (c.id === 'document') { opt.textContent = c.label; return; }
          if (!c.ready) return;
          var o = document.createElement('option');
          o.value = c.id;
          o.textContent = c.id.indexOf('repo:') === 0 ? 'repo: ' + c.label + ' @ ' + c.sha : c.label;
          if (c.why) o.title = c.why;
          askScope.appendChild(o);
        });
      })
      .catch(function () {});
    askPanel.appendChild(askScope);

    var form = document.createElement('form');
    askBox = document.createElement('textarea');
    askBox.rows = 2;
    askBox.placeholder = 'Ask a question. Enter sends it.';
    var send = el('button', 'asksend', 'Ask');
    send.type = 'submit';
    form.appendChild(askBox);
    form.appendChild(send);
    form.addEventListener('submit', function (ev) { ev.preventDefault(); runAsk(); });
    // Enter sends, shift-enter makes a newline. Anything else and people hit enter and
    // wonder why nothing happened.
    askBox.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); runAsk(); }
    });
    askPanel.appendChild(form);

    askOut = el('div', 'askout');
    askOut.innerHTML = '<p class="askhint">Answers come only from the chosen scope, and ' +
      'follow-up questions continue the thread. If the scope does not cover something, ' +
      'the answer says so rather than guessing.</p>';
    askPanel.appendChild(askOut);
    var clr = el('button', 'askclear', 'new session');
    clr.type = 'button';
    clr.hidden = true;
    clr.addEventListener('click', function () {
      askThread = [];
      askOut.innerHTML = '';
      clr.hidden = true;
    });
    askPanel.appendChild(clr);
    askPanel._clr = clr;
    document.body.appendChild(askPanel);
  }

  function runAsk() {
    var q = (askBox.value || '').trim();
    if (!q || asking) return;
    asking = true;
    askBox.value = '';
    var qEl = el('div', 'askq');
    qEl.textContent = q;
    askOut.appendChild(qEl);
    var busy = el('p', 'askhint');
    busy.textContent = 'Reading\u2026';
    askOut.appendChild(busy);
    askOut.scrollTop = askOut.scrollHeight;
    fetch(BASE + '/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: q, corpus: askScope ? askScope.value : 'document',
                             history: askThread.slice(-6) }),
    })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        asking = false;
        busy.remove();
        if (!res.ok || res.d.error) {
          var msg = res.d.error === 'not_configured'
            ? 'The question service is not configured on this host.'
            : res.d.error === 'rate_limited' ? 'That is a lot of questions in one minute. Wait a little and ask again.'
            : res.d.error === 'timeout' ? 'No answer came back in time. Ask again.'
            : 'That did not work. Try again in a moment.';
          askOut.appendChild(el('p', 'askhint', msg));
          return;
        }
        askThread.push({ q: q, a: String(res.d.answer || '') });
        if (askPanel._clr) askPanel._clr.hidden = false;
        var ans = el('div', 'askans');
        // `names` arrive in backticks: show them as code. Text only, so nothing in an
        // answer can become markup.
        String(res.d.answer || '').split('`').forEach(function (part, i, all) {
          var code = i % 2 === 1 && i < all.length - 1;
          ans.appendChild(code ? el('code', null, part) : document.createTextNode((i % 2 === 1 ? '`' : '') + part));
        });
        askOut.appendChild(ans);
        var rs = res.d.repos || [];
        if (rs.length) {
          var rc = el('div', 'askcites');
          rc.appendChild(el('span', 'askcl', 'In:'));
          rs.forEach(function (r) {
            rc.appendChild(el('span', null, r.repo + ' @ ' + r.sha));
          });
          askOut.appendChild(rc);
        }
        var hs = res.d.headings || [];
        if (hs.length) {
          var cites = el('div', 'askcites');
          cites.appendChild(el('span', 'askcl', 'In:'));
          hs.forEach(function (h) {
            var a = el('a', null, h.text);
            a.href = h.href || '#' + h.id;
            a.addEventListener('click', function () { askPanel.hidden = true; });
            cites.appendChild(a);
          });
          askOut.appendChild(cites);
        } else if (res.d.answered === false) {
          // Say it plainly. A refusal dressed up as an answer is the failure this
          // whole design exists to avoid.
          askOut.appendChild(el('div', 'askcites', 'Not covered by the chosen scope.'));
        }
        if (res.d.usage && res.d.usage['in']) {
          var u = res.d.usage;
          askOut.appendChild(el('p', 'askhint', Math.round(u['in'] / 1000) + 'k tokens' +
            (u.usd == null ? '' : u.usd < 0.01 ? ' \u00b7 under 1 cent (estimate)' : ' \u00b7 about $' + u.usd.toFixed(2) + ' (estimate)')));
        }
        askOut.scrollTop = askOut.scrollHeight;
      })
      .catch(function () {
        asking = false;
        busy.remove();
        askOut.appendChild(el('p', 'askhint', 'That did not work. Try again in a moment.'));
      });
  }

  // Every comment in the document, grouped by section: click one to jump to it,
  // which also opens that section's thread so it can be read or edited in place.
  function toggleIndex() {
    if (!panel.hidden) { panel.hidden = true; return; }
    panel.textContent = '';
    panel.appendChild(el('h4', null, 'All comments (' + totalComments() + ')'));
    var ids = Object.keys(store).filter(function (k) { return (store[k] || []).length; });
    if (!ids.length) {
      panel.appendChild(el('div', null, 'Nothing yet. Use the speech-bubble beside any heading.'));
      panel.hidden = false;
      return;
    }
    ids.sort(function (a, b) {
      var ha = document.getElementById(a), hb = document.getElementById(b);
      if (!ha || !hb) return 0;
      return ha.compareDocumentPosition(hb) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1;
    });
    ids.forEach(function (id) {
      var h = document.getElementById(id);
      var title = h ? h.textContent.replace(/\s*\d*$/, '').trim() : id;
      var head = el('div', 'vhead', title);
      panel.appendChild(head);
      store[id].forEach(function (c) {
        var row = el('div', 'vrow');
        var who = el('span', null, c.user.split('@')[0] + ': ' + c.text.slice(0, 60) + (c.text.length > 60 ? '…' : ''));
        row.appendChild(who);
        var go = el('button', null, h ? 'go' : '—');
        go.type = 'button';
        if (h) {
          go.addEventListener('click', function () {
            panel.hidden = true;
            h.scrollIntoView({ behavior: 'smooth', block: 'center' });
            renderThread(h);
          });
        }
        row.appendChild(go);
        panel.appendChild(row);
      });
    });
    panel.hidden = false;
  }

  if (PUBLIC) { ensureIds(); buildBar(); return; }
  Promise.all([api('/api/session'), api('/api/comments')])
    .then(function (r) {
      me = r[0] && r[0].user;
      isAdmin = !!(r[0] && r[0].role === 'admin');
      docCount = (r[0] && r[0].documents) || 1;
      store = r[1] || {};
      ensureIds();
      addButtons();
      buildBar();
      refreshTotal();
    })
    .catch(function () { /* signed out — the fetch handler already redirected */ });
})();
</script>
"""

RESET = """
<style id="cb-reset">
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; }
  img, svg { max-width: 100%; }
</style>
"""


KIT_JS = """
<script>
// Artifacts panel: open a file in place, or take it. Deliberately no dependency and
// no network — the file is already in the page, so this works offline and in print
// preview. cookbook §7.
(function () {
  document.addEventListener('click', function (ev) {
    var open = ev.target.closest('.kit-open');
    if (open) {
      var src = open.closest('.kit-row').querySelector('.kit-src');
      if (!src) return;
      var showing = !src.hidden;
      src.hidden = showing;
      open.setAttribute('aria-expanded', String(!showing));
      return;
    }
    var copy = ev.target.closest('.kit-copy');
    if (copy && !copy.disabled) {
      var pre = copy.closest('.kit-row').querySelector('.kit-src code');
      if (!pre) return;
      var text = pre.textContent;
      var done = function () {
        var was = copy.textContent;
        copy.textContent = 'copied'; copy.classList.add('done');
        setTimeout(function () { copy.textContent = was; copy.classList.remove('done'); }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { copy.textContent = 'select it'; });
      } else {
        // http origins and older browsers have no clipboard API — fall back to a
        // hidden textarea rather than leaving the button dead.
        var ta = document.createElement('textarea');
        ta.value = text; ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (e) { copy.textContent = 'select it'; }
        document.body.removeChild(ta);
      }
    }
  });
})();
</script>
"""

doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(title)}</title>
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{RESET}
{COMMENT_CSS}
</head>
<body>
{content}
{COMMENT_JS}
{KIT_JS}
</body>
</html>
"""

# The Markdown sources travel with the image so the app can serve the whole document,
# not just the rendered page.
SRC_MD = DOC_DIR
os.makedirs(DEST_MD, exist_ok=True)
# Clear Markdown this set no longer owns. The default set writes into source/ itself, so when
# the default changed the previous default's files stayed behind and /export.md served two
# documents concatenated. A stale file here is not clutter, it is wrong content.
_want = {n for n in os.listdir(SRC_MD) if n.endswith('.md')}
for _stale in os.listdir(DEST_MD):
    if _stale.endswith('.md') and _stale not in _want:
        os.remove(os.path.join(DEST_MD, _stale))
        print(f'  removed stale source {_stale}')
copied = 0
for name in sorted(os.listdir(SRC_MD)):
    if name.endswith('.md'):
        with open(os.path.join(SRC_MD, name), encoding='utf-8') as f_in, \
             open(os.path.join(DEST_MD, name), 'w', encoding='utf-8') as f_out:
            f_out.write(f_in.read())
        copied += 1

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(doc)
print(f'copied {copied} markdown source(s) into {os.path.relpath(DEST_MD, HERE)}/')
print(f'built {OUT} ({len(doc) // 1024} KB, {count[0]} commentable headings)')

# The binding is only real if it resolves. A section the kit claims but this document
# does not have is a broken promise the panel would hide by simply rendering nothing,
# so say it out loud — and fail on it when KIT_STRICT=1 (use that in CI).
if kit_sections:
    claimed = set(kit_sections)
    rendered = set(kit_hits)
    missing = sorted(claimed - rendered, key=lambda s: [int(p) for p in s.split('.')])
    print(f'  kit: {len(rendered)}/{len(claimed)} claimed sections matched a heading '
          f'({sum(len(kit_sections[s]) for s in rendered)} artifacts shown) '
          f'@ {KIT_REV or "revision unknown"}')
    if ' + uncommitted' in KIT_REV:
        print('  !! the kit has uncommitted changes: this page is not reproducible '
              'from any commit. Commit the kit before a deploy you want to keep.')
    if missing:
        print('  !! kit claims sections this document has no heading for: '
              + ', '.join(f'§{s}' for s in missing))
        if os.environ.get('KIT_STRICT') == '1':
            sys.exit('kit manifest references sections that do not exist in this document')
