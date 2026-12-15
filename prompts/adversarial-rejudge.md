<!-- cookbook §9.7 (validating LLM-as-judge systems) · status: Adopting · purpose: Audit what a judge accepted, by trying to break it -->

# Prompt — audit accepted verdicts adversarially

A judge's rejections are cheap to live with; its *acceptances* are what you ship. This
samples them and tries to knock them down. Run it as a periodic audit, not per change.

```
Sample [N] rows from [store] where the verdict is [SAME / accepted / high-confidence].
For each one, your job is to REFUTE it, not to confirm it.

For each sampled row:
1. Read the underlying evidence yourself — the source records, not the judge's summary
   of them. A convincing reason is not evidence.
2. Try to construct one concrete way the two things differ in a way a buyer would care
   about. Check at minimum: unit and basis, duration, tier (private vs group), language,
   what is included and excluded, and whether one is a bundle.
3. Default to refuted. If the evidence is ambiguous, it fails — I would rather lose a
   real match than keep a false one.
4. Output: id, verdict SURVIVES / REFUTED / UNVERIFIABLE, the specific difference you
   found, and the field you found it in.

Then, across the whole sample:
- What fraction survived?
- Which single dimension produced the most refutations?
- Is that dimension something a deterministic gate could enforce before the judge is
  ever consulted? If so, write the gate — the model should not be asked a question that
  plain code can answer.

Do not fix anything. Report.
```

## Why it is shaped like this

**Refute, don't verify.** Asked to check its own work, a model agrees with itself. The
instruction has to invert the incentive, and "default to refuted" is what makes the
inversion real rather than cosmetic.

**Evidence, not the summary.** The failure mode is a judge that reasoned fluently over the
wrong fields; re-reading its reason reproduces the error.

**The last question is the valuable one.** Every dimension that repeatedly produces
refutations is a candidate deterministic gate. In our own system that pattern turned
"private versus group" from a recurring judge error into a plain-code invariant — the
model proposes, the invariant disposes.

**Report, don't fix** — an audit that also edits removes its own baseline.
