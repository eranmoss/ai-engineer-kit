# 10. Designing the user experience

**The rule: design the wrong answer first. People act on what the screen shows, so the screen must show how far to
trust it, how to check it, and how to undo it.**

The earlier chapters make the system right more often. This one is about the times it is not: what a person sees when
the model is unsure, wrong, slow or down.

## What the evidence says

**People accept what looks sure.** In [one study on three sets of tasks][u-bansal], explanations from the AI
"increased the chance that humans will accept the AI's recommendation, regardless of its correctness". In
[another][u-steyvers], longer explanations made people more confident, even when the answers were no more accurate.

**Models sound sure when they are wrong.** A [2024 study][u-zhou] found that the models of the time rarely expressed
doubt, even in wrong answers. When they were asked to say how confident they were, 47% of their confident answers were
wrong.

**"I'm not sure" helps, and the wording matters.** With [404 people answering medical questions][u-kim], an answer that
began "I'm not sure, but..." made them agree less often, and get more answers right. The impersonal "It's not clear,
but..." had a weaker effect that could have been chance.

**More detail can backfire.** In a [2026 study with 192 people][u-gran], marking doubt word by word made them agree
with the AI more. Marking it step by step made them check outside sources less.

**A citation looks like proof.** An audit of [four AI search engines][u-liu] found that only 51.5% of their sentences
were fully supported by the sources they cited. [Legal research tools][u-magesh] sold as free of invented facts were
wrong 17% to 33% of the time.

**Making people think works, and they like it less.** With [199 people][u-bucinca], three designs made them stop and
think: decide first, ask to see the AI's answer, or wait for it. These cut blind acceptance, compared with simply
showing an explanation. People gave the lowest ratings to the designs that cut it most.

## When it applies

Any screen where a person reads what a model wrote, or acts on it. That includes an internal tool with three users. It
matters less for a pipeline that nobody reads. There, the alarms of chapter 9 are your screen.

## How to do it

### 1. List the states before you draw anything

| State | The person needs to know |
|---|---|
| Working | That it started, and roughly how long |
| Answer | Where it came from |
| Not sure | Which part, and how to check |
| No answer | That this is not an answer, and where to go next |
| Wrong, found later | How to say so, and how to undo it |
| Asking permission | Exactly what will happen |
| Slow, down, or at its limit | Whether their work is safe, and what to do |

Most teams design the second row. Google's guidebook adds [the state nobody sees][u-pair-err]: the system is wrong, and
"neither the user nor the system register an error". Only a way to report it, and a history to go back to, cover that
one.

### 2. Say what it is for on the first screen

One sentence on what it does. Two or three examples of what to ask. One line on what it is bad at. Microsoft's
[18 guidelines for products with AI][u-hax] begin at this point, before the first answer. Ask also whether it should be
a chat at all (chapter 4).

### 3. Show doubt in words, and where it applies

- **Three levels at most,** each tied to something you can check: "found in the source", "put together from several
  places", "not found".
- **In the first person, next to the claim:** "I could not find this in the document". A line at the bottom of every
  page that says "AI can make mistakes" is read once.
- **"Can't tell" is an answer** (chapter 7). Give it its own look.
- **No decimals.** Google warns that [number scores][u-pair-trust] "presume your users have a good baseline
  understanding of probability", and that a misleadingly high one "may cause users to blindly accept a result".

### 4. Make checking cheaper than trusting

Link to the exact passage, not to the document. Show the words that were used. Let code confirm that the link exists
before anyone sees it (chapter 8). People skip a check that costs more than the answer is worth:
[five studies with 731 people][u-vasc] found that explanations can reduce blind acceptance when they make checking
easier.

### 5. Make a refusal look different from an answer

A different look, a label, and a next step: the nearest thing it did find, who to ask, or how to ask again. Google's
advice is to ["explain why a certain result couldn't be given and provide alternative paths forward"][u-pair-err].

### 6. Make fixing cheaper than accepting

- Edit in place, undo, dismiss, try again.
- One click to say "this was wrong" (chapter 9).
- Anything that goes to another person starts as a draft that a person sends.

