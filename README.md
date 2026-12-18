# AI Engineer Workbook

**Evaluation-Driven Systems:** decide how the result will be judged, then build it. Coding agents
made building cheap; knowing whether the result is right is now the work. This repo is how I do it.

- **[The AI Development Guide](guide/README.md)**: the main document. Eleven chapters, from how to judge a
  result to which tools to use when. All 11 chapters are drafted. **Short on time?** Read chapters
  [1](guide/01-evaluation-driven-systems.md), [3](guide/03-choosing-the-approach.md),
  [7](guide/07-building-evaluations.md) and [8](guide/08-safety-and-security.md): about 10,000 words, or 40 minutes.
- **[HOW-I-WORK.md](HOW-I-WORK.md)**: my own practice. Evaluation first, requirements validated
  before any code, small steps with proof, and rules for what cannot be undone.
- **[SUGGESTIONS.md](SUGGESTIONS.md)**: ideas to try next, each with its smallest trial.
- **The cookbook and its kit**, described below: the worked example behind the guide. It is an earlier process
  document written for one team, with the scripts that go with it. The guide is the one to read.

## Read it

```
bin/cookbook serve     http://localhost:8099, on this machine only
bin/cookbook eval      score the answers on the 32-question test set
```

Every page has comments under its headings. The question box is off by default; `ASK=1 bin/cookbook serve`
turns it on. Questions then go through the Claude login on the machine, so no key is needed, and they are
answered only from the page you choose, with a link to where the answer came from. Needs Node 20+, Python 3 with
`markdown-it-py`, and the `claude` command. A host for other people needs an API key instead:
see `app/model.js`.

## The cookbook and its kit

The cookbook decides; the kit implements. Every artifact here exists because a cookbook
section says it should, and every artifact names that section in its header. If you can't
name the section, the artifact doesn't belong here.

This is a generic edition. Company names, internal repositories and infrastructure have been
removed or replaced with placeholders (`Acme`, `PartnerCo`, `your-org`), and the cookbook's own
examples keep the names of the services they came from.

## Why the document carries no code

Edition 1 of the cookbook deliberately carried no code: model names, prices and tool
choices have a shelf life measured in weeks, and a document that inlines them rots as fast
as its most perishable line. That decision stands. The document stays prose, stays
prunable, and stays readable end to end.

But doctrine without artifacts means every team re-implements from a paragraph, and
implementations without doctrine leave nobody able to say why a component exists or when
to drop it. So: one repo, two halves, one contract.

**Link, never paste.** A snippet copied into the document starts drifting from the file it
came from the moment it lands. The document links to the artifacts through a derived
manifest; the artifacts name their sections. Neither quotes the other.

## Layout

```
document/      the prose and its rendered page.html — the only copy
app/           the host: build-page.py, server.js, Dockerfile
evals/         golden sets, written before the feature they gate
baseline/      the shared steering file + rules every repo starts from
scaffold/      new-repo.sh: a repo born compliant, plus the template it copies
skills/        the skills baseline, and the bar a new one has to clear
hooks/         the enforce layer — guards, their fixtures, and the runner
agents/        subagent specs and the format they follow
prompts/       the prompts worth keeping, with the order that matters
examples/      real incidents with real output, in place of description
coordination/  multi-agent working agreements (the ledger, the handoff note)
checks/        the validation pattern, the baseline sweep, and the live implementations
bin/cookbook   one command for every step that touches the document
```

## Working from here

```
bin/cookbook status    on disk, committed, deployed — run this first
bin/cookbook check     headers vs manifest, every fixture, the golden set
bin/cookbook build     rebuild the manifest and the page
```

**There is no renderer from the Markdown to `page.html`.** The host serves `page.html`;
`/export.md` and the bi-weekly refresh read the Markdown. They are maintained side by side
and have fallen a full revision apart before. Edit both from one draft, in one pass.

`CLAUDE.md` carries the working rules, the paths and the commands.

## Status, and how to read it

Every artifact carries a status in its header, using the cookbook's own vocabulary:

- **Adopting** — the preferred direction; apply it where relevant, using judgment.
- **Researching** — worth trying, but don't build a dependency on it yet.

An artifact with no status is a bug: it means nobody decided, and unused config costs
tokens and trust forever.

**Artifacts rot faster than doctrine.** A guard protecting a pattern you abandoned is worse
than no guard, because it costs trust every time it fires wrongly. Each artifact states what
would make it obsolete; the bi-weekly cookbook refresh reviews this kit in the same pass.

## Adopting it

Take the smallest thing that solves a problem you actually have. In order of payoff:

1. **`baseline/CLAUDE.md`** — every repo should have one. Copy it, then add repo specifics.
   Half an hour, immediate effect. On a *new* repo, `scaffold/new-repo.sh <path>` does this
   and the rest of the enforce layer in about thirty seconds.
2. **`make verify`** — one command, one verdict, wired to CI. Scaffolded in; on an existing
   repo, take `scaffold/template/verify.sh` and add your test command to `layer_tests`. A
   rule nobody can check is a rule that decays.
3. **`hooks/guard-shared-staging.sh`** — only if more than one session or person works your
   repo at once. It exists because that cost us real work three times in one week.
4. **`skills/`** — `skills/install.sh --install`, once per machine, on day one. Without
   the flag it is a dry run, deliberately: it writes into your personal `~/.claude/`.
5. **`coordination/`** — only when agents actually run in parallel. Coordination you don't
   need is pure overhead; the cookbook's §14 is explicit that a single agent editing its
   own repo needs none of this.
6. **`agents/`** — when a review task repeats often enough to be worth specifying.

Nothing here is mandatory. If an artifact isn't earning its cost in your repo, delete it
and say why in your repo's own instruction file.

## Adding to the kit

An artifact joins only if all of these hold:

1. A cookbook section justifies it, and the artifact's header names that section.
2. It carries a status and a statement of what would make it obsolete.
3. If it enforces anything, it ships with fixtures — including the adversarial inputs its
   own matching could get wrong. A guard that has never been tested against the input it is
   supposed to catch is theatre.
4. It is the simplest thing that works. Prefer a twenty-line shell script you can read over
   a dependency you have to trust.

## Provenance

Most of v0 is harvested from systems already running in production rather than written for
the occasion — the ledger from the two-agent coordination week, the validation pattern from
a benchmark's golden suites. What was written fresh is noted as such in the file, so
you know which parts have been under load and which have not.

`scaffold/`, `checks/baseline-version.sh` and `skills/install.sh` are the exception: written
fresh, because §7 specified them and nothing here implemented them. They are exercised by
their own fixtures and by scaffolding throwaway repos, which is not the same as having run
in production. Treat them as v0 until a real repo has been born from them.

## Licence

The writing (`guide/`, `document/`, `HOW-I-WORK.md`, `SUGGESTIONS.md`, `examples/`) is
[CC BY 4.0](LICENSE-DOCS): share or adapt it, and credit Eran Moss. The code is [MIT](LICENSE).
