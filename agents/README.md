<!-- cookbook §4 (agent architecture patterns) · §7 · status: Adopting · purpose: The subagent spec format, and the confidence contract -->

# Subagent specs

A subagent is worth writing when a task repeats often enough that its judgment should be
stable, and when it benefits from a clean context rather than yours.

## The format

Five parts. The two people skip are the two that matter.

**1. `description` — a routing trigger, not documentation.** This is what the orchestrator
matches on, so write it in trigger grammar: *"Use after a diff is ready, before opening a
PR"*, never *"This agent reviews code"*. It is also always-loaded in the agent listing, so
keep it under ~200 characters.

**2. A thesis, in one line.** Give the agent a stance, not a scope. *"A diff with forty
green tests that cannot fail is more dangerous than a diff with none."* A scope tells it
where to look; a thesis tells it what to care about, and the output reads differently.

**3. One falsifiable core question.** *"If the implementation were wrong, would any test in
this diff go red?"* A single testable question beats a checklist: it makes the agent's
output auditable, and you can tell whether it actually answered.

**4. `## What NOT to flag` — do not skip this.** Without a negative spec a reviewer
regresses to style nitpicks and pre-existing issues, and people stop reading it. Every
reviewer should decline at minimum: issues outside the changed scope, anything a linter
owns, and speculation it cannot evidence.

**5. `## Output format`.** Terse by default, verbose on an explicit keyword. One agent with
two output modes beats two agents.

## Confidence is a contract, not decoration

If agents report confidence and an orchestrator merges on it, the scale has to mean
something to both. Ours:

- The agent self-filters: it does not emit findings below its threshold.
- The orchestrator buckets: high confidence acted on, borderline surfaced under a
  `Consider` heading, the rest dropped.
- When two agents flag the same lines with different fixes, a stated precedence decides —
  and never present two conflicting fixes without saying which to apply.

**Calibrate the threshold; do not inherit one.** A self-reported number that has never been
checked against ground truth is a number, not a control. Take a small labelled corpus,
measure precision at candidate cutoffs, and set it from the curve. The cookbook is explicit
about this for LLM judges (§9.7); an agent scoring its own findings is the same problem.

## Duplication is expected here

Subagents run isolated: they never see your rules or steering file. So an agent spec may
repeat rule content, and often must. Deduplicate *within* a context window, duplicate
*across* context boundaries — then guard the copies against drift with a check, since the
real failure is someone editing one of several near-identical specs and silently dropping
an invariant the others still rely on.
