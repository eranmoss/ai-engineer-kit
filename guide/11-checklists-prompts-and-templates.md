# 11. Checklists, prompts and templates

**The rule: copy the form, then fill it in with your own facts. The line you cannot fill in is the most useful one on
the page.**

This chapter gathers what the other ten ask you to copy: ten one-page forms, twenty prompts, and one list for the whole
way. Each form stays in its own chapter, so there is only one copy to keep true (chapter 5). Here you find which one to
use, and when.

## What the evidence says

**A checklist can cut deaths by almost half.** Eight hospitals in eight countries brought in a
[19-item checklist for surgery][k-haynes]. Afterwards, deaths were 0.8% of patients, down from 1.5%, and complications
were 7%, down from 11%.

**The same idea, brought in by policy, changed nothing you could measure.** When
[101 hospitals in Ontario][k-urbach] adopted surgical checklists under a province-wide policy, deaths went from 0.71% to
0.65%, and complications from 3.86% to 3.82%. Neither change was beyond chance. The two studies differ in more than
this, so take it as a caution, not a proof: a list that is used by people who chose it is not the same as a list that
is ticked.

**A copied prompt is an untested prompt.** In a [2026 test][k-brittle], small changes that kept the meaning of a
question, such as a typing mistake or another way to ask it, lowered average scores by up to about 21%. A single such
change altered the order of the models in 63% of cases. Anthropic's [own advice][k-prompting] is that wording made for
older models, such as "CRITICAL: You MUST", should be softened for recent ones. Of any method measured on one model, it
says: "Before you apply it to another model, test it against your own evaluations."

## When it applies

Use a form when the work comes back, when more than one person does it, or when a miss is expensive. For a throwaway
experiment, write the question it answers and the date you will delete it. That is enough.

## How to use them

### 1. Choose by the moment

