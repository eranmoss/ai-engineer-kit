# 4. Tools and frameworks

**The rule: start with the least you can. Add a tool when you can name the problem it solves, and keep it easy to
take out.**

Every tool saves you work today and costs you something later: one more thing to learn, upgrade, secure and debug.
In AI the second half comes quickly. All of this happened in 2026:

| What happened | When |
|---|---|
| OpenAI [shut down its Evals product][t-openai-dep] and pointed users to another tool | 30 November |
| A [release of LiteLLM with malware in it][t-litellm-inc] was on PyPI for about two hours, stealing credentials | 21 October |
| Cursor was [bought by SpaceX][t-cursor], and is now called Grok Build | August |
| Google [ended free use of Gemini CLI][t-gemini] and moved people to Antigravity | 18 June |
| Microsoft [archived AutoGen][t-autogen], with no more security fixes. Its successor is Agent Framework | after 12 November |

These were popular choices, not obscure ones. So the question is not only "is it good?" but also "what happens to
me when it changes?"

**How to read this chapter.** Everything was checked on 17 December 2026 against each project's own pages.
**Used** means I have built something with it. **Read** means I have only read its documentation, so test it before
you trust my view. The chapter was drafted with Claude, whose maker sells some of these tools.

## When it applies

Use this when you are about to add a dependency, a service or a subscription. Choose the approach first
(chapter 3): a framework will not tell you whether you needed an agent.

## The short version

| You need | Start with | Move on when |
|---|---|---|
| An AI feature or a simple agent | The model's API and a loop you write | It must survive a crash, or wait days for a person |
| A coding agent | One, learned well | A trial on your own tasks shows another is better |
| A model to use your tools | A function in your code, or a command-line tool | Several different agents need the same tool |
| A model to know your documents | Put them in the prompt | They no longer fit, or cost too much |
| Search | The database you already run | You measured it and it missed |
| Evaluation | A script and a file of cases | Several people need to see and label results |
| Access to models | One provider, behind one function of yours | A second provider is a real need, not a worry |
| A screen | A normal form or button | People really do need a conversation |

## How to choose

Ask these five questions. If you cannot answer the first, stop there.

1. **What exactly is the problem?** "We lose the run when the server restarts" is a problem. "We might need it" is not.
2. **What would it take to do without it?** Often it is fifty lines you understand.
3. **Can we leave?** Is the data in a format you can export? Is the tool behind one function, or everywhere?
4. **Is it alive, and who owns it?** Look at the last release, the licence and the owner.
5. **Does it win on our own cases?** Try it on three real tasks, not on its demo (chapter 1).

## What a harness is

You will hear this word in most conversations about agents. It has a real meaning, and it is also used loosely. So when
you use it, say what yours does.

It comes from testing. A test harness is the set-up around the thing you are testing: it feeds in the inputs, runs it,
and checks what comes out, the same way every time. In AI the word now means two things.

| | The evaluation harness | The agent harness |
|---|---|---|
| What it is | What tells you whether a change made the system better or worse | Everything around the model that turns it into an agent |
| Its parts | Cases with known right answers, a way to run them, scoring, and a record of every run | Instructions, tools, the loop, memory, limits and guards |
| An example | [lm-evaluation-harness][t-lmeval], open source since 2020 | Claude Code. Anthropic calls its Agent SDK "a powerful, general-purpose [agent harness][t-longrun]" |
| In this guide | Chapters 1 and 7 | Chapters 3 to 6, 8 and 9 |

The widest [definition][t-anatomy] of the second kind is LangChain's: "every piece of code, configuration, and
execution logic that isn't the model itself".

**It matters. How much is not settled.** Anthropic [ran an agent over many sessions][t-longrun] to build a web
application. What went wrong was put right in the harness. The agent tried to build everything at once. A later
session saw that progress had been made, and declared the job done. Features were marked complete without being tested.
The fixes were a file that lists the features, a progress file, a commit after each step, and a browser to test with.
The post gives no figures. LangChain [says][t-anatomy] that it moved its coding agent from the top 30 to the top 5 on a
public test "by only changing the harness". That is a seller's own account, and I have not checked the scores. The same
post expects some of the harness to be "absorbed into the model" as models improve.

