<!-- cookbook §14 (agent coordination) · status: Adopting (ledger) / Researching (handoff note) · purpose: The ledger (agents at one time) and the handoff note (one agent over time) -->

# Coordination

Only reach for this when more than one agent can touch the same files or state. A single
agent editing its own repo needs none of it, and coordination you don't need is pure
overhead.

Two mechanisms, on two different axes.

## The ledger — across agents, at one time

`append.sh` + a shared `LEDGER.md`. Independent agents coordinate by writing to a shared,
append-only workspace instead of calling each other. The pattern is a **blackboard
architecture**, from 1970s AI research; knowing the name matters because it tells you the
boundary — see below.

Conventions that made it work in production (two agents, one codebase, one week, zero
conflicts):

- **Numbered, append-only entries**, header `## [n] YYYY-MM-DD FROM → TO — title`, where TO
  is the agent the requirement is *for*.
- **A status line** (`open` / `answered` / `closed`) as the only thing ever edited in place.
- **Replies are new entries** (`re: [n]`), never edits to old ones.
- **Concurrency is enforced, not requested**: `append.sh` takes a lock and verifies the
  hash you read when composing. If the file moved under you, your write is *discarded* —
  re-read and retry. Never resolve a conflict by overwriting.
- **Interface changes are raised as change requests and ratified**, never coded straight
  into another agent's territory. Architecture Decision Records applied to agent boundaries.

**The boundary — do not overapply.** Graph orchestration (fan-out, pipelines, DAGs) is
right when one conductor owns a decomposable task inside one runtime. A blackboard is for
what graphs cannot do: long-lived peer agents across sessions, machines and owners, with a
human in the loop. Use both, each at its layer.

## The handoff note — one agent, across time

`HANDOFF.md.template`. The complement: the ledger coordinates agents with each other, the
handoff note coordinates a session with its own successor.

- **Under 30 lines.** It is a note, not a transcript.
- **Overwritten, never appended** — it describes current state, not history.
- **Read first on resume**, ahead of git log: it carries the previous session's *intent*,
  which nothing else records.
- **Stale if its date predates the last commit** — then distrust it loudly rather than
  quietly following it.
- **Decisions and dead ends, not narrative.** "Tried X, broke Y, use Z" is the gold
  standard line; rebuilding that from a diff costs far more than writing it down.
- Personal session state — git-ignore it.

Status is Researching because it hasn't yet run across enough sessions here to claim more.

## The acceptance gate underneath both

What actually makes parallel agents safe on one codebase is not the messaging — it is that
both answer to the same executable checks. Any agent's change that flips a ruled golden
fails, regardless of which agent made it. Coordination prevents collisions; the checks
prevent damage. See `../checks/`.
