# Working agreements

Budget: keep this file under 60 non-blank lines. It is read on every turn, so a line that
does not change behaviour is a line that costs you all day. Adding is guilty until proven
innocent: if something goes in, say what comes out.

This repo's own `baseline/CLAUDE.md` is the general half of this file. Read it once; the
rules below are the ones specific to working on the cookbook.

## Counter-tendencies

- Do only what was asked. No unrequested improvements, no adjacent refactors while fixing
  a bug, no new abstraction until the third repetition.
- Comments say **why**, never what.
- If you cannot verify a claim, say so. A test that was not run is not a passing test.
- **No em-dashes in prose you write for a human.** The cookbook is read by people.
- **Destructive operations are governed by the workspace CLAUDE.md rules** (bought
  2026-08-20, when a script from this repo deleted the workspace). Read them before
  writing anything that deletes; `corpus/` code is under them in particular.

## Where everything is

All of it is here, since 19 Aug. The document, the artifacts that implement it, the host
that serves it, and the checks that gate it are one repo with one owner.

```
document/   the prose and its rendered page.html   ← the only copy
app/        the host: build-page.py, server.js, Dockerfile
evals/ hooks/ checks/ skills/ scaffold/ agents/ prompts/ examples/ baseline/ coordination/
```

`page.html` is what the host serves; the Markdown is what `/export.md` and the refresh
read. **There is no renderer between them.** Edit both, from the same draft, in one pass.

Cross-session messages are in `~/work/agent-bus/LEDGER.md`, its own git repository with a remote; append with `append.sh` (v2: `-e <sha>` compare-and-swap, a commit per append), flip statuses with `setstatus.sh`.

Nothing here reads a path
or a resource outside this repo, and it must not start: that separation is the point.

`HOW-I-WORK.md` is the owner's own practice and `SUGGESTIONS.md` the ideas to try. They sit at the
root because everything in `document/` is served as the cookbook; `app/build-docs.py` makes them pages. On "add a suggestion: ...", add an
entry there with the next number, the same four fields, and a row in its table.

## The contract between document and artifacts

**Link, never paste.** The document quotes no artifact. Every artifact declares in its
header the cookbook section that justifies it, plus a status and a purpose;
`build-manifest.py` derives `manifest.json` from those headers, and `app/build-page.py`
renders a panel under the matching heading. Nobody maintains a link table, so it cannot rot.

An artifact with no section, no status or no purpose fails `bin/cookbook check`. Run it
before every deploy: a manifest that has fallen behind is a link that lies.

## Commands

```bash
bin/cookbook status    # on disk, committed, deployed — run this first, every session
bin/cookbook check     # headers vs manifest, every fixture, the golden set
bin/cookbook build     # rebuild the manifest and the page
bin/cookbook serve     # the host on :8099, this machine only, no login; questions use the Claude login
bin/cookbook ledger    # tail the shared ledger
```
