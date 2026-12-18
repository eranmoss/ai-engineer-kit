# The AI Development Guide

How to build software with AI, and how to build software that has AI inside it, so that you can tell whether it
works. Written from systems I have built, and checked against what others have published.

It is in the order you need it. Every chapter has the same parts: the rule, when it applies, how to do it, a real
example, common mistakes, how to know it worked, and sources.

**For** engineers and small teams who build with AI. You do not need a machine learning background.

**Short on time?** Read chapters 1, 3, 7 and 8: how to judge a result, how to choose an approach, how to build the
tests, and what can go wrong. About 10,000 words, or 40 minutes.

| # | Chapter | The question it answers | State |
|---|---|---|---|
| 1 | [Evaluation-Driven Systems](01-evaluation-driven-systems.md) | How will we know it works? | Done |
| 2 | [Requirements before code](02-requirements-before-code.md) | Are we building the right thing? | Draft |
| 3 | [Choosing the approach](03-choosing-the-approach.md) | Plain code, one model call, a workflow or an agent? Which model? | Draft |
| 4 | [Tools and frameworks](04-tools-and-frameworks.md) | Which to use when, and when to use none? | Draft |
| 5 | [Context, retrieval and memory](05-context-retrieval-and-memory.md) | What does the model need to see? | Draft |
| 6 | [Working with coding agents](06-working-with-coding-agents.md) | How do I direct agents and trust the result? | Draft |
| 7 | [Building evaluations](07-building-evaluations.md) | How do I make test sets, AI judges and automatic checks? | Draft |
| 8 | [Safety and security](08-safety-and-security.md) | What can go wrong, and what stops it? | Draft |
| 9 | [Running it live](09-running-it-live.md) | What does it cost, how fast is it, and how do I undo a bad release? | Draft |
| 10 | [Designing the user experience](10-designing-the-user-experience.md) | What should people see when the model is unsure or wrong? | Draft |
| 11 | [Checklists, prompts and templates](11-checklists-prompts-and-templates.md) | What can I copy? | Draft |

**Three kinds of statement.** A figure from my own work says what it was measured on. A claim from someone else
links to them. Anything else is my judgment, and you can disagree with it.

**One word you will meet: harness.** It is the set-up around a model: the part that turns it into an agent, and
the part that tells you whether it works. This guide is about building both.
[Chapter 4](04-tools-and-frameworks.md#what-a-harness-is) says what the word means and how I approach it.

**The chat in the examples.** Chapters 7 to 11 measure a small chat that answers questions about this workbook. It is
switched off, because the guide is the point. Its code and its test set are still in the repository, so the figures can
be checked.

**The cookbook beside this guide** is the worked example behind it: an earlier process document written for one team,
with the names replaced. It is in `document/` in the same repository. This guide is the one to read.

**What goes out of date.** Methods last for years, product names and prices for weeks. Anything tied to a product
or a price carries the date it was checked.