**How I approach it**

1. **The evaluation harness comes first.** Without it you cannot tell whether a change to the other one helped
   (chapter 1). It is also the part that nobody can sell you. A tool can run your cases and add up the score. It cannot
   tell you whether the cases are right.
2. **Take an agent harness that exists, and build the level above it.** I do not write the loop inside the coding
   agent. I build what goes around several of its sessions: a queue, a ledger, guards and a reviewer. The table after
   this list names them.
3. **Every part answers a failure that I saw.** A part that cannot name its failure comes out. That is the rule of this
   chapter.
4. **A sentence asks, code stops.** What must never happen is a guard in code, not a line in a prompt (chapter 8).
5. **Test the parts again when the model changes.** A newer model may no longer need a part, and may behave worse with
   it (chapters 9 and 11).
6. **Keep it in files that you own,** so that it moves with you to the next tool.

**The parts of mine.** I run several coding-agent sessions at once. What I built sits one level above the agent: it is
the harness around a team of sessions.

| Part | Its job in the harness |
|---|---|
| A queue | Decides what is built and in what order. [co-room][t-coroom] builds each agreed change in its own working copy, runs the project's check, and hands a failed check's output back for up to two more tries |
| Several sessions at once | Each session has one repository, or one part that does not depend on the others |
| A ledger between sessions | Shared memory: who is doing what, in a file that is only added to. A write is thrown away if the file changed while it was being written |
| Guards in code | Limits: six hooks for what must never happen, with 70 recorded cases that test the hooks themselves. Five are connected on my machine today (chapter 8) |
| A reviewer | The check on the builder: a second agent tries to prove the claim false. It reports and never edits. The builder does not approve its own work, and a person decides (chapter 6) |

The reviewer is where the two kinds meet. It is a part of the agent harness, and its work is evaluation.

