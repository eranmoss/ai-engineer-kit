<!-- cookbook §7 (from cookbook to enforced standard, onboarding) · status: Adopting · purpose: The 30-second new repo: what it is born with, and why each piece is there -->

# Scaffold

```bash
./scaffold/new-repo.sh ~/work/my-service          # a normal repo
./scaffold/new-repo.sh ~/work/my-service --shared # plus the bulk-staging guard
```

§7's claim is that a new repo takes about thirty seconds and is compliant from its first
commit. This is that claim, made runnable. The reason it exists is step 3 of the four-layer
move: *decide, instruct, enforce, measure*. Instruction files nudge; only a check that runs
without being asked guarantees. If compliance is a chore somebody performs per repo, it
decays; if the repo is born with it, it is the default.

## What the new repo is born with

| File | Comes from | Why |
|---|---|---|
| `CLAUDE.md` | `baseline/CLAUDE.md`, verbatim, plus a repo-specific stub | The instruct layer. Carries a `BASELINE v<n>` stamp so the copy can be found later. |
| `verify.sh` + `Makefile` | `scaffold/template/` | One command, one verdict. Layers: baseline stamp, tracked secrets, hook fixtures, tests. |
| `.github/workflows/verify.yml` | `scaffold/template/` | The enforce layer. Inert until you make it a required status check. |
| `.claude/settings.json` | `settings.example.json`, hooks stripped unless `--shared` | Deny-list on secret-shaped files. |
| `.gitignore`, `.env.example` | `scaffold/template/` | Secrets are vault-referenced; the example file names the keys, never the values. |
| `.claude/hooks/` + fixtures | `hooks/`, only with `--shared` | Blocks bulk staging where several sessions commit at once. |

Everything except `scaffold/template/` is **copied from the kit at scaffold time**. This
script owns the layout and none of the content, which is the §7 rule applied to itself: one
source of truth per rule, or the scaffold becomes a second place the baseline lives.

## The guard is opt-in, and that is deliberate

`--shared` is off by default. The bulk-staging guard exists because two sessions committing
in one tree cost real work three times in a week, but in a repo with one committer it can
only ever fire wrongly, and a guard that cries wolf gets disabled. Then you have neither the
guard nor the rule. Take it when the condition it protects against is true.

## Then the copies drift, and that is expected

A copied baseline goes stale silently, which is the honest cost of templating. The answer
is not to stop copying, it is to make staleness visible:

```bash
./checks/baseline-version.sh ~/work/*/    # who is behind, and by how much
```

Bump `BASELINE v<n>` in `baseline/CLAUDE.md` when the baseline changes, and the sweep names
every repo that owes a pull-forward. Run it at the bi-weekly refresh (§15). Right now it
reports that no repo in this workspace carries a stamp at all, which is the correct answer
and the first thing to fix.

## When to stop using this

When the team is large enough that template drift is a real risk, the managed/enterprise
policy layer sits above project files and applies to everyone without a copy existing at
all. Until then, template plus version-check is simpler and enough.
