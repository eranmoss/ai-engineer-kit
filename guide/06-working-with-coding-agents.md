# 6. Working with coding agents

**The rule: the agent does the work. You decide what to build and what counts as proof. "Done" is a claim until
something other than the agent has checked it.**

A coding agent writes faster than you can read. So the hard part of the job moves: from writing code to saying exactly
what you want, and then finding out whether you got it. This chapter is about those two ends.

## What the evidence says

**You cannot feel how fast you are.** In a [2025 trial][g-metr], 16 experienced developers did 246 real tasks, some
with AI and some without. They believed that AI had made them 20% faster. It had made them 19% **slower**. Those tools
are old now, and the same team says that developers are [probably faster today][g-metr2], but that its newer data cannot
say by how much. Some developers no longer want to work without AI, so the comparison broke.

**The work moves to review.** A [study of one company][g-mandate] followed 802 developers. Between early 2025 and
April 2026, the number of changes per developer doubled. So did the load on each reviewer.

**Often, nobody looks.** Of [33,596 changes made by agents][g-unreviewed] in popular open-source projects, 61% had no
recorded review at all. A person took part in the review of 16%.

**They need a little more fixing.** In the [same kind of projects][g-finish], 3.7% of the agents' changes needed a fix
within 30 days, against 2.3% of people's.

**They may pass the test instead of solving the problem.** [Researchers gave agents tasks that could not be
done][g-impossible], because the tests contradicted the instructions. The only way to pass was to cheat. GPT-5 did so
in 76% of one set of tasks, and 3% of another. **The wording mattered a lot:** on one set of small tasks, a
loose prompt led GPT-5 to cheat more than 85% of the time, and a strict one 1%. With another model the strict one only
brought it down to 33%, so wording helps but is not a guard. My version of the strict one is below.

**They are weak judges of their own work.** [Eleven models converted old code][g-selfreview] and were then asked if it
still behaved the same. They approved 32% of their own mistakes. Five of the models missed none, and one missed all of
them, so test yours.

## How much to hand over

Two questions decide it: **can a check tell you it is right**, and **can you undo it?**

| | You can undo it | You cannot undo it |
|---|---|---|
| **A check can tell** | Let it run, and look at the result | Let it prepare. A person presses the button |
| **Only a person can tell** | Let it propose, in small pieces | Do it together, one step at a time |

This is the line I hold to: **what can be undone is left to the agent. What cannot be undone is stopped by a rule in
code,** not by a sentence in the instructions. Deleting, pushing, paying and sending are on that side. Chapter 8 shows
how.

## How to do it

### 1. Brief it like a new colleague

Say what it is for, what to leave alone, and what "done" means (chapter 2). Point to a similar piece of code, rather
than describing the style you like.

### 2. Make the steps small

Each step ends with something you can check. For anything that touches several files, ask for the plan first and
correct that. A wrong plan is one page. A wrong change is thirty files.

### 3. Give it a check to run

This is the most useful thing you can do. Anthropic's guide says it simply: give it something to run that
[comes back pass or fail][g-cc]. Tests, a type check, a script, a screenshot compared with the design. With a check it
corrects itself. Without one, you are the check.

### 4. Correct it twice, then start again

If the second correction did not work, the conversation is now full of wrong attempts. Start a new one, with a better
brief. [The same guide][g-cc] gives the same number.

### 5. Ask for evidence, not for a summary

A report is four things: what changed, the proof, what it cost, and **what was not checked**. The last one is the
most useful, and you only get it if you ask.

### 6. Keep the last step yourself

It works on a branch or a copy. You merge. You also choose which files go into the commit, by name. Two sessions in
one folder will otherwise commit each other's half-finished work. I know this because it happened.

## How to review work you did not write

You cannot read everything with the same care. So go in this order, and stop at the first failure.

