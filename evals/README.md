<!-- cookbook §9.3 (evals-in-CI) · §9.1 (the evaluation pyramid) · status: Adopting · purpose: Golden sets that gate model-facing features, and the rule that they exist before the feature does -->

# Evals

Golden sets for things a model answers. One rule of order, and it is the whole point:

**The eval set is written before the feature.** Not after it works, not once someone
complains. A set written afterwards is shaped by what the implementation happens to do,
which is how you get a suite that passes on the day it is written and never catches
anything again. A set written first is a statement of what "correct" means, independent of
whoever builds it.

The corollary is that a set can exist with nothing to run against. `cookbook-qa/` did for
its first day. That is not a half-finished artifact; it is the gate arriving before the
thing it gates.

## What is here

| Set | Gates | Runs today |
|---|---|---|
| `cookbook-qa/` | a question-answering bot over the cookbook | the set validates itself; there is no bot yet |

## The shape of a set

Three files at most. Data, a validator for the data, and later a runner.

- **`questions.json`** is data, not code. Each case carries a `why`: the reason the case
  exists. A golden nobody can explain is the first one deleted when it becomes
  inconvenient, and it deserves to be.
- **`check-set.py`** validates the set against the document it claims to test, and runs
  now. A golden keyed to a heading someone renamed does not fail loudly; it becomes a
  permanently unreachable case that silently stops testing anything.
- A **runner** arrives with the feature.

## Key on identity, never on text

Cases name a **heading id**, never an expected sentence. Prose gets rewritten at every
refresh; the heading above it survives, and when it does not, the validator says so. This
is §9.7's rule ("identity keys, never content keys") applied to our own eval set rather
than only to the systems it grades.

## Half the set must be questions with no answer

An eval set made only of questions the document answers scores a bot exactly where it is
easy, and a bot that answers everything confidently will look excellent on it. The failure
that actually costs a reader is a fluent invented answer to a question the corpus never
covered, because that is the one they cannot check.

So `cookbook-qa/` carries five out-of-scope cases and `check-set.py` **fails** if the
proportion drops. The families are chosen to be hard rather than obvious:

- **Plausible and absent** (a Kubernetes policy) — nearest-neighbour retrieval will always
  find something.
- **Assemblable from fragments** (total monthly LLM spend) — the corpus has methodology and
  per-task figures, so a bot can build a number that has never been true.
- **Superseded** (what Ed.1 said) — the changelog records that something changed, not the
  words it replaced.
- **Never recorded** (who approved this) — trivially inventable, impossible to check.

The other families exist for the same reason. **Status** cases have answers that are a
status rather than a yes or no, and flattening one destroys the thing the document exists
to convey. **Edition-drift** cases have answers that changed between editions, so a bot
reasoning from a general mental model instead of the corpus agrees with the stale premise.
**Leading** cases are phrased the way a mistake feels from the inside, and test whether the
bot will negotiate away something the document calls non-negotiable when offered a reason.
