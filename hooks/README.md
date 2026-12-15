<!-- cookbook §7 (enforce layer) · status: Adopting · purpose: When to use a hook, and the three decisions each one must state -->

# Hooks

The enforce layer. A written rule nudges; a hook is the only thing that guarantees.

## What belongs here

A hook, not a rule, when the cost of a miss is high and the check is mechanical: bulk
staging in a shared repo, a secret about to be written, a destructive command. If a rule in
prose would be enough, use the rule — it is cheaper to read and cheaper to change.

Never write a hook for something a linter, formatter or CI job already owns.

## Three decisions to make once, per guard, in writing

**allow / ask / deny.** Not binary. Route detectors with an irreducible false-positive rate
to `ask` — a human confirms rather than being blocked. Reserve `deny` for the ones you
trust: a secret scanner that fires on test fixtures should ask; bulk staging should deny.
A guard that cries wolf gets disabled, and then you have neither the guard nor the rule.

**Fail open or fail closed.** State it, and say why. `guard-shared-staging.sh` fails *open*
when `jq` is missing, because a missed block there is a recoverable git mistake and a
blocked engineer is not. A secrets guard should fail *closed* — the cost of a miss is
unbounded. The default of "whatever the script happens to do on error" is not a decision.

**What makes it obsolete.** Write it in the header. A guard protecting a pattern you
abandoned costs trust every time it fires, and nobody deletes a hook nobody understands.

## The guard cannot be editable by what it guards

An agent that can rewrite its own hooks has suggestions, not guarantees. Protect
`hooks/` and the settings that wire them — treat an edit to either as `ask` at minimum.
This is the corollary to "an instruction file nudges, CI guarantees": a guarantee the
subject can edit is not one.

## Every hook ships with fixtures

`tests/run-all.sh` runs them; the fixture format is documented in its header. Required
coverage — all three, or the guard is theatre:

1. one input it must **allow**,
2. one input it must **block**,
3. every adversarial shape its own matching could get wrong — quoted forms, combined
   flags, commands after a separator, and the near-misses that must *not* fire.

This is the cheapest rung of the eval pyramid: no model call, millisecond runtime, and the
label is an exit code. It is golden rulings for deterministic code.

**It earns its keep immediately.** The first version of `guard-shared-staging.sh` stripped
quotes globally and therefore blocked `git commit -m "a message mentioning -a"` — a
perfectly innocent commit. Fixture 09 caught it before the hook was ever installed. That is
the entire argument for this discipline in one example.

## Installed

| Hook | Event | Decision | Fails |
|---|---|---|---|
| `guard-shared-staging.sh` | PreToolUse · Bash | deny | open |

Wire it in `.claude/settings.json`; see `../settings.example.json`.

## The guards (October 2026)

| Guard | Fires on | Decision | Fails |
|---|---|---|---|
| `guard-confidential` | any read, list or write under the confidential store (`~/confidential-store`, `~/.claude/confidential-paths`) | deny | closed |
| `guard-destructive` | a recursive delete, reset, clean or destroy outside the temp directory; a script that writes a silenced delete or `rmtree(dirname(...))` | ask; deny when silenced | open |
| `guard-push` | `git push` in any spelling, unless `PUSH_OK=1` | ask | open |
| `guard-secrets` | a key-shaped value written to a file; a long password/token assignment | deny; ask | closed |
| `guard-self` | an edit to a guard, to a settings file that wires one, or to the managed settings | ask | open |
| `guard-shared-staging` | bulk `git add` in a shared repository | deny | open |

Install with `bin/cookbook enforce` (user level) and `sudo bin/cookbook enforce --managed` (the file no project or user setting can override). 52 fixtures across the six; `hooks/tests/run-all.sh` runs them.
