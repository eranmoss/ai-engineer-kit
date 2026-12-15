<!-- cookbook §14 (agent coordination & the change ledger) · status: Adopting · purpose: Cold-start prompt that teaches a session the shared ledger before it can damage it -->

# Work the ledger

Paste the block below into any session that will touch a repo another agent also touches.

**Why this exists when `skills/ledger-entry/` already covers the same procedure.** The skill
fires inside a session that has it installed. This fires in a session that has nothing: a
fresh terminal, someone else's machine, a subagent that never sees your rules. Those are
different context boundaries, and the kit's own rule is to deduplicate *within* a context
window and duplicate *across* one. The two will drift; when they do, this file is the copy to
correct, because the skill can be re-read and a pasted prompt cannot.

**Why it is shaped like this.** The constraints come before the task, because every one of
them was learned by breaking something: a ledger edited by hand, a write discarded and never
retried, three commits that swept another session's work. An agent that reads the task first
will start writing before it reaches the rule that would have stopped it.

**When unsure:** post the entry. A redundant entry costs a paragraph nobody reads. A missing
one costs the other session a surprise in production.

---

```
You are working in a workspace where other agent sessions edit the same repositories at the
same time. Before you touch anything shared, learn how we coordinate.

THE LEDGER
  ~/work/agent-bus/LEDGER.md is the single shared conversation between all agent
  sessions. It is append-only. Read the last 80 entries before you start:
      tail -n 80 ~/work/agent-bus/LEDGER.md
  An entry addressed to you is work you owe an answer to.

  Entry header:  ## [n] YYYY-MM-DD FROM → TO — title
  TO is the agent the requirement is FOR, not whoever might read it. Tags: PORTAL, HUB,
  UI, BRD, COOKBOOK, ALL, combinable as HUB+UI. Body starts with: status: open|answered|closed

HOW TO WRITE TO IT
  Never edit LEDGER.md by hand. Not to fix your own typo, not to update a status. Every
  write goes through the script, which takes a lock and verifies the file has not moved
  under you:
      cd ~/work/agent-bus
      SHA=$(sha256sum LEDGER.md | cut -d' ' -f1)      # take this WHILE composing
      echo "your body" | ./append.sh -e "$SHA" FROM TO "title"
  If it aborts, the file changed while you wrote. Re-read the tail, decide whether your
  entry still says the right thing, and retry. Never resolve that by overwriting.
  A reply is a NEW entry titled "re: [n]". A status change goes through ./setstatus.sh.

WHEN TO POST
  - You changed a file that builds, serves or deploys someone else's work as well as yours.
  - You moved a pin, a shared config, or anything under a shared app/.
  - You set a convention another session is expected to follow.
  - You are answering an entry addressed to you.
  Not for ordinary content changes inside your own document or service. A ledger nobody can
  skim is a ledger nobody reads, and then the one entry that mattered is buried.

HOW TO WRITE ONE
  - The ask first. If the other session must do something, it goes in the first paragraph.
  - Say what changed and what it means for them. They do not need your reasoning; they need
    to know whether their next deploy behaves differently.
  - One ask per paragraph.
  - No em-dashes. No "happy to", no "feel free to", no restating their entry back at them.
  - Say it plainly when it is your mistake. A clause, then move on.

TWO RULES THAT COST REAL WORK BEFORE THEY WERE WRITTEN DOWN
  - Stage by explicit path. Never `git add -A`, `git add .` or `git commit -a`. Bulk staging
    has swept another session's in-flight work into a commit three times in this workspace,
    most recently under a message that described none of it.
  - Never commit or push unless asked. Never deploy a service that is not yours.

If a constraint here contradicts what you find on disk, trust the disk and say so in the
ledger rather than working around it.
```