| When you are about to | Fill in | It stops you from |
|---|---|---|
| Build something a model will judge or answer | [The evaluation plan](01-evaluation-driven-systems.md#copy-this-the-one-page-evaluation-plan) | Deciding what "good" means after you have seen the results |
| Hand work to a coding agent | [The requirement](02-requirements-before-code.md#copy-this-the-one-page-requirement) | Building the wrong thing, quickly |
| Add an agent, a search step or a bigger model | [The approach](03-choosing-the-approach.md#copy-this-the-one-page-approach) | Paying for parts that do nothing |
| Add a framework, a service or a tool server | [The tool decision](04-tools-and-frameworks.md#copy-this-the-one-page-tool-decision) | Tools that you cannot leave |
| Decide what the model is shown | [The context plan](05-context-retrieval-and-memory.md#copy-this-the-one-page-context-plan) | Old, missing or clashing facts |
| Accept an agent's change | [The review](06-working-with-coding-agents.md#copy-this-the-one-page-review) | Taking "done" on trust |
| Trust an AI judge | [The judge record](07-building-evaluations.md#copy-this-the-one-page-judge-record) | A judge that says yes to everything |
| Give it keys, data or actions | [The safety sheet](08-safety-and-security.md#copy-this-the-one-page-safety-sheet) | A rule that is only a sentence |
| Put it in front of users | [The run sheet](09-running-it-live.md#copy-this-the-one-page-run-sheet) | Finding out from a user |
| Design a screen | [The state sheet](10-designing-the-user-experience.md#copy-this-the-one-page-state-sheet) | States that nobody designed |

Do not fill in all ten on the first day. A small fix needs one sentence and a failing test (chapter 2).

### 2. Fill it in with facts

Write what you checked, and where. If you do not know, write "not known", and put a name and a date beside it. A guess
in a form is worse than a gap, because the next reader cannot tell them apart.

### 3. Hand it to someone who did not write it

If they cannot fill in a line, the line is unclear, or the fact is missing. Both are worth knowing, and the example
below shows the difference.

### 4. Keep it beside the work

Put the form in the same repository as the code, with a date, and change it in the same commit as the thing it
describes. A form in a separate tool describes last quarter.

### 5. Cut it

A line that has never changed a decision goes. So does a line that everyone answers the same way. A short list that is
read beats a long one that is ticked.

### 6. Change a prompt before you trust it

1. **Put in your own facts:** the names of your files, your rules, your cases.
2. **Say what done means,** and what it must not do.
3. **Give the reason for each rule.** A model can apply a reason to a case that you did not foresee.
4. **Run it on your cases** before you rely on it (chapter 7), and again when the model changes (chapter 9).

## The whole way on one page

```
BEFORE YOU BUILD
[ ] The problem is in the user's words, and each use case has a test          ch 2
[ ] A good result, both mistakes and the failure line are written and dated   ch 1
[ ] The simplest version was tried, and you know what it got wrong            ch 3
[ ] Every tool has one sentence on what it solves, and a way out              ch 4

WHILE YOU BUILD
[ ] For any answer, you can open exactly what the model saw                   ch 5
[ ] Every change has a test that fails without it                             ch 6
[ ] Every report says what was not checked                                    ch 6
[ ] The test itself was shown a right answer and a wrong one                  ch 7

BEFORE IT GOES LIVE
[ ] Outside text, private data and a way out never meet without a person      ch 8
[ ] What cannot be undone is stopped by code, and you watched it stop         ch 8
[ ] Each call, task, user and day has a cap                                   ch 9
[ ] Going back is a switch, and you have used it once                         ch 9
[ ] Every state of the screen has words that someone wrote on purpose         ch 10

WHILE IT RUNS
[ ] A fixed set of questions runs against the live system every day           ch 9
[ ] Somebody read real conversations this week                                ch 9
[ ] The last failure a user reported is now a test case                       ch 1
```

## The prompts

Fifteen are in their chapters. Five are new here, one for each of the first five chapters.

| The job | Prompt | Where |
|---|---|---|
| Agree what "good" means | The plan interview | Below |
| Find the holes in a requirement | Attack the requirement | Below |
| Try the simple version first | The simpler version | Below |
| Check what you depend on | The way out | Below |
| Find out why an answer was wrong | What did it see? | Below |
| Hand over a piece of work | The brief | [Chapter 6](06-working-with-coding-agents.md#three-prompts) |
| Stop tests being weakened | The rule about tests | [Chapter 6](06-working-with-coding-agents.md#three-prompts) |
| Get a second opinion on a change | The reader | [Chapter 6](06-working-with-coding-agents.md#three-prompts) |
| Check answers against a source | The judge | [Chapter 7](07-building-evaluations.md#three-prompts) |
| Test a judge with no expert labels | Planting errors | [Chapter 7](07-building-evaluations.md#three-prompts) |
| Decide whether the test or the system is wrong | Reading failures | [Chapter 7](07-building-evaluations.md#three-prompts) |
| Map what an agent can touch | List what it can reach | [Chapter 8](08-safety-and-security.md#three-prompts) |
| Try planted text on yourself | Attack my own system | [Chapter 8](08-safety-and-security.md#three-prompts) |
| Check that the guards are on | Audit the guards | [Chapter 8](08-safety-and-security.md#three-prompts) |
| See what users get when something breaks | The failure drill | [Chapter 9](09-running-it-live.md#three-prompts) |
| Learn from real use | The weekly read | [Chapter 9](09-running-it-live.md#three-prompts) |
| Decide on a release | The release check | [Chapter 9](09-running-it-live.md#three-prompts) |
| Find the screens nobody designed | The state audit | [Chapter 10](10-designing-the-user-experience.md#three-prompts) |
| Write the error messages | The failure messages | [Chapter 10](10-designing-the-user-experience.md#three-prompts) |
| Watch a person meet a wrong answer | The wrong-answer session | [Chapter 10](10-designing-the-user-experience.md#three-prompts) |

**The plan interview** (chapter 1)

```
Ask me questions, one at a time, until this evaluation plan is filled in.
Do not suggest answers for three lines: what a good result is, the two
targets, and the failure line. Those are mine to decide.
When I do not know, write "not known" and move on.
```

**Attack the requirement** (chapter 2)

```
Here is a requirement. Do not build anything.
List every assumption in it, and what breaks if it is wrong.
List every rule you could not write a test for.
List every question that only the client can answer.
Number them, so I can answer by number.
```

**The simpler version** (chapter 3)

```
Here is the job, and my cases. Build the simplest version that could work:
plain code, or a single call to a model.
Run it on the cases. Show me the result, and three real cases it got wrong.
Do not add a step until I have seen them.
```

**The way out** (chapter 4)

```
List every library, service and tool server this project depends on.
For each: the problem it solves in one sentence, its licence and owner, what
it can read, write and spend, and what we would do if it shut down next month.
Mark any where you cannot name the problem.
```

**What did it see?** (chapter 5)

```
For this wrong answer, show me exactly what the model was given, in order.
Then say which it was: the fact was missing, it was buried, it was out of
date, or two sources disagreed. Quote the lines that show it.
Do not change the prompt.
```

## A real example: a stranger fills in four forms

Four of the ten forms were given to a second agent that had not read this guide. It had the code of this workbook's
chat, and one instruction: fill in a line only from what the code shows. Otherwise write "blank", or "unclear" if you
do not understand the line. This was done on 18 December 2026.

| Form | Lines | Filled in from the code | Blank | Unclear |
|---|---|---|---|---|
| Evaluation plan (chapter 1) | 12 | 9 | 3 | 0 |
| Safety sheet (chapter 8) | 13 | 9 | 2 | 2 |
| Run sheet (chapter 9) | 13 | 9 | 3 | 1 |
| State sheet (chapter 10) | 14 | 9 | 5 | 0 |
| **All four** | **52** | **36** | **13** | **3** |

Eight of the 36 were filled in only in part. The counts are mine, from its report.

**The three unclear lines were faults in the forms.** "All three in one session?" did not say which three. "Guards read
from the settings on" did not say which settings. "Daily questions" read like a count of what users ask. All three
have been rewritten in chapters 8 and 9.

**Twelve of the 13 blanks are work to do.** The thirteenth does not apply, because the chat takes no actions. Nobody is
named as the person who decides what a right answer is. No cases are held out. Nobody is told when the chat breaks. No
way back is written down. There is no way to report a wrong answer.

**It also found what the earlier chapters had missed.**

- The page sends the earlier turns of a conversation back to the server, and the server does not check them. So a
  reader can write the chat's own past answers. Chapter 8 listed who can write to what the chat reads, and missed this.
- The notes beside the test set say that half of its questions should have no answer. The check asks for an eighth. The
  set has 5 of 32.
- The same notes say that the test set was written before the chat. This repository began as a clean copy with no
  history, so both arrive in its first commit, and the order can no longer be shown.

**What it teaches**

1. **A blank is a fact about the system. An unclear line is a fault in the form.** Only someone who did not write the
   form can tell you which is which.
2. **Filling in a form is a review.** It found three things that the earlier chapters had not.
3. **One reader, one system.** The stranger was an AI agent, and so was the author of the forms. A person who runs a
   different kind of system will stumble in other places.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Filling in the form after the work | It records the decision. It does not make it | Fill it in first, and date it |
| Guessing to avoid a blank | The next reader trusts the guess | "Not known", a name and a date |
| Ten forms for a small fix | People stop using any of them | One sentence and a failing test |
| A form that only its author has read | You do not know whether it is clear | Hand it to someone else |
| Pasting a prompt and trusting it | It was written for another model and another job | Put in your facts, and run your cases |
| A list that only grows | It gets ticked and not read | Cut what never changes a decision |

## How to know it worked

- [ ] The forms are in the repository, each with a date.
- [ ] Someone who did not write a form has filled it in or read it.
- [ ] At least one blank line became a piece of work.
- [ ] Every prompt you copied has been run on your own cases.
- [ ] You have removed a line from a list.

## Copy this: where the pages live

```
docs/
  requirement.md        one per feature               ch 2
  evaluation-plan.md    written before the first run  ch 1
  approach.md           what was tried, what is kept  ch 3
  tools.md              one entry for each tool       ch 4
  context-plan.md       what the model is shown       ch 5
  safety.md             reach, keys, guards           ch 8
  run-sheet.md          cost, speed, the way back     ch 9
  states.md             one table for each screen     ch 10
evals/
  cases                 every case with its "why"     ch 7
  judge-record.md       the judge's two figures       ch 7
reviews/
  one page for each change that matters               ch 6
```

## Sources

All opened on 18 December 2026. The figures come from the abstracts.

- Alex Haynes and others, [A Surgical Safety Checklist to Reduce Morbidity and Mortality in a Global
  Population][k-haynes] (2009). 3,733 patients before, 3,955 after.
- David Urbach and others, [Introduction of Surgical Safety Checklists in Ontario, Canada][k-urbach] (2014). Over
  100,000 operations in each period.
- Angelika Romanou and others, [Brittlebench][k-brittle] (2026). Questions from public test sets, changed without
  changing their meaning.
- Anthropic, [Prompting best practices][k-prompting].

[k-haynes]: https://pubmed.ncbi.nlm.nih.gov/19144931/
[k-urbach]: https://pubmed.ncbi.nlm.nih.gov/24620866/
[k-brittle]: https://arxiv.org/abs/2603.13285
[k-prompting]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
