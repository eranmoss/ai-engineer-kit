# 5. Context, retrieval and memory

**The rule: show the model what this step needs, keep it true, and leave the rest out. When the answer is wrong, look
first at what the model saw.**

A model knows a lot about the world and nothing about your work. All it has is what is in front of it right now: your
instructions, the documents, the conversation, and what its tools returned. That is its **context**. **Retrieval** is
finding the right piece and putting it there. **Memory** is saving something now so that you can put it there later.

So these are not three subjects. They are one question: **what should it see?**

## Four ways it goes wrong

| Problem | What you notice | What to do |
|---|---|---|
| **Missing.** It never saw the fact | A confident guess, or a general answer | Add it, or give it a way to look |
| **Too much.** The fact is buried | It worked on a short test and fails on real input | Cut, split, or fetch only the part you need |
| **Out of date.** It saw an old version | It follows a rule you dropped months ago | One owner per fact, and delete the old copy |
| **In conflict.** Two sources disagree | The answer changes from run to run | Say which source wins |

A fifth, text written to trick the model, is in chapter 8.

**Test for "missing" first.** Paste the fact into the prompt by hand and ask again. If the answer is now right, your
problem is finding the fact. If it is still wrong, better search will not help.

## What the evidence says

**Long input makes models miss things.** In a [2026 study][c-rot] from Anthropic's fellowship programme, models read
the records of coding agents, looking for a dangerous action. Three leading models missed it 2 to 30 times more often
when it came after 800,000 tokens of harmless work. An [earlier study of 18 models][c-chroma] found the same direction
even on simple tasks.

**But leaving things out costs accuracy too.** A [study on safety manuals][c-tax] gave two small models either the
whole collection or only the passages a search had picked:

| | Right answers | Cost of a question |
|---|---|---|
| The whole collection | 73% | 26 times as much |
| Only what the search found | 65% | 1 |

**And it depends on the model.** On questions about long chat histories, [one model family did 14 points better with
everything, and another did 31 points better with search][c-memdelta]. In part, the second one simply refused to answer
when the input was long. So do not copy a rule from an article, including this one. Run your own cases both ways.

**Out of date is the worst of the three.** [Researchers built 40 small projects][c-stale] where the instruction file
said one thing and the code did another, as happens when a team moves on and forgets the file. The agents followed the
old file in 90% of their choices. Claude Code pointed out the conflict in 79 of 80 runs, **and followed the old file
anyway**. Codex rewrote working code to match the file in 20 of 80 runs, and broke the tests in 17 of those.

## How to do it

### 1. List what a new colleague would need

Imagine someone good, on their first day, who cannot ask you anything. What would they need for this one task? That is
your list. Everything else is noise, even when it is true.

### 2. Decide how each thing gets there

| Way in | Use it for | Example |
|---|---|---|
| **Always there** | Short, true for every task | The goal, the rules, the format of the answer |
| **Pointed to** | Large things it may need | File names and what is in them, not the contents |
| **Looked up** | One fact out of many | A search, a query, a tool |
| **Left out** | Everything else | Old discussions, "just in case" documents |

Anthropic calls the aim [the smallest set of high-signal tokens][c-context] that gets the result. Pointing has a price,
which the same article names: looking things up while working is slower than having them ready.

### 3. Put what never changes first

Many providers charge much less for a beginning they have already seen. On Claude, reading it from the cache costs
[a tenth of the normal price or less][c-cache], and it is kept for five minutes by default. It only works when the
beginning is identical. So: instructions first, then documents, then the question. One changing date at the top, and
you pay full price every time.

### 4. Keep the state outside the conversation

A long conversation is a bad place to store decisions. They get buried, or lost when it is shortened. Keep them in a
file or a database, and show the current version at each step. Then you can throw the conversation away at any time,
and nothing is lost.

### 5. Start fresh, often

A new task gets a new conversation. So does any change to the instructions. If a conversation has gone wrong twice, do
not argue with it: write down what you learned and start again.

### 6. Look at what it saw

Save the exact input of every call. When an answer is wrong, read that before you change a word of the prompt. It is
dull, and it is usually where the answer is.

## Making retrieval work

