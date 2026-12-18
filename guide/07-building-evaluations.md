# 7. Building evaluations

**The rule: test the test first. An evaluation is a measuring tool, and you do not know what it measures until you
have shown it a right answer and a wrong one.**

Chapter 1 says why to evaluate and in what order. This chapter is the workshop: how to build a test set, how to build
an AI judge, and how to make both run without being asked.

## What the evidence says

**Test sets are often wrong.** An automated audit of [168 public benchmarks][v-aba] found serious faults in more than
25% of the tasks: unclear questions, clashing setups, wrong answers. OpenAI checked [a well-known coding
benchmark][v-openai] and estimated that about 30% of its tasks are broken. These were made by experts. Yours is
probably not better.

**A "fail" can be the test's fault.** Researchers reread [150 failed runs of computer-using agents][v-cua]. In 15% of
them, the "fail" was wrong.

**AI judges tend to say yes.** In [one study of feedback on student programs][v-agree], models recognised more than 96%
of the good answers, and fewer than 25% of the bad ones.

**A steady judge is not a correct one.** A test of [21 judge models][v-rel] found two that gave nearly the same verdict
every time, and were still swayed by which answer came first. It also found that the usual "agreement" figure makes
judges look much better than they are.

**One run is not a result.** The same coding agent on the same tasks moved by [2 to 6 points][v-rand] depending on
which run you looked at.

## When it applies

Anything where a model answers, sorts, extracts or acts, and where you plan to change it more than once. For plain
code, write ordinary tests. If you will run something once, read the output yourself.

## Part 1: the test set

### 1. Write each case so a stranger could score it

```
id:         q31
input:      exactly what the system receives
good is:    what must be true of the answer, and what must not
kind:       normal / should refuse / trap / past failure
why:        the reason this case exists
source:     real use, a bug, or invented
```

The **why** matters more than it looks. A case nobody can explain is the first one deleted when it becomes
inconvenient.

### 2. Choose kinds, not only numbers

Thirty versions of the same easy question are one case. List the kinds of input you expect, take a few of each, and
add these on purpose:

- questions it should **refuse**, because the answer is not there;
- questions with a **false assumption** inside;
- cases where the right answer **changed** recently;
- every failure a user has reported.

### 3. Have two people label the same 20

Do it separately, then compare. Anthropic's test for a good task is that two experts would
[reach the same verdict on their own][v-anthropic]. Where they differ, do not vote. Fix the definition. If two people
cannot agree on what is right, no judge can.

### 4. Prove that each case can be passed, and failed

- **Passed:** write one answer that should pass, and run it. If nothing ever passes a case, it is
  [most often the case that is broken][v-anthropic], not the system.
- **Failed:** run one answer that is wrong. If it passes, the check is not checking.

### 5. Split it once

| Part | Use it for | Look at it |
|---|---|---|
| Working set | Improving the system and the judge | Every day |
| Held-out set | The figure you report | Before a release |

Once you have changed something because of a held-out case, it belongs to the working set. Replace it.

## Part 2: the check

Use code wherever code can decide: is the format right, is the total right, did the record really change, does the
cited source exist. It is free, and it gives the same answer every time.

For agents, [check what it produced, not the path it took][v-anthropic], and start every run from a clean state.
Otherwise, one run leaves something behind that helps the next one.

## Part 3: an AI judge

Use one only for what code cannot decide, and build it like this.

1. **One question per judge.** "Is every fact supported by the source?" is a question. "Is it good?" is not.
2. **Give it what a person would need.** A judge that cannot see the source can only judge the tone.
3. **Say what fails, and what does not matter.** Without this, it marks down answers for being long.
4. **Ask for the reason first, then the verdict.** You will need the reason when you disagree.
5. **Let it say "can't tell".** Count those separately. They are often the most useful pile.
6. **Compare it with an expert, on the good and the bad separately.**

Step 6 tells you whether to trust the rest, so here it is in full. Take answers that an expert has already marked, and count:

| | Expert says good | Expert says bad |
|---|---|---|
| **Judge says good** | fine | **missed: the dangerous one** |
| **Judge says bad** | false alarm | caught |

