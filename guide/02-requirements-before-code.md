# 2. Requirements before code

**The rule: nothing goes to a coding agent until the requirement is written down, tested against reality, and says how
it will be checked.**

An agent builds what you tell it, quickly and convincingly. If you told it the wrong thing, you get the wrong thing
sooner, and its tests pass. So this is where your own time is worth most. It is also where evaluation begins: **a
requirement is finished when it says how it will be tested.**

## What the evidence says

In October 2026 a [study gave agents 100 software jobs][r-clar] based on real ones from Upwork. Each job started with
an incomplete request, as real ones do. The figures are the share of jobs that passed every acceptance test:

| What the agent had | Model A | Model B |
|---|---|---|
| The incomplete request, and no way to ask | 6% | 5% |
| The incomplete request, and a client to ask | 49% | 39% |
| The complete requirements | 75% | 71% |

Same models, same jobs. Asking questions won back between half and two thirds of the loss. The client was played by
another model, and only two models were compared this way, neither of them among the study's best. So take the
direction rather than the exact numbers.

Fixing bugs in existing code depends on it less. In [another study][r-ask], hiding details from the bug report took one
agent from 71% to 55%. My reading is that existing code answers many of the questions. A new product has no code to
ask.

**One argument to stop using.** You may have heard that a mistake in the requirements costs 100 times more to fix
later. The data behind that chart was never published. A [study of 171 projects][r-menzies] found no consistent effect
of that kind, though all of them followed one careful process. The good reason to start here is the table above.

## How much is enough

| You are doing | Write this |
|---|---|
| A small fix | One sentence on what is wrong, and a test that fails today |
| A feature | One use case with its rules and test, and the assumptions behind it |
| A new system | All of this chapter |
| A throwaway experiment | The question it answers, and the date you delete it |

More is not better. If nobody will read the page, cut it.

## How to do it

### 1. Find the real problem

What people ask for is often a symptom. I was once asked to remove duplicate listings. The real problem was that the
products had no shared identity, which is a different system.

Ask: what happens today, who does it, what does it cost them, and what would they do if this were never built? Write
the answer **in their words**.

### 2. Read what already exists

Contracts, manuals, templates, emails, spreadsheets. Keep what a source says apart from what you concluded, and note
where each fact came from. You will need that when two sources disagree.

### 3. Write use cases, all in one shape

| Field | Example: a guest cancels a booking |
|---|---|
| Actor and goal | A guest wants their money back |
| Starts when | They press Cancel on a paid booking |
| Steps and result | They see the refund before they confirm. Afterwards the booking is cancelled and the refund is sent |
| Rules | The refund follows the terms **at the time of booking**. Nobody is refunded twice |
| Test | Given a booking with free cancellation until Friday, when they cancel on Thursday, then the full amount is refunded |

Write what must **never** happen as carefully as what should. It is easy to leave out, and it is where the harm is.

If your rules come out vague, try [EARS][r-ears], a simple sentence pattern: "**When** (something happens), the system
shall (do this)", and "**If** (something goes wrong), **then** the system shall (do this)". Any form works if a test
can be written from it.

### 4. List what you are assuming

For each assumption: how sure you are, what breaks if it is wrong, and how to find out. If you cannot find out, choose
the design that works either way.

### 5. Say what is out

Write down what you are not building, and what comes later. An agent fills gaps with something reasonable. This is how
you tell it that a gap is deliberate.

## Then try to prove it wrong

Writing it down is half the work. The other half is testing it before there is any code.

| Question | How to check |
|---|---|
| Is this how the work is really done? | Someone who does the job reads the use cases and comments |
| Is the assumption true? | Measure it on real data |
| Does the flow make sense? | A clickable version with nothing behind it |
| Can only the client answer? | Send a numbered question, not the whole document |
| Can it be tested? | Write the test. If you can't, the requirement is not clear |
| What did we miss? | Ask an agent that has not seen the discussion to attack it |

Sort the open questions by **who can answer them**. An expert will answer five clear questions. Nobody answers a
40-page document.

**Let the agent help, on both sides.** It is good at asking and at finding holes. It should not answer on behalf of
the client.

```
Interview me about this feature, one question at a time, until you could
write the requirement and its tests. Ask about what must never happen, what
happens when something fails, and what is out of scope. Do not suggest
solutions. When I don't know, record it as an open question with who could
answer it.
```

```
Read this requirement as someone who has to build it tomorrow and cannot ask
anything. List: every place where two reasonable people would build different
things, every rule with no test, every assumption written as a fact, and every
case it does not mention. Do not fix anything.
```

The first follows a [practice from the Claude Code guide][r-cc]: have the agent interview you, write the result to a
file, then build in a **fresh session**, so it starts from the document and not from the chat.

## The gate: ready to build

Nothing goes to a coding agent until every line is true.

- [ ] The problem is written in the words of the person who has it.
- [ ] Every use case has its rules and its test.
- [ ] Both mistakes have a target: doing it when it shouldn't, and not doing it when it should (chapter 1).
- [ ] The assumptions are measured, or marked as a risk somebody accepted.
- [ ] No open question touches this piece. If one does, this piece waits and the rest goes ahead.
- [ ] "Done" is a list of checks, each with how it is checked.
- [ ] Someone other than the author has read it, and their comments are closed.

## Hand it over, and keep it true

