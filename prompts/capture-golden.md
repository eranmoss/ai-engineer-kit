<!-- cookbook §9.6 (golden rulings) · status: Adopting · purpose: Turn a bug you just found into a permanent test, before fixing it -->

# Prompt — capture a golden before you fix

Use the moment you find something wrong in a model-driven system. The rule is that the
check goes in *first*: a fix without one is a fix you will make again.

Copy, replace the bracketed part, paste:

```
I found this wrong in [system]:

  [paste the wrong output — the row, the verdict, the rendered claim, the screenshot text]

What it should be, and why: [one or two sentences of your actual judgment]

Before fixing anything:

1. Name the class this belongs to, not just this instance. What is the general rule
   my judgment implies?
2. Write the cheapest check that would fail on this input today and would keep failing
   if the class came back. Try, in order:
     a. a SQL invariant over stored output,
     b. a fixture assertion keyed by stable identity (never a row id or line number),
     c. a page-level assertion if the error only exists in what the user sees.
   Say which tier you chose and why the cheaper one was not enough.
3. Run the check and show me it FAILS right now. A check that passes before the fix is
   testing nothing.
4. Only then fix the cause, and show the same check passing.
5. Tell me what this check does NOT cover, so I know what I am still trusting.

If my judgment is ambiguous or you would have to guess at the general rule, stop and ask
me instead of inventing the rule.
```

## Why it is shaped like this

**Step 3 is the one people skip.** A golden written after the fix usually passes for the
wrong reason, and nobody notices until the class returns. Watching it go red first is the
only proof it tests what you think.

**Step 1 stops one-off patches.** The instance is "this verdict is wrong"; the class is
"a private tour must never be SAME as a group tour". Only the class is worth a check.

**Step 5 is honesty about coverage** — a green suite is not a correct system, and saying
so out loud keeps the suite from being read as more than it is.

**Ambiguity goes back to the human.** A golden encodes a ruling; a guessed ruling is a
fabricated standard that everything afterwards is measured against.
