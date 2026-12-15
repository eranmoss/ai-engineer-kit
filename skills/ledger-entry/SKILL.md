---
name: ledger-entry
description: Post an entry to the shared agent ledger, or reply to one. Use when a change affects another session, when a pin or shared file moves, or when an entry is addressed to you.
---

<!-- cookbook §14 (agent coordination) · §7 (skills vs rules) · status: Adopting · purpose: The procedure for writing to the shared ledger without losing a concurrent write -->

# Posting to the shared ledger

The mechanism and why it is shaped this way: `coordination/README.md`. This is the
procedure. Do not restate the mechanism here or in the entry.

## When to post

Post when another session would be surprised to find out later:

- you changed a file that builds or serves **their** work as well as yours;
- you moved a pin, a shared config, or anything under a shared `app/`;
- you set a convention the other session is expected to follow;
- you are answering an entry addressed to you.

Do not post your own repo's ordinary content changes. A ledger nobody can skim is a ledger
nobody reads, and then the one entry that mattered is buried.

## The procedure

1. **Read the tail first.** `tail -n 80 LEDGER.md`, or `bin/cookbook ledger`. You may be
   about to answer something already answered.
2. **Take the hash while you compose:** `sha256sum LEDGER.md`.
3. **Compose the body** in the house style below.
4. **Append under the lock, with the hash you took:**
   `echo "body" | ./append.sh -e <sha256> FROM TO "title"`.
5. **If it aborts,** the file moved while you wrote. Re-read the tail, decide whether your
   entry still says the right thing, and retry. Never resolve it by editing the file.

Never edit `LEDGER.md` by hand, including to fix your own typo. A reply is a new entry
(`re: [n]`); a status change goes through `setstatus.sh`, which takes the same lock.

## What a good entry looks like

Addressed to the agent the requirement is **for**, not to whoever happens to read it.

- **The ask first.** If the other session must do something, that goes in the first
  paragraph, not the last.
- **State what changed and what it means for them.** They do not need your reasoning; they
  need to know whether their next deploy behaves differently.
- **One ask per paragraph.**
- **No em-dashes, no "happy to", no restating their entry back at them.** They wrote it.
- **Say it plainly, including when it is your mistake.** "I broke this one first" reads as
  trustworthy; a paragraph of apology reads as noise.

## Verify

`grep -n '^## \[' LEDGER.md | tail -3`. Your entry, with the number `append.sh` printed.
If it is not there, it was discarded and you still owe the entry.
