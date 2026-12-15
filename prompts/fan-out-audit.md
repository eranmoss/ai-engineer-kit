<!-- cookbook §4.7 (agent-directed development) · status: Adopting · purpose: Audit a system you no longer trust, with parallel reviewers -->

# Prompt — fan out an audit you cannot do by reading

Use when a system has grown past the point where one pass can hold it: too many rules,
too many surfaces, no idea which findings are real. This is the shape that turned a
"validation is impossible" complaint into a worklist in an afternoon.

```
I need an audit of [system]. I cannot review it by reading — it is too large and I no
longer know which parts to distrust.

Run these in PARALLEL, one reviewer each, each returning a structured report and no fixes:

  1. [surface A — e.g. the server/UI layer]  : what does the user actually see, and where
     does the displayed claim diverge from the stored data?
  2. [surface B — e.g. the pipeline]         : what writes what, in what order, and where
     can two things write the same fact?
  3. [surface C — e.g. the data build]       : what makes this artifact, and what makes it
     non-deterministic between runs?
  4. the paper trail                          : read every audit, log and doc; produce the
     error taxonomy and mark each class fixed / partially fixed / open.

Each reviewer must give me, for every finding:
  - the specific failure, with file:line or a query that shows it,
  - whether it is live today or historical,
  - what class it belongs to.

Then, centrally: merge them, drop anything that is not reproducible now, and rank by
"how many findings share this root cause". I want the small number of structural causes,
not the long list of symptoms.

Finally, for the top causes: what permanent check would have caught this class
automatically, and what would it cost to add?
```

## Why it is shaped like this

**Parallel, isolated, structured.** Reviewers that cannot see each other cannot converge
on one narrative, which is the point — you want independent readings, then a merge.

**Root causes over symptoms.** A 20-item defect list is unusable; "five structural causes,
each producing many symptoms" is a plan. Ranking by shared root cause is what performs
that collapse.

**No fixes during the audit.** A reviewer that edits destroys the baseline it was
measuring, and you can no longer tell what was true when you started.

**The last question converts the audit into durable value.** Findings decay; the checks
they justify do not — that hand-off from audit to check is the whole return on the
exercise.
