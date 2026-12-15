<!-- cookbook §9.6 (golden rulings) · §9.7 (validating LLM-as-judge systems) · §9.8 (run
     discipline) · status: Adopting · purpose: The golden-ruling pattern and where the live implementations are -->

# Checks

The pattern, and where the working implementations live. Deliberately not copied here —
they are wired to their own schemas and would rot the moment they were duplicated.

## The problem this solves

In a system where a model makes judgment calls, the human reviewing output becomes the only
integration test, and every fix adds a rule without adding a check anyone can trust. That
does not converge. Said from the receiving end: *"too much information for me to check, too
many variations, too many bugs and dependencies."*

## Golden rulings

**Every human ruling becomes a permanent executable check, written before the fix ships.**
Three tiers, cheapest first — reach for the cheapest that can catch the class:

1. **SQL invariants** over the model's output. Zero cost, run on every change. *"No SAME
   verdict where both sides state conflicting durations."*
2. **Fixture goldens** for constructed structures — a graph's anchor facts, a tree's
   expected parents. Matched by **stable identity** (normalized name plus scope), never by
   row id or line number, so they survive a rebuild.
3. **Page-level goldens** for what the user actually sees — rendering, election logic, the
   claim on screen. A page-level JS error fails the suite; this is the only tier that
   catches bugs which never appear server-side.

A **debate → active lifecycle** keeps the human in charge: machine-*proposed* goldens are
tracked but do not assert until a person rules on them.

**Why named anchors and not aggregate metrics:** an aggregate validator reported OK over a
registry containing a duplicated flagship venue, thirteen forbidden parents and a
factually wrong containment. Counts are not truth. A statistical gate tells you the shape
of the data; only a named assertion tells you it is right.

## Validating a model that judges

- **Identity keys, never content keys.** A verdict about two things is keyed by their stable
  identifiers. Content-derived hashes as identity *guarantee* contradictions across re-runs
  — measured once at 5,472 conflicting verdicts, all structural. Content hashes are for
  staleness detection only.
- **One judge, one store, full provenance** — source, model, prompt version, evidence hash,
  timestamp on every row. Several writers with several prompts into several tables is how a
  system becomes unvalidatable.
- **Deterministic gates cap the model.** Facts that make a verdict impossible are enforced
  in plain code over its output. The model proposes; the invariant disposes.
- **Adversarial re-judging** on the accepted population as a periodic audit — see
  `../agents/adversarial-verifier.md`.

## Run discipline

- **Fail fast, not soft.** A pipeline that logs a failed step and continues serves
  half-built results with no flag.
- **Stamp a run id** on every row a run writes, and grey out any scope whose last run did
  not complete.
- **Population tripwires** — fail on unacknowledged large swings between runs. The cheapest
  defence against a rebuild silently replacing the population.
- **Stamp hand-carried artifacts** with git sha, data hash and validator results, or
  "which state produced this" is unanswerable. A publish pin that lags what is already
  live silently reverts it on the next deploy — that has happened here.

## One command, one verdict

Every layer behind a single script that prints one GREEN/RED line per layer and one overall
verdict. If checking takes more than one command, it stops happening.

## Working implementations

| Pattern | Where |
|---|---|
| SQL invariants over model output | `price-intel/test/check-goldens.mjs` |
| Fixture goldens for a built graph | `platform-hub/src/poi/validate-goldens.mjs` |
| Page-level goldens | `price-intel/test/golden-playwright.mjs` |
| One-command scorecard | `price-intel/scripts/validate-all.sh` |
| Deterministic-layer fixtures | `../hooks/tests/run-all.sh` |
