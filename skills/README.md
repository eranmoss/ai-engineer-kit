<!-- cookbook §7 (don't confuse the four mechanisms) · status: Adopting · purpose: The skills every developer installs once, and the bar a third one has to clear -->

# Skills baseline

A skill is a **task-scoped capability the agent loads on demand**. It is the one config
mechanism that costs almost nothing per turn, which is exactly why it is the one people
over-produce. The always-loaded part of a skill is its `description`, and that is all.

Install once on day one (§7 onboarding), then forget they exist until one fires:

```bash
./skills/install.sh             # dry run: what would be linked, and where
./skills/install.sh --install   # actually link them into ~/.claude/skills/
./skills/install.sh --list      # what is installed now, and where it points
```

**The installer is a dry run unless you pass `--install`.** These files are read as
teaching material far more often than they are run, and `~/.claude/` is personal: nobody
should acquire two skills on every project they touch because they tried an example.

Symlinks, not copies, so an update to a skill here reaches every machine that installed it
at the next session. The tradeoff is that deleting this repo breaks them; that is the
argument for the repo having a remote, not for copying.

## The baseline is two skills

| Skill | Fires when | Why it is a skill and not a rule |
|---|---|---|
| `ledger-entry` | posting to or replying on the shared agent ledger | Procedure with a right answer, needed a few times a week, wrong twice |
| `golden-ruling` | a human has just ruled on model output | Procedure with three tiers and a choice between them, needed after a review |

Two, and deliberately not more. A skill nobody invokes is a description sitting in every
context window forever, paid for by every turn of every project.

## The bar for a third

All four, or it does not go in:

1. **It is a procedure, not a fact.** Facts belong in the steering file or a rule. A skill
   is a sequence you follow.
2. **It repeats.** Once a month is not a skill, it is a note in the repo.
3. **It has a right answer somebody got wrong.** The value of a skill is that it stops the
   agent inventing a plausible variant of a procedure that already exists.
4. **It is not needed every turn.** Anything needed every turn is a rule, and pretending
   otherwise just hides the cost in the description line.

## Writing one

`skills/<name>/SKILL.md`, frontmatter first:

```yaml
---
name: ledger-entry
description: Post an entry to the shared agent ledger. Use when a change affects
  another session, or when replying to an entry addressed to you.
---
```

Keep `description` under ~200 characters and make it say **when to fire**, not what the
skill contains. It is the only part the model reads before deciding, and it is loaded on
every turn whether the skill fires or not. The body is unbudgeted; put the detail there.
