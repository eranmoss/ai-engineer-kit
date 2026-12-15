<!-- cookbook §2 (model selection & routing) · status: Adopting · purpose: Measured — one parameter, 10x the output tokens, and a failure mode it also removed -->

# Example — 282 tokens to say 27 tokens' worth

Measured on a tagging call in a production pipeline: classify one product into a controlled
vocabulary. Small, bounded, high-volume — tens of thousands of calls.

| | completion tokens |
|---|---|
| cheap model, default reasoning | **282** |
| same model, same prompt, `reasoning_effort: minimal` | **27** |

Same model, same prompt, same answer quality on the task. The other 255 tokens were
hidden reasoning the task never needed, billed at output rates on every call.

## The part that is not about cost

The default did not merely cost more — it **failed**. Hidden reasoning consumed the
completion budget, so calls hit `finish_reason: length` and returned empty responses. The
pipeline logged those as model errors, which is where the investigation started; the price
was found second.

That is the shape worth remembering: an unset routing parameter presented itself as an
intermittent reliability bug, not as a bill.

## What it did to the whole job

Combined with tiering — extraction and classification on the cheap model, the price-blind
judge on the strong one — the content build went from about **$9 per city to $1–2**, an
80–85% reduction with no measured quality loss on the internal benchmark.

## The generalisation

**Set reasoning effort explicitly on every cheap-tier call.** The default is tuned for
hard problems; most production traffic is bounded classification and extraction, where
deliberation is pure waste. Never leave it implicit and never assume the default is
neutral — on this workload the default was a 10× multiplier *and* an error source.

The broader routing rule, of which this is one instance: prototype on the strongest model
to establish a quality ceiling, then push each task down to the cheapest model *and the
cheapest settings* that still pass eval. The saving lives in the settings as much as in
the model choice.
