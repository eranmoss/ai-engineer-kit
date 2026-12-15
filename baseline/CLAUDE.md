<!-- BASELINE v3 · cookbook §7 (agent config files) · §9.9 (destructive operations) · status: Adopting · purpose: The steering file every repo starts from
     Copy to a repo root as CLAUDE.md, then add the repo-specific half below the line.
     Obsolete when: a second coding agent is in use — promote to AGENTS.md and make
     CLAUDE.md a one-line import of it (§7). -->

# Working agreements

Budget: this SHARED half stays under 50 non-blank lines so the repo-specific half below the divider fits inside §7's ~150-200-line ceiling for the whole file. It is read on every turn, so a line that
does not change behaviour is a line that costs you all day. Adding is guilty until proven
innocent: if something goes in, say what comes out.

## Counter-tendencies

These correct known model defaults, not general good practice. Re-check them when the
model changes — they are model-specific, and they expire.

- Do only what was asked. No unrequested improvements, no adjacent refactors while fixing
  a bug, no new abstraction until the third repetition.
- Comments say **why**, never what. Never write a comment that narrates the next line, or
  addresses the reviewer rather than the next reader.
- If you cannot verify a claim, say so. "I could not check X" beats a confident guess, and
  a test that was not run is not a passing test.
- Match the surrounding code's idiom before importing your own.

## Secrets

Every secret lives in Azure Key Vault `kv-devtest` and is referenced from there.
Never hardcode one, never commit a real `.env`, never paste a value into a commit, log or
PR. Local `.env` files are git-ignored dev mirrors.

## Repository boundaries

- Services talk over HTTP only. Never share code across repos by import; vendored copies
  are synced by hand and never symlinked.
- **Stage by explicit path.** Never `git add -A`, `git add .`, or `git commit -a` — other
  sessions work these repos at the same time and bulk staging sweeps their in-flight work
  into your commit. (Enforced by `hooks/guard-shared-staging.sh` where installed.)
- Commit when work is done; never push without being asked.

## Permissions

Never allow-list an outward or irreversible operation (`git push`, `terraform`,
`deploy.sh`, `az keyvault secret set`, `psql`, `az containerapp`). The prompt is the
control; allow only read-only forms (`terraform plan`, `az containerapp show/logs`).
Checked by `checks/settings-audit.sh` where the kit is installed.

## Before you act

- Irreversible, outward-facing or costly actions — deploys, `terraform apply`, pushes,
  schema changes, paid model runs — need explicit approval each time, unless this repo's
  own rules say otherwise in writing.
- State the cost and the runtime before a paid run, grounded in a real measurement rather
  than an estimate you cannot defend.

## Destructive operations

- Code that deletes must prove, in code, that its target is under `/tmp` or a directory
  it created this run. `dirname()` of anything is never a deletion target.
- Never silence a destructive call (`ignore_errors`, `2>/dev/null`, `|| true`). A deletion
  that cannot report itself is one nobody authorised.
- New delete/move/overwrite code runs against a scratch copy first, with fixtures
  including the near-miss. A dry run against real data is not a dry run.
- On suspected loss: STOP. Read-only assessment before any recovery; recovery that
  writes can destroy the evidence it needs.
  (These rules cost a full workspace on 2026-08-20. The long form is in the workspace
  CLAUDE.md.)

## No fix without its check

Every bug fixed gets a permanent, executable check in the same change. A rule written in
prose is a nudge; only a test or a hook is a guarantee. If you cannot check it, say that
in the commit rather than implying it holds.

---

<!-- REPO-SPECIFIC — replace everything below.
     Include: the exact build/test/lint commands (highest-value section by far), a short
     project map, the conventions that differ from language defaults, and a do-not-touch
     list. Link to docs; do not paste them. -->