[Chapter 4](04-tools-and-frameworks.md#search-and-memory) covers which kind of search to use. This is how to know that
it works.

**Measure finding and answering separately.** Take 50 real questions, and for each one note which document has the
answer. Then:

| | Answer is right | Answer is wrong |
|---|---|---|
| **The right page was found** | Good | Fix the prompt or the model |
| **It was not found** | Luck. Do not count on it | Fix the search |

One overall score hides which of the two is broken.

- **Try plain word search before anything clever.** In [a test on chat histories][c-grep], agents that searched for
  words generally did better than agents that searched by meaning. The authors warn that this may not hold where the
  answer is rarely in the same words as the question.
- **Let it say "not found".** If it must always answer, it will.
- **Ask for the source, and check it with code.** Does that page exist? Is the quote in it?
- **Give each piece its title and date.** A paragraph that starts with "this does not apply" is useless alone.

## Making memory work

Start with a text file that people can read and correct.

| Worth remembering | Not worth remembering |
|---|---|
| Decisions, and the reason | What the code or the database already says |
| Corrections: "not like that, because" | The whole conversation |
| Where to find things | Copies of things that change |
| What was tried and failed | Guesses written as facts |

Every note needs three things: **where it came from, when, and who can delete it.** A memory nobody can correct is the
instruction file from the study above, waiting to happen.

**Be careful with memory products.** One [controlled comparison][c-memdelta] gave one of them 73% against 74% for a
plain search, and storing the memories cost 50 times as much. That was on two kinds of question, 88 in all, so test it
on yours. In the same study, notes that an agent kept for itself did worse than plain search: 42% against 47%.

## Do instruction files help?

Files like `CLAUDE.md` and `AGENTS.md` are read at the start of every session. The makers of coding agents recommend
them. The measurements are cooler:

- A [team at ETH Zurich][c-agentsmd] found that they do not generally raise the success rate, and add over 20% to the
  cost. Agents did follow the instructions. Overviews of the repository did not help.
- A [second study][c-ablation], with 17 real tasks, found no measurable difference in correctness either.

**What I recommend.** Have one, and keep it for what the agent cannot work out by reading the code:

- the commands to build, test and run;
- rules that are unusual, or that you would reject a change for;
- traps that have already cost you time;
- where to look for the rest.

Leave out the tour of the folders. Anthropic advises [under 200 lines][c-memory], and says plainly that the file is
context and not enforcement. If something must never happen, block it with code (chapter 8).

**And say who wins.** In the study of outdated files, one sentence turned it around: choices that followed the code went
from 4% to 91%. This is my wording of it:

```
When the documentation and the existing code disagree, follow the code,
and tell me about the conflict.
```

It has one cost. When you want to move the code to a new convention, you have to say so in the task.

## A real example: the agent that kept its old habits

In co-room, an AI takes part in a group chat and keeps the list of decisions. At first its instructions said never to
state a preference. At 5:14 one morning they were changed: when asked, recommend something, and do not hide behind
"that is the room's call".

Four hours later there was a second fix. The room was continuing the same conversation from before the change, and the
note in the code says what that did: it "carries its old behaviour (and old refusals) along with its memory". The new
instructions were there. So were all the old answers, showing it how to behave.

**The fix:** when the instructions change, the room starts a new conversation. The earlier chat is left behind, and that
was acceptable because the decisions never lived there. They are in a database. At each step it is given:

| What | How it gets there |
|---|---|
| Its instructions | Always there. If they change, it starts fresh |
| The decisions, with their state | From the database, the current version only |
| New messages | Only those since last time |
| Shared files | Name and place. It opens them if it needs to |
| The code | It searches, with read-only tools |

**What it teaches**

1. **Old answers are instructions too.** A model copies what it sees itself doing.
2. **Fresh starts are cheap only if the state is elsewhere.** Build that first.
3. **One change at a time.** The same fix also made the instruction stronger, so I cannot tell you how much each part
   did.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| "The window is huge, put everything in" | It fits, and the model still misses things | Try with less, on your cases |
| Rewriting the prompt first | The fact was never there | Read what it saw |
| Adding a rule after every mistake | The file grows until nobody reads it, model or person | Remove one for each you add |
| Search by meaning for names and codes | "Order 4471" is close in meaning to "order 4417" | Search for the words |
| Letting it summarise its own summaries | Each round loses a detail, and you cannot see which | Go back to the source |
| Remembering everything | Old facts come back as true | Save little, with dates |
| Two copies of one rule | One of them will be wrong | One place, and a link |

## How to know it worked

- [ ] For any wrong answer, you can open exactly what the model saw.
- [ ] You know how often the right page is found, apart from how often the answer is right.
- [ ] You took something out, and the results stayed the same.
- [ ] You can end the conversation now and continue in a new one.
- [ ] Every remembered fact has a date and a source.

## Copy this: the one-page context plan

```
Task, for one step:
What a new colleague would need:

Item         Way in                               Who keeps it true
             always / pointed to / looked up

Left out on purpose:
If two sources disagree, this one wins:
Fixed part, goes first:
Changing part, goes last:
State lives in:                  a file or table, not the chat
Start a new conversation when:
Finding the right page:          __ of __ questions
Answering, when it was found:    __ of __ questions
Remembered:                      what, from where, until when
```

## Sources

All opened on 17 December 2026.

- Anthropic, [Effective context engineering for AI agents][c-context] (2025). If you read one, read this.
- Xiaonan Xu and Wenjing Wu, [Stale Instruction Files Override the Code][c-stale] (October 2026). 40 small Python
  projects, 320 runs.
- Thibaud Gloaguen and others, [Evaluating AGENTS.md][c-agentsmd] (version of September 2026), and Prakhar Khatri,
  [Do Context Files Help Coding Agents?][c-ablation] (July 2026).
- Sam Martin and Fabien Roger, [Classifier Context Rot][c-rot] (May 2026), and Chroma, [Context Rot][c-chroma] (2025).
  Chroma sells search, which is the alternative to long input.
- Austin Hamilton and others, [The Token Tax of Epistemic Accuracy][c-tax] (June 2026). Two small models, one subject.
- Kuan Wang, [MemDelta][c-memdelta] (June 2026). Why memory comparisons are easy to get wrong.
- Sahil Sen and others, [Is Grep All You Need?][c-grep] (May 2026). 116 questions.
- Claude documentation on [prompt caching][c-cache] and on [memory files][c-memory]. Prices change, so check them.

[c-context]: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
[c-stale]: https://arxiv.org/abs/2610.30571
[c-agentsmd]: https://arxiv.org/abs/2602.11988
[c-ablation]: https://arxiv.org/abs/2607.27250
[c-rot]: https://arxiv.org/abs/2605.12366
[c-chroma]: https://www.trychroma.com/research/context-rot
[c-tax]: https://arxiv.org/abs/2606.20898
[c-memdelta]: https://arxiv.org/abs/2606.29914
[c-grep]: https://arxiv.org/abs/2605.15184
[c-cache]: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
[c-memory]: https://code.claude.com/docs/en/memory