**Report two figures:** the share of good answers it accepts, and the share of bad answers it catches. Never only
"agreement". If 90% of your answers are good, a judge that always says yes agrees with the expert 90% of the time.

The judge in the study above accepts 96% of good answers and catches 25% of bad ones. Give it a system that is right
**half** the time, and it reports 86%.

**How many do you need?** Hamel Husain suggests [about 30 to discover what goes wrong, and about 100 for each kind of
failure][v-judge] to check a judge, with enough of both good and bad.

**No expert answers yet?** Plant errors. Take answers you trust, change one fact in each, and see how many the judge
catches. It needs no labels. It does not replace the expert, because real mistakes are less tidy, but
a judge that fails this is not worth an expert's time.

### Can the same model be the judge?

- **Yes:** Husain and Shankar [do not push for a different model][v-faq] unless the judge disagrees with people.
- **Careful:** models are poor at finding mistakes in their own work (chapter 6).

**What I recommend:** choose by the two figures, not by the name of the model. The same model with a precise question
and the source in front of it can do well, as the example shows. If it cannot catch your planted errors, change the
question first, and then the model.

## Part 4: make it run without being asked

| When | What runs | If it fails |
|---|---|---|
| Every change | Code checks, and a small set of cases | The change does not go in |
| Before a release | All cases, several times each, and the held-out set | Compare with the failure line (chapter 1) |
| When the model, the prompt or the judge changes | All cases, old and new side by side | Keep the old one |
| Every week | A sample of real use, read by a person | It becomes a new case |

- **Run each case three times or more.** Passing 2 of 3 is not a pass. It is a case to look at. A step that works 90%
  of the time works three times in a row only 73% of the time.
- **Save every answer,** not only the score. Without it you cannot find out why.
- **Save the versions:** model, prompt, judge and test set. Do not compare figures across versions of the judge.
- **Do not block every small change on a paid check.** People will find a way around it.

## A real example: the test that was wrong

This workbook has a chat that answers questions about its cookbook. Its test set has 32 questions, and five of them
have no answer in the document, so the right reply is to say so. The check is plain code: did the answer cite the right
section? For this chapter it was run three times, on 17 December 2026. Cost: 14 cents.

**The score: 30 of 32, each time.** So there were six failed answers, and here is what reading them showed:

| Failed answers | What had happened | Who was wrong |
|---|---|---|
| 5 | It correctly said "the document does not say", and cited where it had looked. The check wanted no citation at all | **The test** |
| 1 | The right answer, with the link to the section missing | The chat |

Not one was a wrong answer. "Improving" the chat to pass would have taught it to hide where it looked.

**Then the opposite question: would the test notice a wrong answer?** No. It checks the section, not the facts. So a
judge was needed, and it was tested with planted errors: 27 real answers, and the same 27 with one fact changed in each,
such as "200" to "300" or "Recommended" to "Required". The judge was Haiku, a small model, and the same one that writes
the answers.

| The judge | Wrong answers it approved | Real answers it did not approve |
|---|---|---|
| "Is this a good answer?" | 17 of 27 | 6 of 27 |
| The same question, with the source | 13 of 27 | 0 of 27 |
| "Check it fact by fact", with the source | **0 of 27** | 11 of 27 |

Look at the second row. It approves everything real, so it feels like the best judge. It also approves half of the
wrong answers.

The third judge failed 23 of the wrong answers and said "can't tell" for the other 4.

It looks too strict on the real ones, so those 11 were read too. Eight were "can't tell": a fact was not in the sections that
the answer cited. Those answers may be right, but a reader could not have checked them. Three were "fail", and at least
one of those was a real fault. The answer began "nothing enforces this" and then described the script that does. The
first test had passed it.

**What it teaches**

1. **Read the failures before you fix anything.** Five of six were the test.
2. **The question alone made the difference.** Same model, same source: from 13 wrong answers approved to none. I did
   not test other models.
3. **Same total, different verdicts.** The strict judge was run twice. Both times: 16 pass, 8 can't tell, 3 fail. But 4
   of the 54 verdicts had changed, and only one answer failed both times.
