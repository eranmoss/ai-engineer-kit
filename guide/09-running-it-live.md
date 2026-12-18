# 9. Running it live

**The rule: do not put anything live that you cannot see, cap and undo.**

The chapters before this one are about building the right thing. This one is about the day after: what it costs, how
fast it is, how you find out that it has gone wrong, and how you go back.

## What the evidence says

**The model under you has an end date.** Anthropic's [table of models][l-dep] shows seven that were retired during
2026. Two of them were a year old. The notice is at least 60 days. OpenAI promises
[at least six months][l-openai-dep] for its main models, and says a preview model can go with two weeks' notice. After
the date, your requests fail.

**It can also change with no date at all.** In [the best-known study][l-drift], one model identified prime numbers
correctly 84% of the time in March 2023 and 51% in June, under the same name. A 2026 review of
[nine model providers and seven hosts][l-silent] found that none of them publishes what an outsider would need to check
that the model being served is the one that was documented.

**Even the provider can miss it.** In 2025, [three faults in Anthropic's own servers][l-postmortem] lowered the quality
of answers over several weeks. In the worst hour, 16% of the requests to one model were affected. Users noticed first.
Anthropic wrote: "The evaluations we ran simply didn't capture the degradation users were reporting."

**"Up" does not mean "right".** A service [can pass the usual health checks while its answers drift][l-finger].

**And it is not always up.** OpenAI's [status page][l-status] showed 99.95% for its APIs from September to December
2026. That is a good figure, and it is still more than four hours a year.

**Every way of watching has a hole.** In [Anthropic's own comparison][l-evals], live monitoring is "reactive; problems
reach users before you know about them", and user feedback is "sparse and self-selected". So you need more than one.

## When it applies

Anything that other people use, and anything that runs while you are not looking: a scheduled job, an agent, a
pipeline. For a script that you run and read yourself, only step 3 applies.

## How to do it

### 1. Save every call

One record per call to a model:

```
when, and for which user or job
versions: model, prompt, tools
what went in, and what came out
tokens, cost, seconds, error
one id that joins all the steps of the same task
```

Without this, every other step in this chapter is a guess. Decide at the same time what you are allowed to keep, for
how long, and who may read it, because people type private things. A table in your own database is enough to begin
with. Chapter 4 lists the tools for when it is not.

### 2. Know three numbers

| Number | Measure this | Not only this |
|---|---|---|
| **Cost** | For one finished task, and for one day | The price of a token |
| **Speed** | The slowest tenth of calls | The average |
| **Quality** | The share of sampled answers that pass your check (chapter 7) | The thumbs-up count |

For speed, Jakob Nielsen's [three limits][l-nielsen] still hold. At 0.1 seconds it feels instant. At 1 second the
user's thought is not broken. At 10 seconds you lose their attention, so beyond that, show progress or do the work in
the background.

### 3. Put a cap on everything

| Cap | On what |
|---|---|
| Per call | A time limit, a limit on output, a limit on spend |
| Per task | A limit on steps, and a stop button that a person can reach |
| Per user | Calls per minute |
| Per day | Total spend, with a warning before the limit |

Decide beforehand what happens at the cap: it stops, or it carries on with something cheaper. A loop with no cap is a
bill.

### 4. Lower the cost and the wait, in this order

1. **Measure first.** In the example below, half of the cost was in a tenth of the calls.
2. **Reuse what repeats.** With Anthropic's [prompt caching][l-cache], text the model has just read costs a tenth of
   the normal price to read again. The saved copy lasts five minutes, and each use renews it.
3. **Use the cheapest model that passes your evaluation** (chapter 3).
4. **Send less** (chapter 5).
5. **Show the first words as they arrive.** The wait is the same. It feels shorter.

### 5. Plan each failure before it happens

| When this happens | The user sees | The system does |
|---|---|---|
| The model is slow or down | "This is taking longer than usual. Try again in a minute" | Stops waiting, tries again after a pause, then uses a second model or says it cannot answer |
| An answer fails a check in code | A slightly longer wait | Tries once more, then says it could not answer |
| The spending limit is reached | That it is paused, and who can lift it | Stops, and tells the owner |
| Something it depends on has changed | An honest "not working now" | Raises an alarm |

**Try again only when trying again can help:** a timeout, an overload. Wait longer each time. Never repeat an action
that pays or sends unless a second copy is harmless.

**Then rehearse it.** Before I ran a live demo, I ran the whole thing as a rehearsal. It found that the button to
restart a stopped build had ended up at the bottom of the page. The run sheet for the demo is a table: if this
happens, click that.

### 6. Release in steps, and keep the way back

- **Pin every version:** model, prompt, tools and judge. Save the versions with every call.
- **A new model or a new prompt is a release.** Run the full evaluation, old and new side by side (chapter 7).
- **Run it in the shadows first.** The new version answers real questions, and nobody is shown its answers.
- **Then a small share of users.** Google's engineers call it a canary: ["a partial and time-limited deployment of a
  change in a service and its evaluation"][l-canary]. Compare that share with the rest.
- **Going back is a switch, not a new release.** One setting puts the old version back. Use it once before you need it.
- **Put the retirement dates in a calendar.** Sixty days go quickly.

### 7. Watch the quality, not only the errors

- **Every day:** a small fixed set of questions, sent to the live system by the same route as a user. This is the check
  that catches a silent change. After its own incident, Anthropic said it would run its evaluations
  [continuously on the live systems][l-postmortem].
- **Every week:** read real conversations. Hamel Husain suggests ["10-20 traces weekly, focusing on outliers"][l-faq].
  Take some at random too, because complaints alone miss the problems that users do not report.
- **Always:** one click for a user to say "this was wrong".
- **Every failure you find becomes a test case** (chapter 1).

### 8. When it goes wrong

Stop the harm first: switch back, or turn the feature off. Find the cause afterwards. Then write it down
[without blaming anyone][l-blameless]: what happened, how you found out, how long it lasted, and what changes. Google's
list of reasons to write one includes "a monitoring failure". If a user told you before your own system did, that is a
second incident.

### Test more before release, or watch more after?

- **Before:** tests run on every change and cost nobody anything. But they
  ["can create false confidence"][l-evals] if they do not match real use.
- **After:** live use shows what you never thought of. But the problem reaches users first.

**What I recommend:** split it by what can be undone. Before release, test everything that cannot be taken back or that
hurts on first contact: money, safety rules, and the failure line from chapter 1. Learn the rest live, on a small share
of users, with the switch ready.

## A real example: the day the model command disappeared

The chat in this workbook was asked 120 questions on 18 December 2026, for the test in chapter 8. That gave real
figures. Up to four questions ran at once.

| | Measured |
|---|---|
| Time, the middle call | 5.2 seconds |
| Time, the slowest tenth | over 10.7 seconds |
| Time, the slowest call | 12.8 seconds |
| Cost, first question after the document changes | 0.85 cents |
| Cost, each question after that | 0.09 cents |

Fifteen of the 120 calls took longer than 10 seconds, and all the page shows meanwhile is "Reading…". About half of
the money went on 13 of the 120 calls: the ones that had to read the whole document again.

**Then it broke.** In the first run, 18 of 40 calls failed within a few minutes. The chat works by calling the Claude
Code command on my machine. Claude Code had updated itself, and for a few minutes that command was missing or half
written. It was the third time in two days.

| What I had | Did it hold? |
|---|---|
| A fast failure | Yes. The error came back at once, and nothing hung |
| Failed calls cost nothing | Yes |
| A second try, in the test. The chat itself has none | No. It came in the same second, and failed the same way |
| A message for the reader | No. With the command missing, the page says "The question service is not configured on this host". The fault passed in minutes |
| Auto-update switched off for the chat's own calls | No. Another session on the same machine did the update |
| An alarm | None. I saw it because a count looked wrong |
| Results saved after every few calls | Yes. Only the failed questions were asked again |

The chat does have caps: 90 seconds and 50 cents per question, and a limit on questions per minute. It does not keep
the questions or the answers, and on my machine it does not count the day's spending. So steps 1 and 7 of this chapter
cannot be done on it today.

**What it teaches**

1. **What you share, you do not control.** A guard on my calls did nothing about someone else's update.
2. **The error message is part of the product.** "Try again in a minute" and "not configured" send people in opposite
   directions.
3. **A second try with no wait is not a second try.**
4. **I only know this because a test was running.** In normal use, nobody would have told me.

## Three prompts

**The failure drill**

```
List every outside service, command and file this system depends on.
For each one: what does the user see if it is slow, if it is down, and if it
returns rubbish? Show me the code path and the exact message.
Do not fix anything.
```

**The weekly read**

```
Here are this week's saved conversations: a random sample, and the flagged ones.
For each: did it answer what was asked, is it right against the source, how
long did it take, what did it cost?
Group the failures by kind and count them. Write one test case for each kind.
Do not change the prompt.
```

**The release check**

```
Run the old and the new version on the whole test set.
Report, with counts: how many pass, the cost of a case, the slowest tenth.
List every case that passed before and fails now.
End with one line: release, do not release, or cannot tell.
```

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Watching only errors and uptime | A wrong answer is not an error | A daily set of questions, and a weekly read |
| Reporting the average speed | The slow tenth is what people remember | The slowest tenth |
| No limit on spending | A loop runs all night | A cap, and a warning before it |
| A model name that moves by itself | It changes under you | Pin the version, and move it on purpose |
| Going back means building again | The harm goes on while you build | A switch, tried in advance |
| Trying again at once | The same failure, twice | Wait, and wait longer each time |
| One error message for everything | People give up, or wait for nothing | Say what to do next |
| Keeping no conversations | You cannot see what went wrong | Save them, with a rule on who may read them |

## How to know it worked

- [ ] You can say what one task costs, and how long the slowest tenth takes.
- [ ] Every call, task, user and day has a cap, and you know what happens at each one.
- [ ] You have switched back to the old version once, on purpose.
- [ ] A fixed set of questions runs against the live system every day, and somebody gets the alarm.
- [ ] Somebody read real conversations this week.
- [ ] The retirement date of every model you use is in a calendar.

## Copy this: the one-page run sheet

```
System:                              Who is told when it breaks:
Live versions: model / prompt / tools / judge
Cost:  one task __   one day __   cap __   at the cap it: stops / goes cheaper
Speed: middle __   slowest tenth __   time limit __
Quality: __ of __ sampled live answers passed, on __
Daily check: __ fixed questions, run at __, alarm goes to __
If the model is down, the user sees:
If the budget is reached:
To go back: which switch, who, how long. Last tried on:
Models in use, and when each is retired:
Saved per call: __   kept for: __   who may read it: __
Last incident, and what changed:
```

## Sources

All opened on 18 December 2026. For the papers, the figures come from the abstract.

- Anthropic, [Model deprecations][l-dep] and [Models overview][l-models], which says every model ID is now a fixed
  version. The count of seven, and the ages, are my own reading of its table.
- OpenAI, [Deprecations][l-openai-dep], and its [status page][l-status]. The four hours are my own sum.
- Lingjiao Chen, Matei Zaharia and James Zou, [How Is ChatGPT's Behavior Changing over Time?][l-drift] (2023). Old, and
  still the clearest measurement.
- Sophia Abraham and Ben Bucknall, [Silent Updates][l-silent] (August 2026). Its results are marked preliminary.
- Jonah Leshin and others, [Behavioral Fingerprints for LLM Endpoint Stability and Identity][l-finger] (March 2026).
- Anthropic, [A postmortem of three recent issues][l-postmortem] (September 2025), and
  [Demystifying evals for AI agents][l-evals] (January 2026).
- Anthropic, [Prompt caching][l-cache]. Writing to the cache costs a quarter more than normal input.
- Jakob Nielsen, [Response Times: The 3 Important Limits][l-nielsen] (1993).
- Google, Site Reliability Engineering: [Canarying releases][l-canary] and [Postmortem culture][l-blameless].
- Hamel Husain and Shreya Shankar, [AI Evals FAQ][l-faq].

[l-dep]: https://platform.claude.com/docs/en/about-claude/model-deprecations
[l-models]: https://platform.claude.com/docs/en/about-claude/models/overview
[l-openai-dep]: https://developers.openai.com/api/docs/deprecations
[l-status]: https://status.openai.com/
[l-drift]: https://arxiv.org/abs/2307.09009
[l-silent]: https://arxiv.org/abs/2608.11803
[l-finger]: https://arxiv.org/abs/2603.19022
[l-postmortem]: https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues
[l-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[l-cache]: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
[l-nielsen]: https://www.nngroup.com/articles/response-times-3-important-limits/
[l-canary]: https://sre.google/workbook/canarying-releases/
[l-blameless]: https://sre.google/sre-book/postmortem-culture/
[l-faq]: https://hamel.dev/blog/posts/evals-faq/
