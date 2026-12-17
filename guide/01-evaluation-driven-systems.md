# 1. Evaluation-Driven Systems

**The rule: decide how the result will be judged before you build it, and keep judging it for as long as it runs.**

Coding agents made building cheap. They did not make it cheap to know whether the result is right. That is now the
slow part, so it is where the time should go:

| It used to be | Now it is |
|---|---|
| Time to write the code | Time to validate it |
| How many developers you have | How much you can evaluate |
| Reviewing the implementation | Verifying the behaviour |

An Evaluation-Driven System is designed from its evaluation outward. The way it is judged is part of the design,
like the database or the API. You can measure an improvement, catch a step backwards, say "we don't know" when you
don't, and repeat a decision later and see why it was made.

## Why ordinary tests are not enough

An ordinary test asks whether the code does what it did yesterday. With a model inside, three things change:

- **It fails quietly.** A wrong answer arrives fast, well written and without an error. Uptime and speed look perfect.
- **It is not repeatable.** The same input can give a different answer. In a product-matching system I built, asking
  the judge model again with identical input changed about 1 result in 12 to 20.
- **"Right" is often a judgment.** Someone has to say what a good answer is, and two experts may disagree.

You still need ordinary tests for everything that is plain code. Evaluation covers the part they cannot.

## When it applies

| You are building | What to do |
|---|---|
| Plain code, no model in it | Ordinary tests. One of them must fail without your change |
| A change made by a coding agent | The same, and someone other than the builder checks it |
| A feature where a model answers, sorts or extracts | This whole chapter |
| An agent that takes actions | This chapter, plus a check of what it actually changed, not only what it said |
| A throwaway experiment | Write down the question it answers and the date you delete it. Nothing more |

The effort should match the harm. Ask: **what does a wrong answer cost, and who notices?** If nobody would notice,
you need more evaluation, not less.

## How to do it

```
1 define good
2 collect cases      ◄───┐
3 choose the check       │ each new
4 build                  │ failure is
5 read the failures  ────┘ a case
6 compare
7 keep or drop
```

### 1. Define good, and both ways to be wrong