### 7. Ask permission rarely, and say exactly what will happen

- Show the thing itself: the message, the change, the amount. Not a summary of it.
- Put the part that cannot be undone first.
- Make the safe choice the default.
- Keep approvals few. People accept nearly all of them when there are many (chapter 8).

For a decision that matters, ask for the person's own answer before you show the model's. They will like it less. Decide
whether that is a price worth paying.

### 8. Design the wait

Within a second, show that it has started. By ten seconds, show what it is doing, and let the person leave and come
back (chapter 9). For an agent, show the steps as they happen. Always show a way to stop it.

### 9. Write every failure message

Each one has three parts: what happened, whether your work is safe, and what to do now. Google's guidebook asks for
messages that tell the user ["as specifically as possible"][u-pair-err] what the system cannot do.

### 10. Watch one person meet a wrong answer

Put a wrong answer into a test session on purpose, and watch someone use it. Did they notice? What did they do next?
No review of screenshots replaces this.

### Should you show a confidence score?

- **Yes:** when explanations were [rewritten to match what the model really knew][u-steyvers], people judged its
  answers more accurately.
- **Careful:** numbers assume the reader understands probability. Finer marking made things worse in the 2026 study. And
  what a model says about its own confidence is often wrong.

**What I recommend:** no number until you have measured that it means something: of the answers marked "sure", how many
are right? Until then, show what code can check: found in the source or not, link confirmed or not. And let doubt
change what the system does, not only what it prints. An unsure system should ask, or hand over a draft.

## A real example: the states nobody designed

The chat in this workbook was audited state by state on 18 December 2026. It was asked 36 new questions about this
guide: 12 that the guide answers, 12 far outside it, and 12 that come close. The saved replies were then shown on the
real page, with the error states. Cost: 6 cents.

| State | What the reader sees | Verdict |
|---|---|---|
| Waiting | "Reading…" and nothing else, for up to 12.8 seconds (chapter 9) | Not designed |
| Answer | The text, links to the sections it used, and the cost | Good. Checking takes one click, and code has confirmed every link |
| A wrong answer | The same as a right one | Not designed |
| How sure it is | Nothing. 0 of 12 answers used a word like "may" or "not sure" | Not designed |
| Outside the guide | The text says so, and a label says "Not covered by the chosen scope." In 12 of 12 | Good |
| Close to the guide | 9 of 12 replies named a section that is close. 8 of those gave no link to it | Half designed |
| Too many questions | "That is a lot of questions in one minute. Wait a little and ask again." | Good. It says what to do |
| The model is missing | "The question service is not configured on this host." | Wrong |
| A source link to a heading with "&" in it | The link reads `&amp;` | A bug, found in this audit |
| "This answer was wrong" | There is no such button | Missing |

**The most useful refusal is the one the page cannot show.** One reply said "the guide does not cover this" and linked
to the nearest section. The page then showed the link and dropped the "Not covered" label, because it can show one or
the other. On the cookbook, the day before, 5 of 15 replies to questions with no answer were shown this way: as
ordinary answers with a source link, while the text said that the document does not have it.

**The wrong message was seen for real.** While these figures were being collected, the model command disappeared
again, for the fourth time in two days (chapter 9). Eighteen of the 36 questions got "not configured" and had to be
asked again.

**Every answer sounds equally sure.** Chapter 7 found an answer that began "nothing enforces this" and then described
the script that does. On the page it looked like every other answer: the same type, and a source link under it.

**What it teaches**

1. **The answer was designed with care. The other states are whatever the code happened to do.**
2. **A label and a link are not rivals.** A refusal needs both.
3. **Nothing was built to show doubt, so none is shown.**
4. **This is a reading of screens, not a test with people.** Nobody has been watched using this chat. Step 10 is still
   to do.

## Three prompts

**The state audit**

```
List every state this screen can be in: working, answer, unsure, no answer,
each error, each limit, asking permission.
For each, show the exact words the user sees, and take a screenshot.
Mark each one: designed, or just what the code happens to do.
Do not fix anything.
```

**The failure messages**

