# 3. Choosing the approach

**The rule: use the simplest thing that passes your cases. Move up one step only when you can show what the simpler
one got wrong.**

Every step up gives the model more freedom. It also makes the system slower, dearer and harder to test. Teams often
start at the top, with an agent, because that is what the demo showed. Start at the bottom instead. The cases you
collect there tell you whether the next step is worth it.

## The six steps

| | Approach | Use it when | What you take on |
|---|---|---|---|
| 1 | **Plain code** | You can write the rule down | Rules to maintain |
| 2 | **A small trained model** | Fixed labels, many labelled examples, high volume | Data to label, and retraining |
| 3 | **One model call** | The answer can be given in one go, from what you hand it | Answers that vary, and a test set |
| 4 | **A workflow:** several calls, in an order your code decides | You know the steps in advance | More places to fail, each needing its own test |
| 5 | **One agent:** the model decides the next step | You cannot know the steps in advance | Cost and time you cannot predict |
| 6 | **Several agents** | The work splits into independent parts | Agents that misunderstand each other |

The line between 4 and 5 is who decides what happens next. In a workflow it is your code. In an agent [it is the
model][a-agents].

## Choose in five questions

Stop at the first yes.

1. **Can you write the rule down, and will it stay short?** Plain code.
2. **Are the labels fixed, with many examples and a lot of volume?** A small trained model.
3. **Could a person answer in one go, from one page you give them?** One model call.
4. **Can you draw the steps before you start?** A workflow.
5. **Can you check the result, and undo it?** One agent.
**All five no?** Then it is not ready for an agent either. Find a check, or keep a person doing the job.

Several agents are left out on purpose. You get there only from one agent, with proof that one was not enough.

**Decide for each step, not for the whole product.** Most good systems are a mix:

| Give it to | What |
|---|---|
| **Code** | Money, dates, counting, permissions, limits, and anything that must never happen |
| **A model** | Reading messy text, comparing meaning, drafting, explaining |
| **A person** | What cannot be undone, and what nobody can check |

And let code check the model where it can. In co-room the model must quote the message that shows somebody agreed.
Code then checks that the quote is really in that message. If it is not, that support does not count.

## What the evidence says

**A small model can beat a large one.** [One study][a-class] sorted the same texts with small models trained for the
job and with two large models:

| Task | Small trained models | Large models |
|---|---|---|
| News by topic | 94 to 95% | 88 to 91% |
| Film reviews, good or bad | 93 to 95% | 96% |
| Cost of a million news items | $6 to $10 | $276 to $1,272 |

It is one author's preprint, and the small models needed labelled examples to learn from. Still, for fixed labels at
high volume, try the small one before you pay for the large one.

**Small errors add up.** Suppose each step is right most of the time, and nothing catches the mistakes:

| Each step is right | After 5 steps | After 10 | After 20 | After 50 |
|---|---|---|---|---|
| 99% | 95% | 90% | 82% | 61% |
| 95% | 77% | 60% | 36% | 8% |

This is arithmetic, not a measurement, and good agents do notice some of their own mistakes. But it shows what to
do: use fewer steps, and put a check between them.

**More agents help some work and harm other work.** [Researchers at Google and MIT][a-scale] compared one agent with
teams of agents on six kinds of task:

| Task | Teams compared with one agent |
|---|---|
| Financial analysis, which splits into parts | 57% to 81% better |
| Fixing code | 2% to 15% worse |
| Planning where each step depends on the last | 39% to 70% worse |

The cost rises too. Anthropic's research system, with several agents, did [90% better than one agent on its own
test][a-multi]. It also used about 15 times the tokens of a chat, where a single agent uses about 4 times. The same
article, from 2025, says most coding work has fewer parts that can run side by side.

## Which model

1. **Start with a strong one.** It shows what is possible. If a strong model fails, look at the requirement and
   the context before you blame the model.
2. **Then go down.** Try cheaper ones on the same cases, and keep the cheapest that passes. OpenAI gives
   [the same advice][a-openai].
3. **Set how hard it thinks.** Many models have a setting for this. Try the lowest one that passes, because you
   pay for the thinking too.
4. **Test again when the version changes.** Never let it change without you knowing.

A strong model is worth its price when a mistake is expensive and nothing would catch it. Ask:

| Question | Cheaper model | Stronger model |
|---|---|---|
| Is the answer already in the text? | Yes: extract, sort, translate | No: judge, design, plan |
| Can code check the answer? | Yes | No |
| How often does it run? | Thousands of times | Once, and much depends on it |
| Can you take it back? | Yes | No |

**Cheap first, strong when it fails.** Run the cheap model, check the answer, and send only the failures up. You
then know how many needed the strong one. Without a check this does not work, because nothing tells you that it
failed.

**A check is often worth more than a better model.** A better model makes fewer mistakes. A check stops the ones it
can see, whichever model made them.

## Before you choose an agent

An agent is right when the steps cannot be known: finding a bug, researching a question, working through files nobody
has sorted. Have these five things first.

