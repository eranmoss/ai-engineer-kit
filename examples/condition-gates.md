<!-- cookbook §9.7 (validating LLM-as-judge systems) · status: Adopting · purpose: Real row — a fluent judge, a wrong verdict, and the plain-code gate that now prevents the class -->

# Example — the judge was articulate and wrong

One row from the verdict store, before the gate existed.

**PartnerCo product:** `Sagrada Familia and Park Güell — Private Tour`
**Second supplier's product:** `Sagrada Família & Park Güell: Guided Tour with Transport`
**Verdict:** `SAME` · source `judge-v2`

The judge's own reason:

> *"Both are guided combo tours of Sagrada Familia + Park Güell with skip-the-line entry
> and transfer between sites; no material difference shown."*

Read it on its own and it is persuasive. Every clause is true. It enumerates the shared
attributes carefully — venues, skip-the-line, transfer — and concludes from their overlap.

What it never mentions is the word in the PartnerCo title: **Private**. One product is a private
tour, the other is a group departure. For a buyer that is most of the price difference and
much of the reason to choose one.

## Why the failure is structural, not a one-off

The model compared what it was shown, and nothing made *tier* a dimension that had to be
resolved before an equivalence claim was allowed. Fluency is not the safeguard people
assume: the more articulate the reasoning about shared attributes, the more convincing an
omission becomes.

## The correction, and the gate

The row now reads:

```
verdict : COMPARABLE
source  : user-ruling
reason  : [user ruling 2026-08-15] Private vs group tour is never SAME — comparable at
          best. Was: SAME (judge-v2 missed the tier; its reason claimed no material
          difference).
```

But the ruling was not left as a corrected row. It became a deterministic invariant over
*every* verdict, present and future:

> zero `SAME` verdicts where exactly one side's title states `private`

Run against the whole store it immediately surfaced ten more instances of the same class,
including a Barcelona "Luxury Private Tour" matched SAME to a group departure. One
human judgment, applied everywhere, at zero marginal cost.

## The generalisation

**Facts that make a verdict impossible belong in plain code, not in a prompt.** Asking a
model to remember a hard constraint on every call is asking it to be reliable at something
a two-line query is perfect at. The division of labour that works:

- the model proposes — it reads evidence and forms a judgment,
- the invariant disposes — it refuses judgments that contradict a stated fact.

And the corollary the audit taught: when the same dimension keeps producing corrections,
stop correcting rows and write the gate.