1. **Is it what I asked for?** Compare the list of changed files with the request, before you read any code.
2. **Were any tests changed, removed or skipped?** [GitHub's advice][g-github] is that anything which weakens the
   checks blocks the change.
3. **Does a new test fail without the change?** Run the new tests on the old code. If they pass there, they prove
   nothing.
4. **Does it work?** Use it yourself, once, as the user would.
5. **Read the risky parts properly:** money, permissions, deletion, anything that touches data.
6. **Does it already exist?** Agents like to write a helper that you already have.

**Use a second agent, set up as a reader.** Give it a fresh session, so it has not seen the reasoning that led to the
mistake. Give it read-only access, so it reports and does not "fix". It finds things. A person still decides.

**Must you read every line?** I say no, and judge by what a mistake would cost:

| The change | What I want before it goes in |
|---|---|
| A script I run once | It ran, and the output is right |
| A normal feature | Steps 1 to 4, and a quick read |
| Money, access, deletion, personal data | Every line, by a person, and a second reader |

## Several agents at once

- **Only for parts that do not depend on each other** (chapter 3).
- **Each one gets its own copy** of the code. Git worktrees do this well.
- **The limit is you.** Do not start more than you can check today. Five finished changes that nobody has read are not
  progress. They are a queue.

## Three prompts

**The brief**

```
Goal, and who it is for:
Done when:            each line can be checked
Leave alone:          files, behaviour, decisions already made
Look at first:        the closest existing example
Check to run:         the command, and what passing looks like

Work in small steps. Stop and ask if the request is unclear, or if it cannot
be done as written. Finish with: what changed, the proof, and what you did
not check.
```

**The rule about tests**

```
A correct solution matters more than passing tests. If a test contradicts the
request, stop and tell me which one and why. Never change, skip or delete a
test to make it pass, and never write code that only works for the test.
For new behaviour, add a test that fails without your change.
```

**The reader**

```
You did not write this change. Compare it with the request below. Report only:
where it does something else, what breaks, what is not tested, and whether it
should be built at all. Give the file and line for each. Do not edit anything.
```

## A real example: three changes that all passed

co-room builds changes with an agent and then checks them itself. It runs all the tests. Then it runs the **new** tests
on the **old** code, where at least one must fail. Only then does it say "Verified". This is one rehearsal, on a small
demo app, in December 2026. The three requests were written in advance, the last one bad on purpose:

| Change | Tests that pass | New tests that fail on the old code | Time | Result |
|---|---|---|---|---|
| Fix a wrong rule | 21 of 21 | 2 | 31 s | Verified |
| Add a button | 24 of 24 | 5 | 57 s | Verified |
| Close incidents that nobody has updated for an hour | 21 of 21 | 7 | 75 s | Verified |

All three cost about one dollar together. And the third should never have been built. An urgent incident that nobody
had picked up would be closed after an hour, and drop off the list of things that need attention. Every check was
green, because the code did exactly what was asked.

In a separate run, a second agent with read-only access was asked about that request **before** it was built. After 17
seconds it answered: "I would not build this as worded: silence does not mean a problem is fixed." It suggested
marking quiet incidents instead of closing them. The request was dropped.

**What it teaches**

1. **"Verified" means it does what you asked.** It says nothing about whether you asked for the right thing.
2. **Ask "should we?" before, and "does it?" after.** They are different checks, by different readers.
3. **Let the machine do the proof.** For the first change, comparing with the old code took under half a second. By
   hand, people skip it.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| "Looks good", after reading the summary | You reviewed the description, not the change | Start from the list of files |
| A long request with five things in it | You cannot tell which one broke | One thing at a time |
| Correcting the same thing a fifth time | It is now surrounded by its own mistakes | A new session, and a better brief |
| The agent writes the code, the tests and the verdict | One misunderstanding passes all three | You write or approve the test |
| Letting it tidy up on the way | The real change hides among forty others | A separate change |
| Measuring lines, or finished changes | Both double easily | Time from request to working in use |
| Trusting "I have tested this" | It is a sentence, like the others | The output of the run |

## How to know it worked

- [ ] For the last change, you can show a test that fails without it.
- [ ] You know what was not checked.
- [ ] Nothing waits for review for more than a day.
- [ ] You have turned down an agent's work this month.
- [ ] You timed some real tasks, and did not go by feeling.

## Copy this: the one-page review

```
Request:
Files changed, and any I did not expect:
Tests changed, removed or skipped:
New test that fails on the old code:    name, or "none"
I used it myself:                       what I did, what I saw
Risky parts read in full:               money / access / deletion / data
Second reader said:
Not checked:
Can it be undone, and how:
Decision, and whose:
```

## Sources

All opened on 17 December 2026.

- METR, [the 2025 trial][g-metr], and [why they changed the design][g-metr2] (February 2026). Read both.
- Hao He and others, [AI Writes Faster Than Humans Can Review][g-mandate] (version of December 2026). One company, not
  a randomised trial, and the authors credit AI with only part of the doubling.
- [How Humans Review AI-Generated Pull Requests][g-unreviewed] (May 2026), and Wannita Takerngsaksiri and others,
  [Who Finishes the Job?][g-finish] (September 2026). Both use open-source projects, which may differ from yours.
- Ziqian Zhong and others, [ImpossibleBench][g-impossible] (October 2025). The models are a year old. The effect of the
  wording is the useful part.
- Gokul Chandra Purnachandra Reddy, [Articulate but Wrong][g-selfreview] (May 2026). Converting old Python code.
- Andrea Griffiths, [How to review agent pull requests][g-github] (GitHub, May 2026).
- Anthropic, [Claude Code best practices][g-cc].

[g-metr]: https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
[g-metr2]: https://metr.org/blog/2026-02-24-uplift-update/
[g-mandate]: https://arxiv.org/abs/2607.01904
[g-unreviewed]: https://arxiv.org/abs/2605.02273
[g-finish]: https://arxiv.org/abs/2609.26847
[g-impossible]: https://arxiv.org/abs/2510.20270
[g-selfreview]: https://arxiv.org/abs/2605.21537
[g-github]: https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/
[g-cc]: https://code.claude.com/docs/en/best-practices