Write one sentence on what a good result is. Then name **both** mistakes: doing it when it shouldn't, and not doing
it when it should. Say which one costs more. Set a target for each, because a target for only one can be met by a
system that is useless (see [the example](#a-real-example-the-target-that-silence-could-pass)).

Last, write the **failure line**: the result under which you will not ship. Write it before you see any numbers.
Afterwards, every number looks good enough.

### 2. Collect cases

Start with 20 to 50 real ones. Anthropic suggests the same range, [taken from real failures][anthropic].

- **Take them from** what you already check by hand, support messages, and bugs. Invent cases only to fill gaps.
- **Include the opposite.** For every "should do it", add a "should not". Cases from one side train the system to
  lean that way.
- **Let an expert decide the right answer.** One person who knows the subject and owns the decision is better than a
  committee. If you designed the system, it should not be you.
- **Lock some away.** Keep a held-out set you do not look at while building, and open it only before a release.

### 3. Choose the cheapest check that works

| Check | Good for | Watch out for |
|---|---|---|
| Code | Format, totals, forbidden content, "did the record change?" | Cannot judge meaning |
| A model as judge | Is it supported by the source? Is it on topic? | Is itself a model: test it against an expert first |
| A person | Deciding what is right, and checking the judge | Slow, so use it where the other two cannot decide |

Two habits save a lot of trouble. Ask for **pass or fail** instead of a score from 1 to 5, because people tend to
pick the middle of a scale. And let a judge answer **"can't tell"**, so it does not guess. Chapter 7 covers how to
build and test a judge.

### 4. Build the simplest version

Run it on your cases the same day. The first result is your baseline, and it is usually worse than it felt when you
tried it by hand.

### 5. Read the failures

This is the step people skip, and the one that pays the most. Open the failed cases and read them: the input, what
the model saw, what it did. Write down what went wrong in your own words, then group the notes. The biggest group
is your next piece of work.

Read some passes too. A check that passes a bad answer is worse than no check, because you stop looking.

### 6. Compare fairly

Change one thing, then run the old and new versions on **the same cases**. Ignore the cases where they agree and
look only at those that changed:

| On the same cases, the new version | What it means |
|---|---|
| fixes 6, breaks 0 | Probably a real gain (luck does this 3% of the time) |
| fixes 6, breaks 2 | Could easily be luck (29% of the time) |
| fixes 10, breaks 2 | Probably a real gain (4% of the time) |

These percentages come from an exact sign test: if the change did nothing, how often would a split at least this
uneven appear? Before trusting either version, run the same one twice. If its results move, a smaller gain than
that is noise.

**Say how many cases a figure rests on.** 90% means very different things:

| Result | The true rate is probably between |
|---|---|
| 18 of 20 | 70% and 97% |
| 45 of 50 | 79% and 96% |
| 90 of 100 | 83% and 94% |
| 450 of 500 | 87% and 92% |

So 20 cases will show you what is broken. They will not show that 92% is better than 90%.

### 7. Keep or drop, then keep measuring

Compare with the failure line you wrote in step 1. If it misses, do not ship it, even if it took two weeks. If you
ship it:

- run the cases on every change, including changes to prompts, models and agent instructions;
- look at a sample of real use every week;
- turn each new kind of failure into a case.

## Should the evaluation come first?

The experts disagree, so it is worth knowing both sides.

- **Yes.** Anthropic recommends [building evals to define a capability before the agent can do it][anthropic], and
  says they get harder to build the longer you wait.
- **Generally no.** Hamel Husain and Shreya Shankar, who teach this subject, [advise against writing evaluators
  before the feature][hamel]: you cannot predict how a model will fail, so you end up testing for failures you
  imagined.

**What I recommend** takes from both. Split it by what you can know in advance:

| Before you build | After you have read real output |
|---|---|
| What good means, and both mistakes | Which failures actually happen |
| The targets and the failure line | A check for each failure that matters |
| 20 to 50 cases with the right answer | More cases, taken from those failures |
| Rules that must always hold ("never show another customer's data") | A model as judge, once an expert agrees with it |

The **definition** comes first. The **detailed checks** come from evidence.

## A real example: the target that silence could pass

[co-room](https://github.com/eranmoss/co-room) is a chat room where people agree on changes to a code repository and
agents build them. Its hardest job is noticing what the group actually decided. If it invents an agreement, an agent
can build something nobody wanted.

**What was done in the right order.** The target was in the first version of the requirements, in September: of the
items it marks "agreed", at most 1 in 10 may be wrong. The test set came in November: 13 conversations with the right
answers labelled, nine written for the purpose and four from real meetings. They included 30 traps such as sarcasm,
objections and musing aloud.

**The result of one full run, on 15 December:**

| | Written conversations (9) | Real meetings (4) |
|---|---|---|
| Wrongly marked agreed | 0 | 0 |
| Traps avoided | 30 of 30 | none labelled |
| Real decisions marked agreed | 16 of 18 | **3 of 19** |

The target was met: nothing was wrongly marked agreed. But look at the last row. On the two real meetings in
the held-out set it marked **0 of 9**. It raised several as questions to ask, but it agreed to nothing, so it could not
agree wrongly. It passed there by staying silent.

**What it teaches**

1. **Name both mistakes.** The requirements had a target for false alarms and none for missed decisions. The report
   says so itself: "no target in the spec".
2. **Written cases flatter you.** A model wrote the nine conversations and a model of the same family was tested on
   them. 16 of 18 became 3 of 19 on real speech. Part of that gap is the labels: the real meetings count some
   announcements as decisions, which co-room deliberately does not.
3. **The judge came late.** The target was written first, but the test set arrived ten weeks after the first
   version. Until then there was no way to measure a change.
4. **One run is one run.** Nothing here shows how much the result moves from run to run.

Without the test set, the demo would have looked perfect. With it, the next job is clear: real speech, not more
features.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Testing on the cases you tuned on | One set of my rules scored 81% on the cases it came from and 72% on fresh ones | Label each figure "tuned on" or "fresh" |
| A check that cannot fail | It passes before and after the change, so it proves nothing | Run it once without the change and see it fail |
| One overall score | It can rise while your most important case breaks | Show each kind of case separately, with its count |
| Trusting the totals | Counts can look normal while single facts are wrong | Also check a list of facts you know are true |
| An AI judge nobody checked | You are measuring its opinion | Compare it with an expert, on passes and on fails |
| The builder approves the work | It shares the blind spots that made the mistake | Another agent reviews, a person decides |
| Tuning on the held-out set | It stops being fresh, and you will not notice | Open it only before a release |
| A large suite nobody reads | A red result that stays red teaches people to ignore it | Fewer checks, each with an owner |

## How to know it worked

- [ ] You can say in one sentence what a good result is, and what both mistakes are.
- [ ] The targets and the failure line have a date earlier than the first result.
- [ ] Someone other than the builder decided the right answers.
- [ ] Every figure comes with its count, its date, and whether the cases were fresh.
- [ ] At least once, you dropped a change because the numbers said so.
- [ ] The last failure a user reported is now a case.

If nothing has ever been dropped, the evaluation is decoration.

## Copy this: the one-page evaluation plan

Fill it in before building. If you can't, the requirement is not ready (chapter 2).

```
What it does:              one sentence
A good result is:          one sentence an outsider could apply
Mistake A (does it when it shouldn't):   example, cost, target
Mistake B (doesn't when it should):      example, cost, target
Failure line:              we do not ship if ...
Must always hold:          rules that code can check
Cases:                     how many, from where, how many are "should not"
Held out:                  which ones, and when they may be opened
Who decides what is right: a name, not the builder
How it is checked:         code / model as judge / person
Run when:                  on every change to ...
Written on:                date, before the first result
```

## Sources

All opened on 17 December 2026.

- Anthropic, [Demystifying evals for AI agents][anthropic] (January 2026). Kinds of checks, where to get cases, and
  why to read the transcripts.
- Hamel Husain and Shreya Shankar, [AI Evals: Everything You Need to Know][hamel] (updated November 2026). The case
  for reading failures first, pass or fail, and one expert who decides.
- Boming Xia and others, [Evaluation-Driven Development and Operations of LLM Agents][xia] (2025). A formal process
  that continues the evaluation after release.
- Evan Miller, [Adding Error Bars to Evals][miller] (2024). Why to compare two versions case by case.
- Sam Bowyer and others, [Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints][bowyer] (2025).
  Why the usual error formula is too confident on small sets. The ranges in step 6 use the method it recommends for a
  single pass rate (Wilson).
- co-room, [full output of the run][run]. Every labelled decision and what happened to it.

[anthropic]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[hamel]: https://hamel.dev/blog/posts/evals-faq/
[xia]: https://arxiv.org/abs/2411.13768
[miller]: https://arxiv.org/abs/2411.00640
[bowyer]: https://arxiv.org/abs/2503.01747
[run]: https://github.com/eranmoss/co-room/blob/main/corpus/results/2026-12-15-sonnet-low.txt
