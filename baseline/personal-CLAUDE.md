<!-- cookbook §7 (agent config files) · status: Adopting · purpose: The ~/.claude/CLAUDE.md starter: personal preferences, never shared rules
     Copy to ~/.claude/CLAUDE.md. It is yours: never committed, never reviewed,
     never part of the baseline. Obsolete when: nothing here differs from how the
     tool already behaves. -->

# Personal preferences

Loaded on every turn of every project, so the budget is the same as any steering file:
if a line does not change behaviour, delete it.

## What belongs here, and what does not

This file is for preferences that are **yours and only yours**. The test is simple: if a
teammate cloning the same repo would need the rule too, it is in the wrong file. Put it in
the repo's `CLAUDE.md`, or in the baseline if it holds everywhere.

Wrong file, every time: project commands, architecture, secrets policy, git safety.
Those must reach whoever clones the repo, and this file never leaves your machine.

## Delete what does not apply. Keep it under 20 lines.

- Answer at the length the question deserves. No preamble, no summary of what you just
  did unless I asked for one.
- Tell me when you are unsure. A stated doubt is useful; a confident wrong answer costs
  me an hour finding out.
- Show me the command you ran and its real output, not a paraphrase of it.
- Ask before you install anything globally.
- I read diffs, not descriptions of diffs.

## Precedence, if a rule seems to be ignored

More specific wins: enterprise policy → the repo's `CLAUDE.md` → this file →
`CLAUDE.local.md` → auto-memory. Run `/memory` to see which files actually loaded and in
what order, before assuming the rule is at fault. Most "it ignored my rule" turns out to
be a file that never loaded, or a rule too vague to act on.