4. **These are small numbers.** 0 of 27 still allows a true rate of up to about 1 in 8. A model planted the errors, one
   clean change in each. No expert has marked these answers yet, so this judge is promising, not proven.

## Three prompts

**The judge**

```
You check one answer against the source it cites. You did not write it.
Go through it fact by fact: every number, date, name, and every yes or no.
Style, length and completeness do not matter.
FAIL if a fact contradicts the source. Quote both.
CAN'T TELL if a fact is not in the source.
PASS if every fact agrees.
Reasons first. The last line is only the verdict.
```

**Planting errors**

```
Here are answers I trust. For each one, write a copy with exactly one fact
changed, so that it is wrong but still reads well. Vary the kind: a number, a
date, a name, a yes to a no, a "must" to a "may". List what you changed.
```

**Reading failures**

```
For each failed case, show me the input, the answer, and what the check
wanted. Then say which is wrong: the answer, the check, or the case itself.
Do not fix anything.
```

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Fixing the system at the first red result | You train it to satisfy a broken test | Read the failure first |
| Only testing good answers on the judge | You never learn what it lets through | Plant errors |
| Expecting exact words | A better wording fails | Check the facts, or the source it cites |
| A score from 1 to 10 | Nobody knows what a 7 is | Pass, fail, can't tell |
| One judge for everything | You cannot tell what it is unhappy about | One question each |
| Changing the prompt and the judge together | You do not know which one moved the figure | One at a time |
| Never changing the test set | It measures last year's problems | Add from real use every week |

## How to know it worked

- [ ] Every case has a "why", and one answer that passes and one that fails.
- [ ] You know how many bad answers your judge catches, not only how often it agrees.
- [ ] You have found and fixed a fault in the test itself.
- [ ] Every figure comes with its count, the number of runs, and the versions.
- [ ] The checks ran this week, and nobody had to remember.

## Copy this: the one-page judge record

```
The one question it answers:
What it is shown:
What fails / what does not matter:
Model and prompt version:
Expert who marked the answers:
Good answers: accepted __ of __
Bad answers:  caught   __ of __
Planted errors: caught __ of __
Can't tell:   __ of __, and why
Same answers, second run: __ verdicts changed
Not to be used for:
Check again when:
```

## Sources

All opened on 17 December 2026. For the papers, the figures come from the abstract unless it says otherwise.

- Junlin Wang and others, [Automated Benchmark Auditing][v-aba] (May 2026). Faults found by an AI auditor, with
  its precision checked by experts.
- OpenAI, [Separating signal from noise in coding evaluations][v-openai] (July 2026).
- Zihan Dong and others, [How Benchmarks Mis-Score Computer-Use Agents][v-cua] (July 2026).
- Suryaansh Jain and others, [Beyond Consensus][v-agree] (December 2025). 366 student programs, so one narrow task.
  The 86% is my own sum, from the two limits it reports.
- [A test of 21 judge models][v-rel] (June 2026). It found that judges preferring longer answers, a well-known worry, is
  now a small effect.
- Bjarni Haukur Bjarnason and others, [On Randomness in Agentic Evals][v-rand] (March 2026).
- Anthropic, [Demystifying evals for AI agents][v-anthropic] (January 2026).
- Hamel Husain, [Using LLM-as-a-Judge][v-judge] (updated September 2026), and with Shreya Shankar, [AI Evals
  FAQ][v-faq] (updated November 2026).
- For correcting a score when you know the judge's two figures: Chungpa Lee and others, [How to Correctly Report
  LLM-as-a-Judge Evaluations][v-report] (May 2026).

[v-aba]: https://arxiv.org/abs/2605.26079
[v-openai]: https://openai.com/index/separating-signal-from-noise-coding-evaluations
[v-cua]: https://arxiv.org/abs/2607.28367
[v-agree]: https://arxiv.org/abs/2510.11822
[v-rel]: https://arxiv.org/abs/2606.19544
[v-rand]: https://arxiv.org/abs/2602.07150
[v-anthropic]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[v-judge]: https://hamel.dev/blog/posts/llm-judge/
[v-faq]: https://hamel.dev/blog/posts/evals-faq/
[v-report]: https://arxiv.org/abs/2511.21140