So one product can have two harnesses around it. The system in [chapter 3](03-choosing-the-approach.md#three-approaches-in-one-system)
has its own: plain rules, then a cheap model, then a strong one, with a test set that says whether a change helped. The
table above is the other one: the harness that I build with.

**Why you can build one without a framework.** A focused system needs a loop, a few tools and some limits. That is a
small amount of code that you understand. A framework earns its place when many people must build in the same way, when
you need its ready connections, or when you must see every step of thousands of runs a day. The tables below say which.

**Both kinds at work.** LangChain's internal assistant, [Robin][t-robin], answers its staff in Slack. With the
strongest model on every conversation, the average cost was $1.94. Now a separate model reads the first message. An
open-ended request goes to the strong model, and a well-defined one goes to a cheaper model. About 70% go to the
cheaper one, and the average is $1.13, which is 42% less. The routing is a part of the agent harness. The reason to
believe in it comes from the evaluation harness. In a look back at 658 conversations, the strong model scored 0.17
higher on their "friction-free" measure for open-ended requests. For well-defined ones it had no edge, at 3.9 times
the cost. Routing
by the type of task showed no clear difference. Two cautions: they report "no meaningful drop" in quality after routing
without giving figures, and it is their own product.

## Agent frameworks

**Start with no framework.** Anthropic [suggests using the API directly][t-agents], because many patterns take a few
lines of code and frameworks can hide the prompts you need to debug. Microsoft says the same in the documentation of
its own framework: if you can write a function to do the task, [do that instead of using an agent][t-msaf].

| Option | Use it when | Avoid it when | My use |
|---|---|---|---|
| The API and your own loop | Almost always, at first | You are rebuilding crash recovery by hand | Used |
| [OpenAI Agents SDK][t-oai-sdk] | You want tools, handoffs and tracing run for you, mostly on OpenAI models | You rely on other providers. They work, but some features do not | Read |
| [Claude Agent SDK][t-claude-sdk] | The agent works with files and commands, like a coding agent | You only need text in and text out | Used* |
| [LangGraph][t-langgraph] | Long runs that must stop, wait for a person and continue, with control over every step | The flow is short. Its own docs send you to something simpler first | Read |
| [Pydantic AI][t-pydantic] | Python, strict types, freedom to change models | Your team does not work in Python | Read |
| [Microsoft Agent Framework][t-msaf] | You are on .NET or Azure, or leaving AutoGen or Semantic Kernel | You have no tie to Microsoft | Read |
| [Google ADK][t-adk] | You are on Google Cloud, or need Java, Go or Kotlin | You have no tie to Google | Read |
| [Strands][t-strands] | You are on AWS and using its agent hosting | You have no tie to AWS | Used |

\* I run Claude Code itself as a program, which is the same agent loop without the library. If you build a product for
other people on it, [you need an API key][t-claude-sdk]: their claude.ai login is not allowed without approval.

**If all you need is to survive a crash,** you may not need an agent framework at all. A job queue or a workflow
engine such as Temporal does that for any code.

Not covered, because I have not checked them well enough: CrewAI, Mastra, LlamaIndex.

## Coding agents

I have used two of these, so the table helps you narrow down. It does not pick a winner. What lasts longer than any of
them is how you work with one (chapter 6).

| Agent | Where it runs | Instructions it reads | Choose it when | My use |
|---|---|---|---|---|
| [Claude Code][t-cc] | Terminal, editor, desktop, web | `CLAUDE.md`, or [`AGENTS.md` if there is none][t-cc-mem] | You want to script it, and add your own rules and checks | Used |
| [Codex][t-codex] | Terminal, editor, desktop, cloud | `AGENTS.md` | You use ChatGPT, or want an open source command-line agent | Used a little |
| [Grok Build][t-grok], formerly Cursor | Its own app, editor, terminal, cloud | `AGENTS.md` and its own rules | You work mainly in an editor | Read |
| [GitHub Copilot][t-copilot] | GitHub, terminal, desktop, chat apps | [`AGENTS.md`, `CLAUDE.md`][t-copilot-md] and its own file | Work starts as a GitHub issue and ends as a pull request | Read |
| [Antigravity][t-antigravity] (Google) | Its own app, editor, terminal | Not checked | You are a Google customer | Read |

- **Choose by trial.** Give two of them the same three tasks from your own repository. Compare what passed, what you
  had to fix, and the cost.
- **Keep the instructions portable.** [`AGENTS.md`][t-agentsmd] is an open format that most of them read. Put the
  rules there, so that changing agent is not a migration.
- **Check what it is allowed to do.** An instruction file is advice, not a lock. In Claude Code the
  [sandbox is off until you turn it on][t-cc-sandbox].

## Connecting a model to your tools

| Option | Use it when | Watch out for | My use |
|---|---|---|---|
| A function in your own code | Your product calls the model, and you own both sides | Nothing. This is the normal case | Used |
| A command-line tool (`git`, `gh`, `psql`) | A coding agent on your machine. Claude Code's guide calls it [usually the easiest way in][t-cc-best] | It can do whatever your login can do | Used |
| [MCP][t-mcp], a standard way to offer tools to any agent | Different agents need the same tool, or other companies' agents call you | You are trusting whoever wrote the server | Used |
| A [skill][t-skills], a page of instructions loaded when needed | The agent has the tools but not your way of working | It is guidance, not access control | Used |

**Do not wrap your own code in MCP for your own code to call.** It adds a layer and no new user.

**Fewer, larger tools work better.** Anthropic advises [a few tools aimed at real tasks][t-tools], such as one
`schedule_event` in place of three that list users, list events and create one. Tool descriptions also take up the
model's attention: in [one example of theirs][t-mcp-code], loading tools only when needed cut 150,000 tokens to 2,000.

**Treat every MCP server as code you are installing.** Connect only servers you trust, give them the smallest access
that works, and remember that a server which fetches web pages [can bring in hostile instructions][t-cc-mcp].
Chapter 8 goes further.

## Search and memory

Go down this list only as far as you have to.

| Step | Use it when | Limits | My use |
|---|---|---|---|
| 1. Put it all in the prompt | Up to about 200,000 tokens, or 500 pages. [Anthropic's own advice][t-contextual], from 2024 | You pay for it on every question, less with caching | Used |
| 2. Let the agent search files | Code and documents in folders | [Slower than a prepared index][t-context], and needs good file names | Used |
| 3. Full-text search in [Postgres][t-pgfts] or [SQLite][t-fts5] | People search for words, names and codes | Misses the same idea in other words | Read |
| 4. [pgvector][t-pgvector] in Postgres | Searching by meaning, next to your other data | Its index takes up to 2,000 dimensions, or 4,000 at half precision | Used |
| 5. A separate search engine: [Qdrant][t-qdrant], [turbopuffer][t-turbo], OpenSearch | Heavy filtering, very large sets, or many customers | One more system to run and keep in step with your database | Used OpenSearch |

- **Search by words and by meaning together.** In [Anthropic's tests][t-contextual], adding context to each piece and
  combining both kinds of search cut failed lookups by 49%. Re-ordering the results with a second model made it 67%.
- **Moving to step 5 needs a measurement,** not a vector count. Take 50 real questions, note which document answers
  each, and count how often search finds it.
- **Memory is the same decision.** Start with a file or a table. "Remembering" is saving text and finding it again.

## Evaluation and monitoring

Chapter 1 needs a file of cases and a script. Add a tool when people have to look at results together.

| Option | Use it when | Good to know | My use |
|---|---|---|---|
| Your own script and a file of cases | Always first | It is yours, so no one can retire it | Used |
| [Promptfoo][t-promptfoo] | Comparing prompts and models from the command line, or testing for attacks | MIT. [Agreed in March to be bought by OpenAI][t-promptfoo-oai]; I could not confirm it closed | Read |
| [Inspect][t-inspect] | Serious testing of agents, run inside a sandbox | MIT, from the UK's AI Security Institute | Read |
| [Langfuse][t-langfuse] | Seeing every call in a live product, on your own servers | Core is MIT. [Owned by ClickHouse][t-langfuse-ch] | Read |
| [Phoenix][t-phoenix] | The same | Free to host yourself, but the licence is Elastic, not open source | Read |
| [LangSmith][t-langsmith] | The same, as a paid service, more so if you use LangGraph | Hosting it yourself needs the Enterprise plan | Read |

**Keep your cases in your own repository, in plain files.** The tool shows them; it should not own them. Anyone who
kept theirs only in OpenAI's product had to move out by 30 November. For monitoring, prefer tools that accept
[OpenTelemetry][t-otel]. Its rules for AI calls only had a first release in November, so expect changes.

## Getting to the models

| Option | Use it when | Watch out for | My use |
|---|---|---|---|
| The provider's API | By default | One provider's outage is yours | Used |
| Your cloud ([Bedrock][t-bedrock], Azure, Google) | Security review, contracts and billing already go through it | New models can arrive later. Check the one you need | Used |
| A hosted gateway ([OpenRouter][t-openrouter], [Vercel][t-vercel]) | Trying many models with one key | Another company sees your traffic. OpenRouter charges a fee on credits, Vercel adds no markup | Read |
| A gateway you run ([LiteLLM][t-litellm]) | Many teams need budgets, keys and one log | It holds all your keys, which made it worth attacking | Read |
| Running a model yourself ([vLLM][t-vllm] on servers, [Ollama][t-ollama] on a laptop) | Data may not leave, or the volume is high and steady | You now run GPUs. An idle one still costs money | Read |

**Write one function that calls the model,** and use it everywhere. It is the cheapest insurance in this chapter: when
you change provider, you change one file. Then run your cases again, because prompts do not move between models
unchanged.

## Screens for AI products

First ask whether it should be a chat. If people do the same thing every time, a button is better than a blank box.

| Option | Use it when | My use |
|---|---|---|
| A normal form or button | The task is known in advance | Used |
| [AI SDK][t-aisdk] | TypeScript. It handles streaming and leaves the look to you | Read |
| [AI Elements in shadcn/ui][t-shadcn] | You use shadcn/ui and want ready patterns to copy. Not the older Vercel package, which is being retired | Read |
| [assistant-ui][t-aui] | Chat is the product: threads, editing, attachments | Read |
| [CopilotKit][t-copilotkit] | The agent acts inside your app and asks for approval | Read |

## Real examples

**Without: the question box on this site.** It was measured on the older cookbook, a document of 27,000 words. There
is no framework, no vector database and no search at all. The whole document goes into the prompt, and code checks that
every section the answer cites really exists.

| Measured in December 2026 | |
|---|---|
| Time for an answer | 7.6 seconds |
| Cost of the first question | 1.4 cents |
| Cost of the next ones, with the document cached | 0.15 cents |
| Score on its test set | 31 of 32 (one run) |

Times and costs are single measurements on a small Claude model, and the costs are the tool's own estimates. A search
system would have added an index to build and keep fresh, and a new way to fail: not finding the right page. If the
document grows past what fits, the 32 questions will show whether search does as well.

**With: a browser agent for a client.** It updates records on a website that has no API, and a specialist approves
every change. It used Strands and AWS's agent hosting, which supplied a managed browser, hard to run safely yourself.
The rules that mattered stayed in plain code: nothing is written without a recorded approval, and the model never
types into the form.

Use tools for the parts that are hard to build. Keep the parts where a mistake matters in code you own.

## Common mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Choosing the framework first | You bend the problem to fit it | Build the simplest version, then see what is missing |
| Adding a vector database on day one | Weeks on search before knowing if the answers are good | Start at step 1 of the list |
| Many agents because it looks advanced | Cost and errors multiply | One agent, until you can show that two do better |
| Choosing from a comparison article | While writing this I found several that disagreed on prices, licences and owners | The project's own pages, and a trial |
| Always installing the latest version | That is how the October malware got in | Pin versions, and wait a few days before updating |
| Connecting every MCP server you find | More access, more noise, more risk | Only what this task needs |
| Calling the provider from everywhere | Changing it means changing everything | One function |

## How to know it worked

- [ ] For every tool, you can say in one sentence which problem it solves.
- [ ] You know what you would do if it shut down next month.
- [ ] Your prompts, cases and data are in files you own.
- [ ] Versions are pinned, and someone decides when they change.
- [ ] You removed at least one tool in the last year.

## Copy this: the one-page tool decision

```
Problem, in one sentence:
What we do without it today:
Options we tried, and on which real tasks:
Result on our own cases:
Licence / owner / last release:
What it can read, write and spend:
How we leave: what we export, which file changes
Who keeps it updated:
Look again on: date, or the event that would change our mind
```

## Sources

All opened on 17 December 2026. Licences, releases and archived projects were checked on GitHub the same day. The links
above go to the page behind each statement. The most useful to read in full:

- On the word "harness", opened on 18 December 2026: LangChain, [The Anatomy of an Agent Harness][t-anatomy] (2026) and
  [What It Actually Takes to Build on the Second Frontier of Intelligence][t-robin] (2026), and Anthropic,
  [Effective harnesses for long-running agents][t-longrun] (2025).
- Anthropic, [Building effective agents][t-agents] (2024). Why to start without a framework. Its list of tools is old,
  and it says so.
- Anthropic, [Writing tools for agents][t-tools] (2025), and [Code execution with MCP][t-mcp-code] (2025).
- Anthropic, [Contextual retrieval][t-contextual] (2024), with measured results for each step of search.
- LiteLLM, [how the October attack happened][t-litellm-chain] (2026). A key left in a public repository for months.
- MCP, [security best practices][t-mcp-sec].

[t-lmeval]: https://github.com/EleutherAI/lm-evaluation-harness
[t-anatomy]: https://www.langchain.com/blog/the-anatomy-of-an-agent-harness
[t-longrun]: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
[t-robin]: https://www.langchain.com/blog/second-frontier-of-intelligence
[t-coroom]: https://github.com/eranmoss/co-room
[t-openai-dep]: https://developers.openai.com/api/docs/deprecations
[t-litellm-inc]: https://docs.litellm.ai/blog/security-incident-oct-21-2026
[t-litellm-chain]: https://docs.litellm.ai/blog/security-incident-oct-21-2026-attack-chain
[t-cursor]: https://cursor.com/blog
[t-gemini]: https://github.com/google-gemini/gemini-cli
[t-autogen]: https://github.com/microsoft/autogen
[t-agents]: https://www.anthropic.com/engineering/building-effective-agents
[t-msaf]: https://learn.microsoft.com/en-us/agent-framework/overview/
[t-oai-sdk]: https://openai.github.io/openai-agents-python/
[t-claude-sdk]: https://code.claude.com/docs/en/agent-sdk/overview
[t-langgraph]: https://docs.langchain.com/oss/python/langgraph/overview
[t-pydantic]: https://pydantic.dev/docs/ai/overview/
[t-adk]: https://adk.dev/
[t-strands]: https://github.com/strands-agents/harness-sdk
[t-cc]: https://code.claude.com/docs/en/overview
[t-cc-mem]: https://code.claude.com/docs/en/memory
[t-cc-sandbox]: https://code.claude.com/docs/en/sandboxing
[t-cc-best]: https://code.claude.com/docs/en/best-practices
[t-cc-mcp]: https://code.claude.com/docs/en/mcp
[t-codex]: https://learn.chatgpt.com/docs
[t-grok]: https://docs.grok.com/build
[t-copilot]: https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent
[t-copilot-md]: https://docs.github.com/en/copilot/concepts/prompting/response-customization
[t-antigravity]: https://antigravity.google/
[t-agentsmd]: https://agents.md/
[t-mcp]: https://modelcontextprotocol.io/docs/getting-started/intro
[t-mcp-sec]: https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices
[t-mcp-code]: https://www.anthropic.com/engineering/code-execution-with-mcp
[t-skills]: https://code.claude.com/docs/en/skills
[t-tools]: https://www.anthropic.com/engineering/writing-tools-for-agents
[t-contextual]: https://www.anthropic.com/engineering/contextual-retrieval
[t-context]: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
[t-pgfts]: https://www.postgresql.org/docs/current/textsearch-intro.html
[t-fts5]: https://www.sqlite.org/fts5.html
[t-pgvector]: https://github.com/pgvector/pgvector
[t-qdrant]: https://qdrant.tech/documentation/overview/
[t-turbo]: https://turbopuffer.com/docs
[t-promptfoo]: https://www.promptfoo.dev/docs/intro/
[t-promptfoo-oai]: https://www.promptfoo.dev/blog/promptfoo-joining-openai/
[t-inspect]: https://inspect.aisi.org.uk/
[t-langfuse]: https://langfuse.com/docs
[t-langfuse-ch]: https://langfuse.com/blog/joining-clickhouse
[t-phoenix]: https://arize.com/docs/phoenix
[t-langsmith]: https://docs.langchain.com/langsmith/home
[t-otel]: https://github.com/open-telemetry/semantic-conventions-genai
[t-bedrock]: https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html
[t-openrouter]: https://openrouter.ai/docs/faq
[t-vercel]: https://vercel.com/docs/ai-gateway
[t-litellm]: https://docs.litellm.ai/docs/
[t-vllm]: https://docs.vllm.ai/en/latest/
[t-ollama]: https://docs.ollama.com/
[t-aisdk]: https://ai-sdk.dev/docs/introduction
[t-shadcn]: https://ui.shadcn.com/docs/changelog
[t-aui]: https://www.assistant-ui.com/docs
[t-copilotkit]: https://docs.copilotkit.ai/
