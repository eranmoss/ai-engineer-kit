<!-- cookbook §7 (agent config files) · status: Adopting · purpose: How to classify, budget and place rules by token cost -->

# Rules

Modular instruction files loaded from `.claude/rules/`. They extend `CLAUDE.md` without
bloating it.

## Classify by cost, not by topic

The useful question about a piece of config is *when does it cost tokens*, because that
decides where it belongs. Four classes:

| Class | Loaded | Cost |
|---|---|---|
| **Always-loaded** | steering file, and rules with no `paths:` | every turn, forever |
| **Path-scoped** | rules with `paths:` frontmatter | every turn once a matching file is touched |
| **Invoked-only** | skills, subagents | nothing per turn — but a skill's *description* is always-loaded |
| **Hook** | scripts on tool events | nothing, unless it prints |

When a file is over budget, the remedy is to move it down a class — not to delete the
content and not to "trim a bit". Content that does not earn its per-turn cost belongs in a
path-scoped rule, in an agent, in a hook, or nowhere.

## Budgets

- Each always-loaded rule: **under 30 lines**.
- All always-loaded content together (steering file + unscoped rules): **under ~1,000
  tokens**; treat 1,500 as the failure line.
- A skill's `description`: **under ~200 characters** — it is always-loaded even though the
  skill body is not.
- Path-scoped rules are *not* free. A glob like `**/*.ts` matches almost always, which
  makes that rule always-loaded wearing a disguise. Scope narrowly or accept the cost
  knowingly.

Measure with a line count, not a feeling: `grep -cv '^[[:space:]]*$' file.md`.

## Where a rule goes when two layers could hold it

Deduplicate **within** a context window; duplicate **across** context boundaries.

- If a hook enforces it, no rule states it.
- If the steering file states it, no rule repeats it.
- If a skill covers it, no rule repeats it.
- **But subagents run isolated and never see your rules**, so an agent spec may — and often
  must — repeat rule content. Guard those copies against drift with a check rather than
  trying to share them.

The unit of deduplication is the context window, not the repository. When two layers could
express a rule, the higher-cost layer loses.

## Writing one

No frontmatter means always-loaded. Scope it whenever you can:

```yaml
---
paths:
  - "src/connectors/**"
---

# Connector rules
- Normalize to the canonical schema; never leak raw supplier fields upstream.
```
