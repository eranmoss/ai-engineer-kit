---
name: golden-ruling
description: Turn a human ruling on model output into a permanent executable check. Use right after someone says an output is wrong, before writing the fix.
---

<!-- cookbook §9.6 (golden rulings) · §7 (skills vs rules) · status: Adopting · purpose: The procedure for converting a human ruling into the cheapest check that can catch its class -->

# Turning a ruling into a check

The pattern and the evidence behind it: `checks/README.md`. This is the procedure, and it
runs **before** the fix, not after.

## The trigger

A person has just looked at model output and said it is wrong. That is a ruling. Every
ruling becomes a permanent executable check in the same change as the fix, or the system
stops converging: each fix adds a rule nobody can verify, and the reviewer becomes the only
integration test.

## The procedure

1. **Write down the ruling in one sentence,** in the reviewer's words. "These two are not
   the same product because their durations conflict." Not your restatement of it.
2. **Name the class.** Is this one wrong row, or a shape that will recur? If the reviewer
   would say the same thing about a hundred other rows, the check asserts the class.
3. **Pick the cheapest tier that can catch it.** In order, and stop at the first that works:
   - **SQL invariant** over the model's output. Zero cost, runs on every change.
   - **Fixture golden** for a constructed structure, matched by **stable identity**
     (normalized name plus scope), never by row id or line number.
   - **Page-level golden** for what the user actually sees. The only tier that catches a
     bug which never appears server-side.
4. **Write the check and watch it fail.** A golden that has never gone red proves nothing.
   If it passes before the fix, it is not testing the ruling.
5. **Ship the check and the fix together.** Separate commits are fine; separate changes are
   how the check gets dropped.
6. **Record who ruled and when** on the golden. A golden with no attributed ruling behind
   it is the first thing someone deletes when it becomes inconvenient.

## Two traps

**Do not assert an aggregate.** A count, a rate or a pass percentage tells you the shape of
the data, never that it is right. A validator once reported OK over a registry holding a
duplicated flagship venue, thirteen forbidden parents and a factually wrong containment.
Assert the named thing the human named.

**Do not key on content.** A verdict about two things is keyed by their stable identifiers.
Content-derived hashes as identity guarantee contradictions across re-runs, measured once
here at 5,472 conflicting verdicts, all structural. Content hashes detect staleness; they
are not identity.

## If the ruling came from the model, not a person

Track it as **proposed**. It does not assert until a person rules on it. A machine-proposed
golden that gates a build is the model grading its own homework.