- [ ] **A check** on the result that the agent did not write.
- [ ] **A way back.** It works on a copy, a branch or a draft.
- [ ] **Limits** on steps, time and money, enforced by code.
- [ ] **Small access.** Only the tools this job needs.
- [ ] **A stopping point** where a person decides, before anything that cannot be undone.

## When the simple choice is the wrong one

"Keep it simple" can be taken too far. Google's own rules for machine learning say both things:
[launch without it if you can][a-google], and then "choose machine learning over a complex heuristic", because a
complex set of rules cannot be maintained. OpenAI lists [rules that are hard to maintain][a-openai] as one of three
good reasons to build an agent.

**Signs that you have outgrown your step:**

- Each new rule fixes one case and breaks another.
- The list of exceptions is longer than the rule.
- Your workflow has a branch for everything, and real cases still fall outside it.
- The cases still fail after you have improved the instructions and the context.

Move up **one** step, for **that part only**, and run the same cases on both.

## Real examples

### A check that needed two steps, not one

Travel products had to be screened for risky content, such as animal attractions or firearms. This is how many of 278
products each version sent to a person:

| Version | Flagged |
|---|---|
| A list of single words | 85 |
| A list of phrases | 36 |
| The phrases, then a model reads each one in context | 5 |

The single words flagged a Colosseum tour because of its lions. Better rules did most of the work, and the model was
needed only for the last part. **What is missing:** nobody measured how many risky products slipped through. A shorter
list is not proof of a better one (chapter 1).

### Three approaches in one system

The job was to find which travel listings, from different sellers, are the same product. In one city that meant
157,001 possible pairs. Asking a strong model about all of them would have been slow and expensive.

| Step | Who decides | How many |
|---|---|---|
| Could these two listings match at all? | Plain rules | 157,001 pairs down to 29,662 |
| How alike are their options? | A cheap model | 57,554 pairs of options read |
| Are they the same? | A strong model | 3,243 asked, 787 accepted |

The strong model saw 6% of what the cheap one read, and it changed the answer on a quarter of those. That is what you
want to pay for. On three other cities kept aside for testing, 68 of the 74 matches it made were right, and it found
68 of the 95 that exist.

**What it teaches**

1. **Order them by price.** The free step goes first, and the dearest sees only what is left.
2. **The strong model goes where it can change the answer,** not everywhere, to be safe.
3. **The first step can lose things for good.** In one city a single sight had been recorded four times, so 28% of the
   pairs among its listings were never compared. No model can fix a pair it never sees. Test the simple step for what
   it throws away.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Starting with an agent | You cannot tell which part is failing | One call first. See where it breaks |
| A model for sums, dates or permissions | Usually right is not enough there | Code |
| A bigger model instead of a check | You pay on every call, and still cannot say it is right | Write the check |
| A team of agents with job titles | They pass mistakes to each other | One agent with good tools |
| Splitting work that depends on itself | Each agent works from an old picture | Keep it in one place |
| Measuring only the final answer | You do not know which step to fix | Cases for each step as well |
| Never going back down | Models improve, and old steps stay | Remove a step each release, and run the cases |

## How to know it worked

- [ ] You can say what the simpler version got wrong, with examples.
- [ ] You have the cost and time of one run, and of the worst run.
- [ ] Every step has its own cases, including what it throws away.
- [ ] Taking any part out makes the results worse. If not, take it out.
- [ ] Someone new can draw the system in five minutes.

## Copy this: the one-page approach

```
Job, in one sentence:
Simplest version we tried:       step 1 to 6
  Result on our cases:
  What it got wrong:             three real examples
Chosen step, and why:

Part            Who decides               How it is checked
                code / model / person

Model, version, thinking level:
  Cheaper one tried:             result
Cost and time:                   usual run / worst run
Limits:                          steps, time, money
What it must never do, and the code that stops it:
Move up when:
Move down when:
```

## Sources

All opened on 17 December 2026.

- Anthropic, [Building effective agents][a-agents] (2024). The difference between a workflow and an agent, and five
  kinds of workflow. If you read one, read this.
- Anthropic, [How we built our multi-agent research system][a-multi] (2025). When several agents pay off, from a company
  that sells the tokens.
- Yubin Kim and others, [Towards a Science of Scaling Agent Systems][a-scale] (version of April 2026). 260 combinations
  of model, task and team. The code-fixing task used small samples.
- Alberto Andres Valdes Gonzalez, [Cost-Aware Model Selection for Text Classification][a-class] (February 2026). The
  large models were GPT-4o and Claude Sonnet 4.5.
- OpenAI, [A practical guide to building agents][a-openai]. One agent first, and how to choose a model.
- Martin Zinkevich, [Rules of Machine Learning][a-google]. Written before today's models, and still useful.

[a-agents]: https://www.anthropic.com/engineering/building-effective-agents
[a-multi]: https://www.anthropic.com/engineering/multi-agent-research-system
[a-scale]: https://arxiv.org/abs/2512.08296
[a-class]: https://arxiv.org/abs/2602.06370
[a-openai]: https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
[a-google]: https://developers.google.com/machine-learning/guides/rules-of-ml
