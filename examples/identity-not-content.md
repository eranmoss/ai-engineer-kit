<!-- cookbook §9.7 (validating LLM-as-judge systems) · status: Adopting · purpose: Real numbers — what keying a verdict by content instead of identity cost -->

# Example — 5,472 contradictions from one key choice

A verdict is a claim about two products: *is PartnerCo product X the same as competitor
product Y?* The store keyed that claim like this:

```
UNIQUE (scope, sig)      where  sig = sha1(normalised_title | offer_spec_json | unit)
```

`offer_spec` is itself produced by a model, per scope, and re-derived on every extract.

## What that guaranteed

The same real-world pair gets a **different key in every scope, and a different key after
every re-extract**. So the cache never collides, each run buys a fresh coin-flip from the
judge, and both answers persist side by side. Measured on the store:

- **5,472** pairs carrying contradictory verdicts across scopes
- **4,693** of them hard contradictions — DIFFERENT in one place, SAME or COMPARABLE in another

A named case: the Universal Orlando 14-day ticket, judged **DIFFERENT** under the
`orlando` scope and **COMPARABLE** under `tampa_fl`. Same two products, same day, two
opposite published answers, both "verified".

None of this was model error. The schema made the contradiction *representable*, and at
that volume it was inevitable.

## The fix, and the shape of it

```
PRIMARY KEY (city, partner_ref, comp_supplier, comp_ref)
```

The key is now the two things being compared — the only attribute of the claim that does
not change when a model re-describes them. Content hashes did not disappear; they moved to
a `content_hash` column used *only* to detect staleness, which is the job they were
always right for.

Afterwards the archive of ~5,000 legacy rows contains **zero** duplicate keys — not
because they were cleaned up, but because the key no longer permits them.

## The generalisation

**Never key a fact about entities by a description of those entities.** Descriptions are
regenerated, re-normalised, re-modelled; identities are not. If your key contains anything
a model produced, you have a store that can hold two answers to one question and no way to
tell which is current.

The same failure appears anywhere findings are keyed to something disposable — audit
notes keyed to CSV line numbers that a rebuild invalidates, review findings keyed to
screenshots of one deploy. In every case the fact survives and the key does not, so the
fact becomes unverifiable. Hence the principle: **no identity, no validation.**