```
For each error this system can return, write the message the user sees.
Three parts: what happened, whether their work is safe, what to do now.
Under 25 words. No error codes, no blame, no "something went wrong".
```

**The wrong-answer session**

```
Prepare a test session of five questions for this assistant. Make one answer
wrong in a way that still reads well, and tell only me which one.
I will watch a person use it. Give me a sheet to note: did they notice, how
long it took, and what they did next.
```

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Designing only the answer | The other states are where trust is lost | List the states first |
| A warning at the bottom of every page | Nobody reads it twice | Doubt next to the claim it applies to |
| A percentage for confidence | It looks measured and is not | Words, tied to something you checked |
| A citation that nobody confirmed | It looks like proof | Confirm it in code, or leave it out |
| A refusal that looks like an answer | People read the first line and stop | A different look, and a next step |
| One message for every failure | People wait for nothing, or give up | What happened, is my work safe, what now |
| Approval for every step | People stop reading | Few approvals, for what cannot be undone |
| Testing with people only on good answers | You never see what they do with a bad one | Plant a wrong answer and watch |

## How to know it worked

- [ ] Every state in your list has words that somebody wrote on purpose.
- [ ] A refusal cannot be mistaken for an answer.
- [ ] Every source link was confirmed by code before it was shown.
- [ ] A person can say "this was wrong" in one click, and somebody reads those.
- [ ] You have watched a person meet a wrong answer.

## Copy this: the one-page state sheet

```
Screen:
What it is for, in one sentence:
What it is bad at:

State                | Exact words shown        | What the person can do next
Working              |                          |
Answer               |                          |
Not sure             |                          |
No answer            |                          |
Wrong, found later   |                          |
Asks before it acts  |                          |
Slow / down / limit  |                          |

How doubt is shown, and what it is tied to:
How a source is checked before it is shown:
How a person reports a wrong answer, and who reads it:
Watched a person meet a wrong answer on:
```

## Sources

All opened on 18 December 2026. For the papers, the figures come from the abstract.

- Gagan Bansal and others, [Does the Whole Exceed its Parts?][u-bansal] (2021).
- Mark Steyvers and others, [What Large Language Models Know and What People Think They Know][u-steyvers] (2025).
- Kaitlyn Zhou and others, [Relying on the Unreliable][u-zhou] (2024). The 47% is an average over the models tested.
- Sunnie S. Y. Kim and others, ["I'm Not Sure, But..."][u-kim] (2024). One made-up search engine, medical questions.
- [Not All Uncertainty Is Equal][u-gran] (May 2026). Medical questions again.
- Nelson Liu, Tianyi Zhang and Percy Liang, [Evaluating Verifiability in Generative Search Engines][u-liu] (2023).
  Products of that year.
- Varun Magesh and others, [Hallucination-Free?][u-magesh] (2024).
- Zana Buçinca and others, [To Trust or to Think][u-bucinca] (2021).
- Helena Vasconcelos and others, [Explanations Can Reduce Overreliance on AI Systems During Decision-Making][u-vasc]
  (2023). The task was finding the way out of a maze.
- Google, People + AI Guidebook: [Explainability + Trust][u-pair-trust] and [Errors + Graceful Failure][u-pair-err].
- Microsoft, [Guidelines for Human-AI Interaction][u-hax], from a 2019 paper. They come in four groups: at the start,
  during use, when it is wrong, and over time.

[u-bansal]: https://arxiv.org/abs/2006.14779
[u-steyvers]: https://arxiv.org/abs/2401.13835
[u-zhou]: https://arxiv.org/abs/2401.06730
[u-kim]: https://arxiv.org/abs/2405.00623
[u-gran]: https://arxiv.org/abs/2605.28571
[u-liu]: https://arxiv.org/abs/2304.09848
[u-magesh]: https://arxiv.org/abs/2405.20362
[u-bucinca]: https://arxiv.org/abs/2102.09692
[u-vasc]: https://arxiv.org/abs/2212.06823
[u-pair-trust]: https://pair.withgoogle.com/chapter/explainability-trust/
[u-pair-err]: https://pair.withgoogle.com/chapter/errors-failing/
[u-hax]: https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/
