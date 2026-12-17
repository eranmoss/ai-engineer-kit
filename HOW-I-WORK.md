# How I work

I build systems by directing coding agents. This page is how I actually do it: what I decide, what a
machine checks, what I leave to the agent, and what went wrong along the way. The
[cookbook](document/00-ai-native-engineering-cookbook.md) says what a team should do; this says what I do.

*Draft, 17 December 2026. Written by Claude from my settings, repos and notes. The points I still have to
confirm are listed at the end.*

**The short version**

1. [Evaluation-Driven Systems](#1-evaluation-driven-systems): decide how the result will be judged, then build it.
2. [Requirements first](#2-requirements-first-validated-before-any-code): nothing goes to a coding agent until the requirement is written, tested against reality and agreed.
3. [Small steps with proof](#3-how-a-piece-of-work-runs): stop after each one, show evidence, then go on.
4. [Rules for what cannot be undone](#4-what-a-rule-enforces-and-what-i-leave-to-judgment), judgment for the rest.

---

## 1. Evaluation-Driven Systems

> Systems where improvements can be measured, regressions caught, uncertainty kept rather than guessed
> away, and decisions reproduced.
>
> *From my article "One tour, 62 listings"*

Coding agents cut the cost of building. They do not cut the cost of knowing whether the result is right.
So the slow part of the work has moved, and my time moves with it:

| It used to be | Now it is |
|---|---|
| Time to write the code | Time to validate it |
| How many developers | How much can be evaluated |
| Reviewing the implementation | Verifying the behaviour |

An Evaluation-Driven System is designed from its evaluation outward. The way it is judged is part of the
design, exists before the feature does, and stays on for the life of the system.

### The loop

```
define good  →  build the judge  →  check the judge  →  build the thing  →  measure  →  keep or drop
     ▲                                                                                      │
     └───────────── every failure found in use becomes a new case ──────────────────────────┘
```

### The rules I hold to

**Before building**

1. **Say what good means, in numbers.** The measure, the target, and a failure line under which the change
   is not adopted. All three are written before the first result is seen.
2. **People make the reference.** Experts in the subject rule on real cases. My own rulings are left out of the
   score, because I also design the rules being scored.
3. **Check the judge first.** Ask it the same question several times. If its answers move, that movement is the
   noise, and any gain smaller than it is not a gain.

**While building**

4. **Score for free before paying.** Every model answer is kept, so a rule change is scored on stored answers
   first. Running the same input again should cost nothing.
5. **Change one thing at a time.** Each stage has to show that it earns its cost.
6. **A check must be able to fail.** A new test has to fail on the old code and pass on the new. Passing both
   proves nothing.
7. **The builder does not approve its own work.** A different agent reviews, and a person decides.

**When reporting**

8. **Say whether a figure is in-sample or fresh.** One set of my rules scored 81% on the cases they came from and
   72% on fresh runs. Both were true. Only the second one was useful.
9. **Show the count, not only the percentage.** "68 of 74" tells the reader how far to trust the 92%.
10. **Stamp every result with the version that made it,** and never mix versions in one count.
11. **Keep "can't tell" as an answer.** An unknown is recorded as unknown, never filled in.

### The same idea at three sizes

| What is being built | What "evaluated" means |
|---|---|
| An AI system that makes judgments | Expert reference set, noise measured, one held-out set opened only at milestones |
| A normal product feature | Each use case carries its own test; money and access rules are checked with generated inputs and planted bugs |
| One change by a coding agent | Built is not the same as verified: all tests pass, and at least one fails without the change |

---

## 2. Requirements first, validated before any code

An agent builds what it is told, quickly and convincingly. If the requirement is wrong, I get the wrong thing
sooner, with passing tests. That makes the requirement the cheapest place to find a mistake, and the place
where my time is worth most. It is also where evaluation starts: **a requirement is finished when it says how
it will be tested.**

### Invest: write it down

1. **Find the real problem.** What is asked for is often a symptom. "Remove the duplicate listings" turned out to
   mean "these products have no shared identity", which is a different system.
2. **Read the source material.** Contracts, manuals, templates, e-mails. Keep what a source says apart from what I
   inferred, and cite the source.
3. **Write use cases, all in one shape.**

   | Field | What it holds |
   |---|---|
   | Actor and goal | Who, and what they came to do |
   | Starts when | What sets it off |
   | Steps and result | What happens, and what is true afterwards |
   | Rules | What must always hold, including what must never happen |
   | Test | Given, when, then: written now, not after the code |

4. **List the assumptions.** For each: how sure I am, what breaks if it is wrong, and how to find out. When one
   cannot be checked, choose the design that survives either answer.
5. **Say what is out of scope,** and what belongs to a later phase.

### Validate: try to prove it wrong

| Question | How I check it |
|---|---|
| Is this how the work is really done? | Someone who does the work reads the use cases and comments under each heading |
| Is the assumption true? | Measure it on real data before designing on top of it |
| Will the flow make sense to a user? | A clickable version they can try, with nothing behind it |
| Does only the client know? | It goes back as a numbered open question |
| Can it be tested? | If I cannot write the test, the requirement is not clear yet |

Questions are sorted by **who can answer them**: the expert, our own data, or the client. Experts get a short list
of specific questions, not the whole document.

### The gate: ready to build

Nothing goes to a coding agent until every line is true.

- [ ] The problem is written in the words of the person who has it.
- [ ] Every use case has its rules and its test.
- [ ] The assumptions it rests on are measured, or marked as a risk I accept.
- [ ] No open question touches this piece. If one does, the piece waits and the rest goes ahead.
- [ ] "Done" is a list of checks, each with how it is checked.
- [ ] Someone other than the author has read it, and their comments are closed.

### Hand over, and keep it true

- The agent gets **one use case at a time**, with its rules and its test. The test is written first and seen to fail.
- The use cases decide **what**; the design decides **how**. If they disagree, the agent stops and asks.
- If building shows the requirement was wrong, the requirement changes in the same piece of work as the code.

### How much is enough

| Size | What I write |
|---|---|
| A small fix | One sentence saying what is wrong, and a test that fails today |
| A feature | One use case with rules and test, and the assumptions behind it |
| A new system | The full set: use cases, assumptions, open questions, and done per phase |
| A throwaway experiment | The question it answers, and the date it gets deleted |

### Where I did not hold to this

On one recent tool, requirements and code started on the same day. The definition of done came three days later,
and the use cases were then revised about fifteen times in four days. The questions behind those revisions could
have been asked before the code.

---

## 3. How a piece of work runs

1. **Goal.** What it is for, what is out of scope, and the rules that apply, in one message.
2. **Steps.** Numbered, each small enough to check. The agent stops after each one with a short report.
3. **Evidence.** Test results, screenshots, timings and cost from a real run. "It should work" is not a report.
4. **What was not checked.** Every report ends with it.
5. **Commit and push only when I say so.**

**Example.** To make a demo safe to run live, the steps were: the scenario, reliability, guest access, the screen
itself, then a full rehearsal. Each step found something the one before could not. The rehearsal, for example,
found that the button to restart a stopped build had ended up at the bottom of the page.

---

## 4. What a rule enforces, and what I leave to judgment

**What can be undone is left to the agent. What cannot be undone is enforced by a rule.** A written instruction is
only a nudge, so anything that must hold gets a check.

### Enforced on my machine today

Checked against the global settings on 17 December 2026.

| Guard | What it stops | State |
|---|---|---|
| `guard-destructive` | Deleting outside the temp folder without asking; hiding a delete's errors | On |
| `guard-push` | Pushing without asking | On |
| `guard-confidential` | Reading or writing the confidential folder | On |
| `guard-self` | Editing the guards or their settings without asking | On |
| `guard-secrets`, on file writes | Writing a key or password into a file | On |
| `guard-secrets`, on terminal commands | Printing all the secrets in the environment | **Off: not connected to terminal commands** |
| `guard-shared-staging` | Committing another session's work by accident | **Off: installed, not connected** |
| Settings deny list | Force push, `terraform destroy`, reading or writing `.env` and key files | On |
| Managed settings file | Starting a session with all permission checks bypassed | **Off: no such file on this machine** |
| Sandbox | The operating system itself blocking the confidential folder | **Off: `bubblewrap` and `socat` not installed** |

The cookbook's front page still lists two of the "off" rows as enforced: printing the environment, and bypassing
permissions. Neither is, on this machine.

### Left to judgment, with instructions

- Look for a good open-source tool before building one.
- Do only what was asked.
- After any screen change: take a screenshot, look at it, fix it, repeat.
- Estimate the cost before a paid run, and report the real cost after.
- Say what could not be checked.

---

## 5. Tools

| For | I use |
|---|---|
| Building | Claude Code, one session per repo |
| Work that splits into independent parts | Sub-agents, only when the parts do not depend on each other |
| A second opinion | A reviewer agent that reports and never edits |
| Sessions that affect each other | A shared ledger file, in its own git repo |
| Requirements | Markdown in git, with a small review site for comments under each heading |
| Deciding with other people | [co-room](https://github.com/eranmoss/co-room): people agree on a change, one person authorizes it, the room builds and checks it |
| Screens | Design rules kept in my own words, with dates; a reviewer checks every screen against them first |
| Choosing a model | The cheapest one that passes the evaluation; the strong one only where it can change the answer |

---

## 6. What went wrong, and what changed

| What happened | What I do now |
|---|---|
| An agent's cleanup script deleted my whole workspace, with its errors hidden | Code that deletes must prove its target is disposable, and a guard checks it |
| Rules looked better than they were, because they were scored on the cases they came from | In-sample and fresh figures are labelled, and one set is held out |
| Tests passed and proved nothing | At least one new test has to fail without the change |
| Parallel sessions committed each other's half-finished work | Files are staged one by one, by name |
| A refresh that relied on someone remembering was missed three times | A job starts it, not a person |
| A document said a guard was on, and it was not | The state is read from the settings, with the date (section 4) |

---

## To confirm

1. Section 1: is "designed from its evaluation outward" what you mean by Evaluation-Driven Systems?
2. Section 2: the ready-to-build gate is put together from your projects. Is it the gate you want to hold to?
3. Section 2, "Where I did not hold to this": keep it? It is honest, and a reader may trust the rest more for it.
4. Section 5: anything missing, or not used any more?
5. Section 6: "A job starts it, not a person" is the plan in the cookbook. Is it running?