- **One use case at a time,** with its rules and its test. The test is written first, and seen to fail.
- **The requirement decides what, the design decides how.** If they disagree, the agent stops and asks.
- **When building proves the requirement wrong,** change the requirement in the same piece of work as the code.
- **Let tests carry the memory.** Prose goes out of date silently. A test that no longer matches fails.

## Is this just waterfall again?

It is a fair question, and experienced people ask it about "spec-driven development", where an agent writes long
specifications and then builds from them.

- Birgitta Böckeler [tried three of these tools][r-bockeler]. For a small bug, one was "a sledgehammer to crack a nut",
  and she would rather review code than all the documents. Agents still ignored some of the instructions.
- François Zaninotto calls it [a step in the wrong direction][r-zaninotto]: too much text, and double the review.
- Markus Eisele lands in the middle: [find where the total cost is lowest][r-eisele]. For a small task that is the goal,
  a few examples, what is not wanted, and how it will be accepted.

**What I recommend.** They are right about the documents. So judge a requirement by the mistakes it catches, not by its
length:

| Waterfall | This |
|---|---|
| Everything written before anything is built | One use case ready, then built |
| Finished when it is signed | Finished when it can be tested |
| Changing it is a failure | Changing it is normal, together with the code |
| An agent writes pages for people to approve | People decide, and an agent asks questions and finds holes |

## A real example: one caught, one lost

The requirements of [co-room](https://github.com/eranmoss/co-room) were written on the morning of 8 September, before
any code. Two things happened to them that same morning.

**Caught, in 68 minutes.** In the first version, a model read the chat and worked out what was decided. The note on the
change says what was wrong with that: such a model knows nothing about the code being discussed, and cannot answer a
question like "what does this do today?" So the requirement was reversed, and the room's agent would run inside the
repository itself. The agent had not been written yet, so nothing had to be thrown away.

**Lost, in one sentence.** The first version also said what to build first: a test set of conversations, before any
room. If the agent could not tell a decision from a passing thought, "stop and rethink before building anything else".
Fifty minutes later that was gone, and the build order said the next step "does not wait for it". The introduction
still said "before any room exists", so the document now contradicted itself. The room was built that day. The test set
arrived ten weeks later, and the agent did badly on real meetings (chapter 1).

**What it teaches**

1. **Try a real question on it.** One thing a user would ask was enough to show the design could not work.
2. **A gate that is only a sentence can be edited away.** Make it a check that fails, or give it to someone who is not
   building.
3. **Search for the old rule when you change it.** The two halves of that document disagreed, and nobody noticed.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Writing the solution as the requirement | "Add a filter" hides the problem, so nobody can suggest better | Write the problem and the result |
| "Fast", "easy", "secure" | Everyone agrees and everyone builds something different | A number, or an example |
| Only the happy path | The agent invents the rest | Ask what happens when each step fails |
| The agent writes it and you skim it | It sounds complete, and its guesses look like facts | Every claim has a source or is marked as an assumption |
| Starting on the code "while we wait" | The code becomes the argument for the requirement | Build the pieces with no open questions |
| Asking experts to read everything | They approve without reading | A short list of questions each |
| Never going back to it | The next agent builds from a page that is wrong | Change it with the code, or delete it |

## How to know it worked

- [ ] The agent's questions are about how, not about what.
- [ ] At least one requirement changed because of a check, before any code.
- [ ] When something is built wrong, you can say whether the requirement or the code was wrong.
- [ ] A new person can read it in ten minutes and say what is out of scope.
- [ ] Rework comes from new information, not from questions you could have asked.

## Copy this: the one-page requirement

```
Problem, in the user's words:
Who has it, how often, what it costs them:
What good looks like:            one sentence

Use case:                        actor and goal
  Starts when:
  Steps and result:
  Rules, including never:
  Test:                          given / when / then

Mistake A and its target:        does it when it shouldn't
Mistake B and its target:        doesn't when it should
Assumptions:                     how sure / what breaks / how to find out
Open questions:                  who can answer, by when
Out of scope, and later:
Done means:                      check, and how it is checked
Read by:                         a name, not the author
```

## Sources

All opened on 17 December 2026.

- Jialei Li and others, [SWE-Clar][r-clar] (October 2026). The table above is their Table 6. Model A is GPT-5.6 Luna, and
  model B is GLM-5.3 Flash.
- Nicholas Edwards and Sebastian Schuster, [Ask or Assume?][r-ask] (2026). Agents given bug reports with details removed.
- Tim Menzies and others, [Are Delayed Issues Harder to Resolve?][r-menzies] (2016). The evidence on the cost of late
  fixes.
- Birgitta Böckeler, [Understanding Spec-Driven Development][r-bockeler] (October 2025), François Zaninotto,
  [The Waterfall Strikes Back][r-zaninotto] (November 2025), and Markus Eisele, [The Right Amount of Spec][r-eisele]
  (July 2026). Read all three before choosing a specification tool.
- Alistair Mavin, [EARS][r-ears]. The sentence patterns, from their author.
- Anthropic, [Claude Code best practices][r-cc]. The interview, and starting fresh.

[r-clar]: https://arxiv.org/abs/2610.31854
[r-ask]: https://arxiv.org/abs/2603.26233
[r-menzies]: https://arxiv.org/abs/1609.04886
[r-bockeler]: https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
[r-zaninotto]: https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html
[r-eisele]: https://www.oreilly.com/radar/the-right-amount-of-spec-for-agentic-development
[r-ears]: https://alistairmavin.com/ears/
[r-cc]: https://code.claude.com/docs/en/best-practices
