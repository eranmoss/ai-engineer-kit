# The AI-Native Engineering Cookbook

How we build software with AI at Acme: the working process every repository and every session follows. For each item it says whether a machine enforces it, a person is required to do it, or it is a recommendation; the few that are enforced are listed on the first page with the mechanism that enforces them.

**Edition 2 (rev. 13)** · 2026-10-09 · Owner: CAIO · refreshed every 2 weeks · next refresh 2026-10-22 · full changelog in §15

## How to use this cookbook

This is the working process, not a reading list. It holds how software is built at Acme with AI, so that every repository and every session works the same way, and it says for each item whether a machine enforces it, a person is required to do it, or it is a recommendation. The name stays because the document grew from one; the content is a process.

**Three levels, and every item is on one of them.** **Enforced**: a machine checks it and refuses or asks; the mechanism and where it runs are named beside the rule, and the table below is the complete list. **Required**: the working process; a person is expected to do it this way, it is reviewed, and a departure needs a written reason; it is not yet machine-checked. **Recommended**: a direction we hold, applied with judgement; departing from it needs no permission. Every status line in the document uses these three words.

**What is enforced today.** The complete list of machine-checked rules, the mechanism, where it runs and since when. Anything not in this table is Required or Recommended, whatever its wording elsewhere; the enforcement appendix says what moves into the table next (the required merge check, the session trailer on commits, the sweep in CI), each with the date it lands.

| Rule | Mechanism | Enforced on | Since |
|---|---|---|---|
| A session does not read, list or write the confidential store (partner business data, personal data, raw cases) | `guard-confidential`, fails closed | one machine (the CAIO's): user and managed settings | 2026-10-08, one machine |
| A recursive delete, reset, clean or destroy outside the temp directory asks a person; a silenced destructive call, or a script that writes one, is refused | `guard-destructive` | the same | 2026-10-08 |
| A push asks a person unless the session was released for it; a force push is refused | `guard-push`; deny rule on `git push --force` | the same | 2026-10-08 |
| A secret value is not written into a file; `.env` and key files are not read or written by a session | `guard-secrets`, fails closed; deny rules | the same | 2026-10-08 |
| A guard, or the settings that wire it, is not edited without a person | `guard-self`; the managed file is root-owned | the same | 2026-10-08 |
| A session dumping the shell's environment (`printenv`, `env`, `process.env`, `os.environ`) | `guard-secrets`, fails closed | the same | 2026-10-09 |
| A session saving a script that references the confidential store asks a person | `guard-confidential` | the same | 2026-10-09 |
| Bulk staging in a repository that several sessions share | `guard-shared-staging` | none of the eleven repositories wires it yet | 2026-08 |
| No session runs with permissions bypassed | managed settings, `disableBypassPermissionsMode` | the same one machine | 2026-10-09 |
| This document's two halves agree, its golden set resolves, every artifact carries its header, every guard passes its fixtures | `bin/cookbook check` | the kit, before every deploy | 2026-08 |

"Enforced on one machine" means exactly that: for a team of ten this table is where the roll-out starts, not its state. Next into the table, each with the date it lands: the sandbox's read deny on the store (the operating system, not a hook; off until `bubblewrap` and `socat` are installed on the machine), the required merge check `kit-verify` with branch protection, and the sweep of tracked confidential files in CI.

**Required, and not yet practised.** Required means a departure needs a written reason; today these are departed from everywhere, so the reason is written here once, with an owner and a date, and each leaves this table when it is practised or is downgraded to Recommended at the refresh that misses its date.

| Item | Where it stands | Owner | Date |
|---|---|---|---|
| `intent.md`, `spec.md`, `plan.md` as committed files | In no repository; the artifacts live in sessions and ledger entries | Each repository's lead, from the next non-trivial change | 22 October refresh reports the first |
| `CLAUDE.md` in every repository, under budget, stamped | Five repositories have none; two are over budget; none is stamped | The kit (the stamp sweep and the scaffold) | 22 October |
| Hooks wired in each repository's `.claude/settings.json` by the scaffold | None | The kit | 22 October, first repository `partner-portal` |
| Evals as a required check where a model is the logic | No required check anywhere | The kit (`kit-verify`), then each repository | 22 October for `partner-portal`; the rest by scaffold |
| `AGENTS.md` canonical where a second agent works a repository | price-intel has Codex and no `AGENTS.md` | The price-intel session | 22 October |
| The skills baseline on every machine | Not installed on the one machine in use | The CAIO | now |

**Generic edition.** The names of the company, its partners and its resources (the vault, the model deployments, the hosts, the region) have been replaced with placeholders.

**Start with the onboarding example** in the enforcement appendix: a developer's first day and first pull request, step by step; it shows how the whole process works faster than any section does.

**What comes with it.** The cookbook is prose and carries no code, deliberately: model
names, prices and tool choices have a shelf life measured in weeks, and a document that
inlines them rots as fast as its most perishable line. The runnable half lives beside it in
the same repository, `ai-engineer-kit`, and reaches you two ways.

- **Artifacts, under the section that justifies them.** Where a section has something you
  can run, it appears in a panel under that heading: the shared `CLAUDE.md` baseline, the
  scaffold that makes a compliant repo in about thirty seconds, hooks with their fixtures,
  `make verify`, the skills baseline, and the golden-suite checks. Expand one to read it
  and copy it without leaving the argument for why it exists. Nothing is pasted into the
  prose and no link table is maintained; each artifact names its own section and the page
  is built from those declarations, so the link cannot quietly rot.
- **Prompts and worked examples.** The prompts are the ones behind practices this document
  argues for, with the ordering that makes them work (check before fix, refute before
  confirm). The examples are real incidents with real output, including the ones that went
  wrong, because a number from something that actually happened settles an argument that a
  description cannot.

**Ask it questions.** The **ask** button answers from this document and only this document.
It is worth using for "what did we decide about X", for finding the section you half
remember, and for the questions where the honest answer is a *status* rather than a yes or
no. It cites the headings it used, so you can check it in one click. When the document does
not cover something it says so instead of guessing, and that refusal is the feature: it is
tested by a fixed set of questions, a third of which have no answer here at all. Do not ask
it about anything outside this document, and do not treat a cited section as read.

Three rules keep it useful:

1. **Every item has a level.** Enforced, Required or Recommended, as defined above. An item is Enforced only when it is in the table above, with its mechanism. The work each cycle is moving items up a level, or cutting them; the few things decided against are called out inline, in plain words.
2. **Bias to simple.** Prefer the boring, plain tool over the elaborate framework. A markdown file and a plain loop beat a heavy orchestration layer for most of what we build. Every abstraction has to earn its place by solving a problem we actually hit — not one we might. When two approaches are close, pick the one with fewer moving parts.
3. **The durable content is the decision framework, not the product name.** Model names, prices, and benchmark numbers below have a shelf life measured in weeks. Section 0 (principles) and the "when to use which" heuristics are what actually persist. When a number looks stale, trust the heuristic, not the number, and flag it for the refresh. This edition carries no code — the emphasis is on *which* approaches to select and *when*.

> **A note on dates.** As of this writing the frontier moves roughly monthly. Anything tagged with a specific model version or price is a snapshot from early October 2026 and should be re-verified at refresh. See the "Sources & trackers" appendix for the live leaderboards to check.
>

---

## Section 0 — Operating principles (the durable core)

These are the load-bearing beliefs. If a later section contradicts one of these, the principle wins until we consciously change it here.

1. **Simplest thing that works.** Start with a single LLM call + good context. Escalate to a *workflow* (fixed code path orchestrating LLM calls) only when the task needs it, and to a full *agent* (LLM autonomously choosing tools in a loop) only when the problem is genuinely open-ended. Agents trade latency, cost, and predictability for flexibility — pay that only when the task earns it.
2. **The spec is the source of truth; the implementation stays owned.** We author intent in structured, versioned specs and generate code, tests, and docs from them — while the implementation is reviewed and owned by engineering, not treated as disposable output. This is the antidote to "vibe coding" drift at scale. (Section 6.)
3. **Eval-driven, not vibe-driven.** Any material agent capability should have an evaluation approach proportionate to its risk and importance. Latency and 200-OK responses are *not* a proxy for correctness. Quality regressions get caught in CI the same way latency spikes do. (Section 9.)
4. **Tier your models; don't default to the biggest.** Prototype on the strongest model to set a quality ceiling, then push each task down to the cheapest model that still passes eval. Route per-task, not per-app. (Section 2.)
5. **Decouple via a normalized connector contract.** Every supplier and datasource sits behind a plain internal interface that returns data in our canonical schema, so the UI and orchestration never depend on a supplier's shape — this is the decoupling the platform is built on. MCP is an *optional adapter* on top of that contract, used where a standard actually pays off (shared dev tooling; a future external or agentic consumer), not by default. (Sections 5, 13.)
6. **Context engineering > prompt cleverness.** As models get smarter they need *less* prescriptive prompting. Spend effort curating the smallest high-signal set of tokens (system prompt at the right altitude, just-in-time retrieval, compaction of long histories) rather than hardcoding brittle instructions. The config files in Section 7 are an application of this principle.
7. **Reflexive AI usage is a baseline expectation.** Everyone builds with AI; the interesting use cases come from anywhere, so everyone gets the good tools. We share wins *and* losses. (Section 1, Shopify.)
8. **Human-in-the-loop before irreversible actions.** Guardrails and approval gates are mandatory before an agent does anything costly, public, or destructive (payments, writes to production data, customer-facing sends).
9. **Determinism is layered, not global.** The connector / data path is deterministic code we write. Product features that are genuinely model-driven — a chat assistant, semantic search, trip planning — sit *above* that path and are expected to use models. "No LLM on the request path" is a rule about the connector layer, not the whole system; don't apply it to the products. (Sections 5, 13.)
10. **Buy or borrow before you build — but don't adopt what you don't need.** Prefer a mature off-the-shelf or open-source solution for any solved, non-differentiating problem (auth, a proxy, a queue, a BaaS). At the same time, don't pull in an abstraction — a framework, an extra service — the problem doesn't actually require. Build custom only for a genuine differentiator, and say why when you do. These two pulls limit each other: reach for what already exists, but only for what's needed.
11. **Standards are layered: decide, instruct, enforce, measure.** The cookbook *decides* a standard; a committed instruction file (CLAUDE.md / AGENTS.md) *instructs* humans and agents; CI + hooks *enforce* the objective, safety-critical rules; the internal benchmark (9.2) *measures* the judgment calls. A written rule is a strong nudge, never a guarantee — if something must hold, it needs a check, not a paragraph. (Section 7.)
12. **Apply normal production discipline to AI systems — proportionate to risk.** AI features still need appropriate security, privacy, reliability, observability, and fallback behavior, but the depth of those controls should match the risk of the feature: an internal prototype and a customer-facing action shouldn't carry the same overhead. Before releasing an AI capability, ask the one question that covers most of it: **what happens when the model is wrong, unavailable, manipulated, or unexpectedly expensive?**
13. **No identity, no validation.** *(New in Ed.2.)* Any fact the system asserts — a match, a parent, a price, a verdict — gets a stable identity key and provenance the day it's born. Findings keyed to artifacts that die on rebuild (row numbers, screenshots, content hashes) cannot be re-verified, only re-eyeballed; a system whose facts can't be re-verified can only be trusted by re-reading it, which does not scale. This says what Principle 11's check must hold *onto*. (Learned the expensive way — see §9.7.)

---

## Section 1 — Reference playbooks worth stealing

The AI-native companies have published enough that we can assemble a reference shelf rather than invent one.

### Anthropic — *Building Effective Agents* · Required (as our mental model)

The most-cited engineering reference in the space. Core thesis matches Principle 1. Key distinction: **workflows** (LLMs + tools on predefined code paths) vs **agents** (LLMs directing their own process). Catalogs the reusable building blocks we use in Section 4: prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.
- Post: `anthropic.com/research/building-effective-agents`
- Follow-up, *Effective context engineering for AI agents*: `anthropic.com/engineering/effective-context-engineering-for-ai-agents`

### OpenAI — *A Practical Guide to Building Agents* · Required (as onboarding reading)

More prescriptive / product-team oriented. Strong on: the *when-to-build-an-agent* checklist, the tool taxonomy (data / action / orchestration), and guardrail design (input filtering, per-tool risk ratings, tripwires). Its model-selection heuristic is Principle 4 in miniature.
- PDF: `cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf`

### Shopify — the operating-model reference · Required (adapt the culture mechanics)

Not how to build an agent — how to *run a company* where building with AI is default. Two mechanics worth lifting: (a) give everyone access to every model/tool (high-value use cases emerge unpredictably); (b) bake "how AI-reflexive are you" into the review cycle. The First Round operational write-up is more useful to us than the memo itself.
- Operational deep-dive: `firstround.com/ai/shopify`

### Also on the shelf

- Chip Huyen, *AI Engineering* (systems-design patterns for LLM products) — Recommended
- Community index: `github.com/ARUNAGIRINATHAN-K/awesome-ai-agents-2026` — Recommended

---

## Section 2 — Model selection & routing

### The honest meta-point (read before any number below)

Benchmark scores move weekly, most headline figures are vendor-self-reported, and SWE-bench Verified is now partially contaminated for frontier models. **The scaffold/framework around a model can move agent performance by up to ~30 points on the identical model** — often more than the gap between model generations. So: treat leaderboards as directional, and trust *our own evals on our own tasks* — the internal benchmark (Section 9.2) — over any public number.

### What Acme runs on (October 2026 — re-verify at refresh)

Since 2026-07-13 every product call goes to **shared Azure OpenAI** (one combined AI cost line, Microsoft's data terms, EU residency on request): two resources, one per tier, shared across the platform. Resource names, secret names and prices live in the workspace map; this table is the snapshot.

| Tier | Deployment (Azure Retail, per 1M in / out) | Used for |
|---|---|---|
| **Strong** | `gpt-5.4` on `aoai-strong`, $2.50 / $15 | planning, adjudication, the first call in a pipeline, anything a wrong answer makes expensive; designing and auditing the judge |
| **Mid** | `gpt-5.4` with reasoning effort pinned low | the middle of the four-property scale: more than extraction, less than adjudication |
| **Bulk** | `gpt-5-mini` on `aoai-bulk`, $0.45 / $3.60 | extraction, classification, translation, normalisation, the cookbook's own bot; judge verdicts at scale behind deterministic gates (§9.7), audited periodically on the strong tier |
| **Strong, per service** | `gpt-5.6-sol`, $4 / $20 (partner-portal; Global Standard, Data Zone EU adds 10%) | reading supplier files, drafting, the vision check |

Claude models are what the **coding agents** run on (Claude Code on Fable 5.1 in October 2026), not what the products call; the two are routed and paid for separately, and this section is about the second. The public frontier (Anthropic, OpenAI, Google, the open models) is tracked in the sources appendix and compared on our own tasks once the internal benchmark (§9.2) exists; until it does, a change of provider is a configuration change behind the thin interface below, which is how the July switch from Anthropic to Azure OpenAI was made.

> **Retention and residency.** Azure OpenAI prompts and completions are not used for training, not available to OpenAI or other customers and not stored beyond abuse monitoring; a Global Standard deployment may process a prompt outside the EU, a Data Zone EU deployment keeps it inside. Data Zone EU is the default for any service that holds traveller or supplier contact data; a Global Standard deployment for such a service needs a written reason from the service's data owner (the partner portal carries that as a decision for PartnerCo).
>

### The pattern that matters: tiered routing

Don't pick "the best model." Classify each request and dispatch cheap turns to a small model, hard turns to a frontier model. Teams report **40–70% cost savings** from routing. For a travel-infra layer with heavy connector parsing/normalization, this is where unit economics live.

**In practice:** three tiers, with work landing on the cheapest one that passes its check: extraction / classification / normalization on a *cheap* model (e.g. gpt-5-mini); planning-heavy or multi-file work on a *frontier* model (e.g. gpt-5.4); everything else on a *mid* model (e.g. gpt-5.4 with reasoning effort pinned low). Which tier a given task belongs on is decided by the four properties below, not by its name. **Route cheap first and escalate what fails, rather than classifying correctly in advance** (see "Cheap first, escalate on a failed check"): a router that must be right before the call is a second hard problem sitting in front of the first. Every routing decision (task → tier → model), every escalation and every spend is logged to the eval/observability store; the escalation rate is what moves a tier boundary. A learned classifier in front of the tiers stays **Recommended**, and the escalation log is how we would get the data to train one. A managed router product can also do this for you — the buy-vs-build call is an open question below.

**Selection heuristic (durable):** prototype on the frontier model → establish quality baseline via eval → downgrade each task to the cheapest model that still passes → keep the frontier model only where the downgrade fails eval.

### Which tier a problem belongs to

Tiering only pays if you can decide the tier without thinking about it each time, and a list of task names cannot do that: today's "extraction" becomes tomorrow's agentic loop and the list quietly stops matching the work. Four properties decide it instead, and they do not rot.

**1. Is the answer already in the input?** *Reshaping* means the answer is present and the model is a parser with judgment: map a supplier field to the canonical schema, classify, normalize, translate, reformat, pull structured data out of prose. *Constructing* means the answer is not in the input and has to be built: design a schema, plan a migration, adjudicate two sources that disagree, decide what a spec should say. Reshaping is cheap-tier work almost regardless of how messy the input looks. Constructing is not, however tidy it looks.

**2. Can a machine check the answer for less than it cost to produce?** This is the property that moves the most money. Where a schema, an invariant or a golden can catch a wrong answer, a cheap model plus the check beats a frontier model without one, because the check *bounds* the error rate while a better model only lowers it. Where you cannot write the check, you are buying judgment and there is nothing else to buy it with.

**3. How many times will you run it?** Price only matters multiplied. A frontier call once a day is free at any price on this page; the same call inside a loop over 50,000 rows is the budget. The corollary runs the other way and is easy to miss: the *first* call in a pipeline usually deserves the frontier model, because a good plan, schema or prompt is multiplied by everything downstream. Spend where the output gets reused.

**4. What does a wrong answer cost, and can you take it back?** A wrong extraction costs a retry. A wrong canonical schema costs a migration and every integration built on it. Spend on irreversibility, not on difficulty.

Those four collapse into one rule:

> **The frontier model earns its price when (the cost of a wrong answer × the cheap model's error rate on this task) exceeds the price difference.** With a check in place and volume on the other side, that is almost never true. On a one-shot decision you cannot reverse, it is almost always true.

Note what the rule does *not* say. It says nothing about how hard the problem feels. Difficulty is a bad proxy for value: plenty of gnarly-looking parsing is cheap-tier work with a schema behind it, and plenty of short questions ("should this be one table or two?") are worth the most expensive model you have.

### Cheap first, escalate on a failed check

Do not try to classify perfectly in advance. A router that has to be right before the call is a second hard problem sitting in front of the first one, and it fails silently when it is wrong.

Run the cheap tier, let the check fail, escalate only the failures. The majority pays the cheap price, the frontier price is paid only on the residue, and the escalation rate becomes a *measurement* rather than a guess: if 40% of a task escalates, the task was misclassified and belongs a tier up; if 0.1% escalates, try the tier below. Log the tier, the escalation and the spend on every call, or none of this is knowable.

This also degrades in the right direction. A pre-classifier that guesses wrong sends hard work to a weak model and ships the answer. Cheap-first sends hard work to a weak model, fails a check, and pays more. The expensive failure mode is the safe one.

### Where our own work lands

| Problem | Tier | The property that decides it |
|---|---|---|
| Supplier field → canonical schema | **cheap**, reasoning effort pinned | Answer is in the input; schema conformance is a free check; runs per rate |
| Bulk extraction and normalization over a catalogue | **cheap** | Volume dominates everything else (measured: 282 → 27 completion tokens once effort is pinned) |
| Deciding which tier an incoming task belongs to | **cheap** | A routing decision that costs as much as the call it routes has no reason to exist |
| Judge verdicts at scale | **cheap**, behind deterministic gates | The gates cap the model (§9.7); audit the accepted population with a stronger model periodically, not on every row |
| Drafting a golden from a human ruling | **mid** | Judgment, but a person reviews it before it asserts (§9.6) |
| Adjudicating two sources that conflict | **frontier** | The whole task is judgment and no cheap check exists |
| Designing the canonical schema, or a migration plan | **frontier** | Constructing, globally coupled, and expensive to reverse |
| Multi-file refactor across a service | **frontier** | Errors compound across steps, so per-step accuracy is worth a premium |
| A new problem with no goldens yet | **frontier** | You are building the baseline you will later downgrade against |

### Two ways to overspend

**Buying a better model instead of writing the check.** The most common and the most expensive. It reads as diligence and it does not work: a stronger model lowers the error rate without bounding it, so you pay every call, forever, and still cannot say the output is right. The check is cheaper, and it is the only thing that answers the question.

**Assuming the cheap tier is cheap.** It is cheap per token and not by default. Untuned reasoning effort burned 10× the completion tokens on our own bulk extraction, which is enough to make a cheap model cost more than a tuned mid one. A tier is a price only after it is tuned; before that it is a hope.

**Status:** routing by property rather than by task name → **Required**. Cheap-first with escalation on a failed check, and the escalation rate logged → **Required** (measurable, and it degrades safely). Spending frontier tokens where the output is reused downstream → **Required**. A learned classifier in front of the tiers → **Recommended** (we do not yet have the eval data to train one, and the escalation log is how we get it).

### Not locked in: the provider is a default, not a dependency

We run on Azure OpenAI today because one combined cost line and Microsoft's data terms decided it in July 2026, not because of a benchmark: the internal benchmark (§9.2) is not built yet. Nothing here commits us to Microsoft or to OpenAI either. Several pieces keep that a *swappable default* rather than lock-in:

- **The router is the swap point.** Each tier maps to "the cheapest model that passes eval," with the model behind that indirection — change a tier's model in one place, no product code touched. Tiers are provider-agnostic: a tier can be Claude, GPT, Gemini, or an open model.
- **The benchmark is the decider.** Model choice is data-driven and revisited every cycle. If a rival beats the current provider on our tasks at better cost, the benchmark says switch — Azure OpenAI is the incumbent, not a permanent pick.
- **Call models behind a thin provider interface**, not raw SDK calls scattered through the code. One small adapter per provider (Anthropic / OpenAI / an open-model endpoint) makes a swap a config change, not a refactor. This is the single biggest lock-in reducer — do it from day one.
- **No deep framework coupling.** Default-no-framework + raw API with structured outputs (§5) keeps us off vendor-specific agent SDKs; adopt the Claude Agent SDK only on a named need, knowing it adds switching cost.
- **The coding agent is swappable too.** The repo layer is standardized (§7, §8) — instruction files, specs, MCP — so Claude Code can be replaced by Codex without a migration, and Codex already works beside it (§8).
- **Open weights are the independence backstop** (§3) for anything that must never depend on a single vendor.

**The honest trade-off:** some coupling is fine — perfect provider-neutrality has a real cost (lowest-common-denominator features, more abstraction, cross-provider testing), which cuts against the simplicity bias. So we minimize *switching cost*, not *usage*: use the best provider, keep the exits cheap. The residual friction is prompts tuned to one model and its exact API surface; the benchmark re-tunes them on a switch.

**Status:** a thin provider interface in front of every model call → **Required** (do it from day one — it is the cheapest lock-in insurance available). Benchmark-led model choice, revisited each cycle → **Required**. A second provider wired end to end as a live fallback → **Recommended**; the provider switch itself has been run once (Anthropic to Azure OpenAI, July 2026, a configuration change behind the interface), which is the drill, not a fallback.

### Measured in practice *(new in Ed.2)*

The August platform work put numbers on this section's claims, on our own tasks:
- **Reasoning-effort tuning is the cheapest big lever.** Pinning minimal reasoning on the cheap tier cut completion tokens **282 → 27 (~10×)** on bulk extraction — and eliminated a class of truncation failures where hidden reasoning exhausted the completion budget. Set it explicitly on every cheap-tier call; the default silently burns money.
- **Tiering + tuning together cut per-city LLM build cost ~80–85%** ($9 → $1–2 per city on the price-intelligence pipeline).
- **Cache outputs, not just prompts.** Content-hash caching of judge verdicts made re-runs near-free. Corollary: cached results need provenance columns (model, prompt version, timestamp) so a cache hit is auditable — see §9.7.
- **Per-step spend telemetry** (a `spend_usd` log line per pipeline step) is what makes "estimate cost before running" honest instead of a hand-wave. Standard on every paid pipeline.
- **Spend gates as UX:** when a human triggers a paid action, put the estimated cost on the button and make the click the approval.

**Status:** tiered routing → **Required**. A managed router product (e.g. an OpenAI-compatible routing endpoint) → **Recommended** (buy vs. build the classifier). Reasoning-effort pinning on the cheap tier + per-step spend telemetry → **Required** (measured, cheap, no downside).

---

## Section 3 — Open-weight models: why, when & for which tasks

### Open vs. closed is the wrong first question

Don't choose a model because it's "open." Anthropic's Dario Amodei has argued that in AI "open source" is close to a red herring: you get open *weights*, not readable source — you can't see inside the model, and you host it somewhere regardless — so the collaborative benefits of traditional open source don't really transfer. His test is the only one that matters: is it a good model for the thing you need, at the price? (Worth naming the source: that's a closed-model lab's framing, and Anthropic is a notable holdout from the industry's pro-open-weight lobbying. The counter-case, made by Meta and most of the field, is that open weights genuinely expand access, competition, customer control, and push cost down.) For us this stays practical, not ideological: choose on task fit, economics, and data control.

### Why open-weight models are good (when they are)

The real advantages, roughly in the order they tend to decide it for us:
- **Data residency / privacy** — the data never leaves your infrastructure. For traveler PII this is the single strongest reason to reach for open weights.
- **No per-token vendor lock-in** — independence from one provider's pricing and availability.
- **Cost at genuine scale** — for high-volume, repetitive workloads the per-token math can flip in your favor.
- **Customization** — you can fine-tune and quantize; there's a broad ecosystem of community fine-tunes.
- **Offline / edge** — small models run on a single GPU or on-device.
- **License freedom** — the Apache-2.0 / MIT ones can be used and modified with few strings.

### The cost picture — and the trap

"Self-hosting is free" is the trap: marginal GPU cost is not total cost. A rough tier map (verify at refresh):

| Tier | Examples | ~ Input / output per 1M | When it's the right call |
|---|---|---|---|
| Frontier | gpt-5.4, gpt-5.6-sol, Claude Opus / Fable, Gemini Pro | ~$2.50–10 / $15–50 | hardest reasoning, multi-file agentic coding |
| Cheap hosted | gpt-5-mini (ours), Claude Haiku, Gemini Flash | ~$0.10–0.80 / $0.40–4 | the bulk of production — **most of the saving, zero ops** |
| Open, hosted | Llama / DeepSeek / Qwen via an inference provider | ~$0.15–0.90 | independence + low cost without running GPUs |
| Open, self-hosted | any open-weight on your own GPUs | "$0" marginal, **$2–5K+/mo real** | only above ~50M tokens/month, and only with ops to run it |

The decisive fact: the **cheap *hosted* tier already captures most of the cost saving** without the operational burden. Self-hosting only wins above roughly **50M tokens/month**, and even then you take on GPU procurement, autoscaling, and observability. So the real question isn't "is open source cheaper," it's **"who operates it."** "Use open weights to save money" almost always means *use a cheap hosted model* (open or closed), not *stand up a GPU cluster*.

### Which tasks suit open / small models

The useful part. The field has converged on a clear taxonomy: most production work doesn't need the last ~10% of capability — it needs consistent, fast, correct-enough output at a price that scales.

- **Good fit** (open / small / cheap models hold their ground): classification, entity & data extraction, **connector normalization**, routing, summarization, RAG / document Q&A, drafting, format conversion, code review, tool calling — high-volume, bounded-difficulty turns.
- **Poor fit** (keep a frontier model): the hardest multi-file agentic coding, long multi-step reasoning, high-stakes decisions where a wrong answer is costly, and frontier math / logic. The gap is large and specific — the best ~30B open coders sit near ~50% on SWE-bench Verified vs. ~88%+ for the frontier, and a U.S. government evaluation (NIST CAISI, mid-2026) documented measurable open-model gaps on software-engineering and cyber tasks. Don't route those queries to a small model to save pennies; the failure cost dwarfs the saving.

Decide it with the routing pattern from §2 — cheap/open tier for the bounded majority, frontier for the hard minority (teams typically send 60–75% of traffic to the cheap tier) — and confirm where *your* task actually sits by running it against the internal benchmark (§9.2).

### Meta / Llama — the reference open player

Llama is the movement's spearhead: 1B+ downloads and, for years, the most widely deployed open family — for many teams the default starting point for controlling their own infra. The current generation, **Llama 4** (Scout and Maverick; the larger Behemoth still unreleased), fell behind the Chinese open leaders on quality-per-cost, prompting Meta to regroup; under new leadership it has confirmed a next-generation open release aimed at catching up and positioned as the U.S.-made option. Meta's logic makes the commitment durable: Meta monetizes attention, not model access, so **commoditizing inference serves its business** — which is why it keeps publishing weights while pure-model vendors can't. Two cautions: the **"Llama license" is a *restricted commercial* license** (it doesn't meet the formal open-source definition — read the caps at scale), and on raw quality-per-cost the Chinese open models (GLM, DeepSeek, Kimi, Qwen) frequently lead Llama today. So Llama is a credible, well-supported, US-anchored option — not automatically the best open pick.

**The current open standouts** (re-verify at refresh): **GLM-5.x** (MIT, ~1M context, long-horizon agentic), **DeepSeek V4 (Pro / Flash)** (Flash is a price floor for high-volume work), **Kimi K2.x / K3**, **Qwen3** (Apache-2.0, multilingual, huge fine-tune ecosystem), **MiniMax M3**; small/edge: **Qwen3-small, Gemma, Phi**.

### The caveats that bite

- **Operational overhead** — self-hosting is real engineering: GPU procurement, capacity planning, autoscaling, observability.
- **Licensing** — "open" varies; several leaders are open-*weight* with custom terms. Apache-2.0 / MIT are the clean ones.
- **Safety & alignment** — open models ship without the closed-API guardrails, so you own moderation, prompt-injection defense, and red-teaming.
- **Quality drift** — versions and community forks vary; pin what you validate.
- **Supply-chain security** — treat downloaded weights as untrusted artifacts; malicious models carrying code-execution exploits have been found on public hubs.

### Our stance

For Acme, the **cheap hosted tier (gpt-5-mini on our Azure OpenAI path) is the default** for high-volume, bounded tasks — it captures the cost saving with zero ops and stays on our current stack (§12). Reach for **open weights specifically when the driver is data residency / PII** (keeping traveler data inside our infrastructure), genuine high volume where the math flips, or independence — never "because it's cheaper by default." Whatever the candidate, it earns its place only by passing the internal benchmark (§9.2) on our tasks.

**Status:** cheap hosted tier (gpt-5-mini) for high-volume bounded tasks → **Required**; open-weight (hosted) for a PII-sensitive internal service → **Recommended**; self-hosting a frontier-class open model → **not now** (revisit when volume / PII clearly justifies the infra).

---

## Section 4 — Agent architecture patterns

Build these as a vocabulary. Most real systems compose two or three. Order below is roughly increasing autonomy — and per Principle 1, stop at the least autonomous one that does the job.

### 4.1 Prompt chaining (workflow)

Fixed sequence; each step's output feeds the next. Deterministic, debuggable. Use when the steps are known up front.

### 4.2 Routing (workflow)

Classify input, dispatch to a specialized handler/prompt. This is Section 2's router applied to *behavior*, not just cost.

### 4.3 Parallelization (workflow)

Fan out independent subtasks, gather results. Either *sectioning* (split a task) or *voting* (run N times, take best/consensus — a cheap accuracy lever, at N× cost).

### 4.4 Orchestrator-workers (workflow → agentic edge)

An orchestrator LLM decomposes a task into subtasks *it decides at runtime*, delegates to workers, synthesizes. Good when you can't predict the subtasks in advance (e.g. a code change spanning an unknown set of files).

### 4.5 Evaluator-optimizer (workflow loop)

One model generates a candidate, a second model critiques it against explicit criteria, and the loop repeats — feeding the critique back as revision guidance — until the candidate passes or a round budget is hit. Great where you have a clear quality rubric; the generator can be a cheaper model and the evaluator a stronger one. Failed final attempts get logged to the eval store rather than silently shipped.

### 4.6 Autonomous agent (the loop)

The general pattern behind Claude Code, Codex, etc.: **an LLM autonomously using tools in a loop** until a stopping condition. You give it an environment, a set of tools, and a goal; it plans, calls tools, observes results, and recovers from errors across many turns. Two things are non-negotiable in the loop: **gate any high-risk/irreversible tool behind human approval** (Principle 8), and **cap the step budget** — runaway loops are the single biggest source of cost blowouts and incidents, so the budget ceiling is a safety mechanism, not just a limit.

**Design notes:** make tool definitions as carefully engineered as prompts (clear names, tight schemas, minimal overlap — more than 10 *overlapping* tools hurts more than 15 *distinct* ones); prefer *just-in-time* context retrieval over stuffing everything up front.

### 4.7 Agent-directed development — the human as adjudicator *(new in Ed.2)*

A working division of labor for building production systems by directing coding agents, validated over the August platform build:

- **The human writes rulings, not code.** Domain decisions ("a private tour is never the same product as a group tour", "title day-counts are authoritative — structured fields lie", "precision over dedupe") are captured as goldens and invariants (§9.6) at the moment they're made. The golden store and the coordination ledger (§14) are where rulings become law; the agents implement against them.
- **Parallel review agents for audit work.** Fan out independent reviewers over subsystems (server code, pipeline, data build, results trail), each returning a structured report; synthesize centrally. An audit that would take a person weeks lands in hours — and its findings become the golden worklist, so the audit converts directly into permanent checks.
- **Agent-repo hygiene.** Agents multiply one-off scripts. Sweep dead experiments to an attic on a cadence; a repo where half the scripts are stale forks is a repo where the next agent (or human) edits dead code. Treat script sprawl as a first-class cost of agent-heavy development.
- **Handoff documents unblock agents.** When an agent stalls in a domain, a written guide (auth, data locations, known traps, a "looks-like-a-bug-but-isn't" list) beats re-prompting — the blocked agent reads it once and resumes. See §14 for the coordination side.

**Status:** workflows (4.1–4.5) → **Required**; single autonomous agents (4.6) for bounded internal tasks → **Required**; agent-directed development with parallel peers coordinated per §14 → **Required** (production-proven Aug 2026); free-form multi-agent swarms → **Recommended** (still no named need).

---

**The plan is a committed artifact, and drift is a diff** *(new in Ed.2 rev. 5)*. The adjudication above gets a file: before code, the agent works in plan mode — mechanically unable to edit — and produces `plan.md` naming the files that change, the order of work, the risks, and the proof. The bar before approval: someone unfamiliar could implement from the plan alone. The rule with teeth: **if the implementation departs from the plan, `plan.md` is updated in the same commit**, so the plan cannot silently rot into fiction, and "does the merged diff match the committed plan" becomes a per-change metric read from git. This is §2's spend-where-output-is-reused rule applied to process: the plan is the first artifact in the pipeline, and everything downstream multiplies it. The 2026-08-20 deletion is the counterexample that earns the practice: the change that destroyed the workspace went from idea to execution with no committed plan naming its risks, and the one question a plan reviewer would have asked — what does that cleanup path resolve to now? — was never asked anywhere reviewable.

## Section 5 — Frameworks, connectors & MCP (start simple)

### Default: no framework

This is the most important line in the section. For the large majority of what we build, you do **not** need an agent framework. A plain loop (pattern 4.6), the model provider's API with structured outputs, and — for any agent you do build — MCP for its tools cover it. Frameworks add concepts, dependencies, and their own failure modes; reach for one only when you hit a *specific* wall you can name.

### When a framework actually earns its place

Only these situations justify the added weight:
- **You need durable, resumable state** — long-running agents that must survive a process crash, with checkpointing and step-level human-in-the-loop. → **LangGraph** is the mature choice here. Recommended (adopt only when a real workflow needs durability we can't easily hand-roll).
- **You're all-in on one model family and want the tightest integration** — subagents, hooks, native MCP. → the **vendor SDK** (Claude Agent SDK first, given our lean). Recommended.
- **You want a throwaway role-based multi-agent prototype fast** — → **CrewAI**. Recommended, and treat outputs as prototypes.

Everything else — most connector logic, most internal agents — → **no framework**. Required.

> **Cost gotcha to track:** on subscription plans, non-interactive agent runs (CI, cron) can draw from a *separate* monthly credit that doesn't roll over. Budget for agents-in-CI explicitly. Re-verify current terms at refresh.
>

### Connectors: the normalized contract is the real decoupling

The thing that actually decouples UI from datasource in the platform is not a protocol — it's the **normalized connector contract**. Each supplier gets one connector: a plain internal interface (a function or small service) that takes a request and returns data in the platform's canonical schema, hiding every supplier quirk behind it. The UI and orchestration depend only on the canonical shape, so **loading a new supplier means writing one connector — nothing upstream changes.** Because our orchestration is deterministic code we write (not a model choosing suppliers at runtime), this interface is all the decoupling we need. The value lives in the normalization, not in how it's exposed. (This determinism is scoped to the connector / data path — see Principle 9; model-driven products like a chat assistant or semantic search sit above it and do use models.)

### MCP — adopt for dev tooling; on the data path, an external face only (Principle 5)

The Model Context Protocol (Anthropic-originated, now Linux Foundation, 200+ servers) is a genuine standard — and a standard only pays off across *heterogeneous consumers*. So we split it, rather than adopting it everywhere:

- **Dev / agent tooling → adopt.** Our engineers use different coding agents (Claude Code, Codex) that already speak MCP. Exposing internal tools and the component registry (Section 10) over MCP means wire-once, every-agent-inherits — real payoff, low stakes. This is the one place MCP clearly earns its keep for us today.
- **The production data path → an MCP face for external agents only.** Wrapping our own connectors in MCP when the only caller is our own deterministic code is indirection for its own sake, and that half of the stance holds: our services still call each other over HTTP. The second consumer the Ed.1 stance waited for has appeared: external buyer agents, served by the `agent-front` MCP front (`ca-agent-front-devtest`, eleven tools over the experiences and mobility supply). It is what the stance prescribed, a thin adapter on top of the HTTP contracts with the contracts unchanged underneath; it is not a second way for our own services to talk. **The front is the riskiest surface in this document, and Principle 8 applies to it.** Required for it, and verified against the implementation at the next refresh: every calling agent authenticated and named (a key per agent, never shared); rate limits per agent at the gateway; the tools that can hold, book or commit money behind a human gate or a signed mandate with a spending cap; idempotency keys on every call that creates something, so a retry cannot book twice; every call audited under the agent's identity; read tools and write tools scoped separately so a read-only partner holds no write capability.

> **The stance held under load *(new in Ed.2)*.** The August platform — a knowledge graph, an LLM judge, live pricing across four supplier APIs, and a three-tier validation harness — shipped with **zero** agent frameworks: plain loops, provider APIs, structured outputs, and one markdown ledger for agent coordination (§14). Two frameworks were considered along the way; each failed the "name the specific wall" test. Default-no-framework is no longer a bias, it's a validated result.
>

**Status:** normalized connector contract → **Required**; MCP for dev / agent tooling → **Required**; MCP as the face for external agents, on top of the HTTP contracts → **Required** (one front live, October 2026); MCP between our own services → **not now**; no framework → **Required** (validated in production, Aug 2026); LangGraph / vendor SDK / CrewAI → **Recommended** (each gated on a named, specific need).

---

## Section 6 — Spec-driven development (SDD) / spec-lead engineering

This is the methodology you flagged, and it's the 2026 answer to "vibe coding" drift: **treat a structured, versioned spec as the primary artifact and generate code, tests, and docs from it — with the implementation reviewed and owned, not thrown away and regenerated blindly.** It crossed from experimental to mainstream in 2025–26; every major coding tool now ships a flavor.

### The SDD phases, and where they sit in the loop

SDD is the **Design → Build** half of the loop drawn above, under its own names. The mapping, so the two vocabularies stop looking like two processes:

```
Plan ──▶ Design ──▶ Build                           the loop's names (used from here on)
intent    spec.md    plan.md → diff
           ▲           ▲        ▲
        Specify    Plan+Tasks  Implement            SDD's names
   Constitution = the steering files (§7) and §0: applied to EVERY change, not a stage
```

- **Constitution** is not a stage. It is the versioned rules every change is held to — our §0 principles and the repo's instruction files (§7).
- **Specify** produces `spec.md`: behaviour, edge cases, non-functional requirements, and acceptance criteria a check can assert (below).
- **Plan and Tasks** are one artifact here, `plan.md` (§4.7): files that change, order of work (the task list), risks, proof.
- **Implement** is the Build stage: the agent generates code, tests and docs from the above, and the diff is reviewed against the plan.

`intent.md` precedes all of it; Test, Deploy and Maintain follow. Each phase still emits a markdown artifact the next one reads — that is the artifact chain, and SDD is the part of it that turns a problem statement into reviewable code.

### Acceptance criteria a check can assert (EARS is one syntax, not the rule)

**EARS is a syntax, not a requirement.** What the practice requires is that every acceptance criterion names a trigger and an observable outcome that a test can assert — the criterion that cannot become a check is the only wrong kind. EARS is one way to write that. A Given/When/Then, a golden fixture (§9.6) or a named failing test written before the fix are others, and the goldens route is the one most of our own work uses. Take the form your team will actually write; a spec tool that generates EARS (Kiro) makes it free, and nothing here makes it mandatory.

Easy Approach to Requirements Syntax — five patterns that turn fuzzy requirements into testable statements. The workhorse patterns:

```
WHEN <trigger/condition> THE SYSTEM SHALL <observable behavior>.
WHILE <state> THE SYSTEM SHALL <behavior>.
IF <unwanted condition> THEN THE SYSTEM SHALL <response>.
```

Example for a platform connector:

```
WHEN a supplier returns availability with a currency other than the
session currency, THE SYSTEM SHALL convert prices using the rate
effective at request time and annotate the source rate.

IF a supplier request exceeds the 3s timeout, THEN THE SYSTEM SHALL
return cached availability no older than 15 minutes and flag it as stale.
```

### The artifact chain: intent → spec → plan → change *(new in Ed.2 rev. 5)*

```
 PLAN          DESIGN         BUILD           TEST            DEPLOY          MAINTAIN
 intent.md     spec.md        plan.md→diff    goldens·evals   review·gates    1σ · 2σ · 3σ
 §6 chain      §6 · criteria  §4.7            §9.3 · §9.6     §9.5 · §7       §9.8
 · originator  · org skills   · plan mode,    · goldens red   · review policy · deterministic
   + model       applied        drift = same    before the      human approves  detection
 · owner       · checkable      commit          feature       · hooks as      · log→diagnose
   accepts:      criteria     · CLAUDE.md,    · evals gate      gates           →act (routes)
   a merge     · connector      skills, hooks   config too    · pins; read    · spend per step
 · non-eng       AGENTS.md      + fixtures    · validate the    store not ok  · incident →
   entry                      · cheap-first     judge (§9.7)  · every deploy    golden → next
                                routing (§2)  · benchmark       approved        intent
                              · ledger §14,     (§9.2)          (§9.9)
                                §9.9 deletes
   ──accepted──▶ ──approved──▶ ──approved──▶ ──green──▶ ──human ok──▶ ──band breach──┐
   ▲                                                                                  │
   └──── an incident or metric breach writes the next intent.md; the loop feeds itself ┘
 cross-cutting: §14 ledger · §2 routing & spend · §15 refresh + independent audit | appendices: first day · worked example
```
*(rendered as a clickable map on the page; every name and practice links to its section)*


The four-phase loop above gains a spine, adopted from Anthropic's SDLC playbook (Aug 2026) and consistent with everything this section already says: **every stage ends by committing an artifact the next stage reads, so the audit trail is the git history itself.** `intent.md` (the problem, in the originator's words — written conversationally with the model, committable by a non-engineer) → `spec.md` (requirements and design, produced under the org's skills so policy is applied during authoring, not discovered in review) → `plan.md` (see §4.7) → the change itself → an eval guarding it. The loop closes at the far end: monitoring that finds a real problem writes the next `intent.md` rather than paging a person to transcribe it.

Two properties do the work. Parallelism comes from independent artifacts rather than meetings, and governance moves to gates on artifact acceptance: who approved each file is a commit, not a memory.

**Status:** intent/spec/plan as committed artifacts for non-trivial changes → **Required** (this is how the disciplined sessions work; no repository has committed an `intent.md`, `spec.md` or `plan.md` as of October 2026, so the artifacts live in sessions and ledger entries rather than in git, and making them files is an enforcement item in §15). Auto-triggering the next stage when an artifact merges → **Recommended** (the kit's nightly corpus loop is the first instance: it has refreshed and committed its corpus every night since 23 August, but since September every run ends marked failed, because the evaluator that scores the bot afterwards overruns the job's deadline under the app's own rate limit, so the loop has published without ever recording its score; that half is repaired before it is cited again).

### Tooling landscape

- **GitHub Spec Kit** — open-source (MIT), model-agnostic CLI; `constitution → specify → plan → tasks → implement` as plain markdown committed to your repo; 30+ agent integrations (Claude Code, Copilot, Cursor, Codex…). Most portable, no lock-in. Honest critique: can feel like "reinvented waterfall" and is weaker on iteration / brownfield. Recommended: no repository has adopted it, and the committed-artifact chain is practised without the tool.
- **AWS Kiro** — agentic IDE built around specs; generates EARS requirements + design doc + traceable task list; requirements analysis to catch contradictions; event-driven "agent hooks." AWS-native. Recommended.
- **OpenSpec** — strict proposal → apply → archive state machine separating "current state" specs from active change proposals; light overhead, good for brownfield. Recommended.
- **BMAD-METHOD** — orchestrates 12+ role agents across the SDLC (agentic-agile). Heavier, and against our simplicity bias — **not adopting** for now.

**Getting started:** the artifacts are plain files (`intent.md`, `spec.md`, `plan.md`) written in plan mode; no tool is required and none is adopted. If one is adopted, Spec Kit is the candidate, and the day that happens this paragraph says how to bootstrap it.

### The honest tradeoff

Specs add ~20–40 minutes before the first line of code. For a throwaway script, skip it. For anything we maintain, early-adopter reports cite meaningfully higher first-pass success from agents on non-trivial tasks. **The failure mode to watch is spec *drift*** — treating the spec as a launch document that's abandoned once code generation starts. We want specs as *living contracts*, re-generated from, not diverging from, implementation.

**Status:** SDD for new services and connectors → **Required**, starting with one real connector. Checkable acceptance criteria on every spec → **Required**. EARS as the syntax for them → optional: recommended where a tool generates it, never mandated. We will measure rework and first-pass success to refine how broadly and rigorously we apply it.

---

## Section 7 — Agent configuration files (CLAUDE.md, AGENTS.md & friends)

This is the highest-ROI, lowest-effort practice in the whole cookbook, and it's dead simple: a plain markdown file in the repo that the coding agent reads at the start of every session, so you don't re-explain your project on every prompt. An hour writing a good one saves countless re-explanations. Every agent starts each session blind — this is the briefing you'd give a new contractor on day one, except the agent reads it fresh, forever.

### One idea, many filenames

Every tool converged on the same idea — a markdown file the agent reads before acting — but each picked a different name:
- **AGENTS.md** — the cross-tool **open standard** (originated by OpenAI, now stewarded by the Linux Foundation's Agentic AI Foundation, alongside MCP). Read natively by ~30 tools — Codex, Cursor, GitHub Copilot, Gemini CLI, Aider, Windsurf, Zed, Devin, and more — across 60,000+ repos.
- **CLAUDE.md** — Claude Code's native format; richer (supports imports, modular rules, and auto-memory).
- Others: `GEMINI.md` (Gemini CLI), `.cursor/rules/*.mdc` (Cursor, glob-scoped), `.github/copilot-instructions.md` (Copilot), `.windsurf/rules/` (Windsurf).

### Our rule: one source of truth

Don't copy the same rules into five files — they drift and within weeks the agents follow conflicting orders. Keep **one source of truth**. Which file that is depends on your tools: **if one agent (say Claude Code) is all your team uses, a committed `CLAUDE.md` is the source of truth — don't add `AGENTS.md` for its own sake.** That payoff only exists across *different* agents, and adopting it early is churn against the simplicity bias. **The day a second tool enters** (Codex, Cursor…), promote `AGENTS.md` to canonical and make `CLAUDE.md` a one-line import of it (`@AGENTS.md`); tool-specific files become thin overrides, not copies. Either way it's committed to the repo and it's the only place the rules live. (Same "standardize the repo layer, not the tool" move as Section 8.)

### From cookbook to enforced standard

This cookbook *decides*; it doesn't enforce. Turning a decision into something every developer actually follows — whatever tool they use — is a four-layer move (Principle 11):

1. **Decide** — the cookbook lands the choice (e.g. "normalize to the canonical schema; never leak raw supplier fields").
2. **Instruct** — distil it into a few imperative lines in the repo's committed instruction file. Agents and humans then follow it by default.
3. **Enforce** — back the *objective, safety-critical* rules with CI checks and hooks (schema-conformance test, no-raw-fields boundary test, secret scan, do-not-touch diff check). A required status check plus branch protection is the only thing that makes a rule non-optional across every developer, regardless of which agent produced the code.
4. **Measure** — the judgment calls that can't be hard-checked (prefer the cheapest model, keep diffs scoped) are measured by the internal benchmark (9.2) and caught in review.

The line that matters: **an instruction file nudges; CI guarantees.** Ship new repos from a template with the instruction file, the `verify` workflow, and hooks already wired, so compliance is the default rather than a chore.

### Onboarding: one baseline for everyone

So that every developer and every repo starts from the same rules, split the instruction file into three layers, each with a home:

- **Shared baseline** — the distilled, already-Required cookbook rules that apply everywhere (canonical schema, no raw-field leaks, secrets-from-vault, deploy-via-CLI, git safety). Lives in one place and carries a version stamp.
- **Repo-specific** — this repo's commands, project map, and supplier quirks. Lives in the repo's committed `CLAUDE.md`.
- **Personal** — an individual's own preferences. Lives in `~/.claude/CLAUDE.md`; never shared, never part of the baseline.

**New repo (≈30 seconds):** scaffold from the template repo. It's born with the baseline instruction file, the `verify` workflow, hooks, and dev-tooling/MCP config already wired — compliant from the first commit. Nobody hand-writes the baseline.

**New developer (day one):** clone a repo → the committed instruction file is already there, so they inherit the shared + repo rules automatically. Then, once: copy the provided `~/.claude/CLAUDE.md` starter for personal prefs, install the skills baseline, run the repo's `make verify` to confirm their environment, and read this cookbook. That's the whole onboarding.

**Keeping baselines in sync:** the baseline is the one source of truth — don't copy-edit it per repo. When a cookbook item reaches Required, update the baseline once and bump its version; a lightweight check (or the bi-weekly refresh, §15) flags any repo pinned to an old baseline version so it gets pulled forward. As of October 2026 the baseline is v3 and no product repository carries a stamp at all, so the sweep would flag every one; that is the first job of the enforcement plan (§15).

**When you outgrow templates:** for rules that must hold org-wide regardless of repo, Claude Code's managed/enterprise policy layer sits *above* project files and applies to everyone automatically — the hard-enforcement version of a baseline. Reach for it when the team is large enough that template drift becomes a real risk; until then, template + version-check is simpler and enough.

### What goes in it — and what doesn't

The files that actually change behavior read like a good README you'd hand a new hire. One research finding worth internalizing: hand-written files improve agent success ~4% and cut agent-introduced bugs 35–55%, while **LLM auto-generated files make things worse** (lower success, ~20% higher cost). So write it by hand; don't lean on `/init` auto-generation.

One dissent worth recording: Anthropic's SDLC playbook recommends `/init`-generated instruction files as a starting point. The research this section cites says generated files measurably hurt, and our position stands — generate nothing, write the file by hand, keep the delta. Trust the measurement over the vendor default, including when the vendor is the one we build on.

**Include (in rough priority):**
1. **Build / test / lint commands** — the exact invocations. Highest-ROI section by far; the agent references these constantly.
2. **Project map** — where things live ("business logic in `app/services/`, never in routes"), enough to prevent structural mistakes.
3. **Load-bearing conventions** — only rules that differ from language defaults. Negative rules ("never commit `.env`", "do not modify `vendor/`", "no SSR") matter as much as positive ones; the counterintuitive rule is the most valuable one.
4. **Do-not-touch list** — generated files, another team's code, sensitive areas.
5. **Pointers, not pasted code** — "pattern: `app/services/BookingService`" beats a 40-line snippet.

**Leave out:**
- Anything a **linter/formatter** already enforces (indentation, quotes, trailing commas) — that's the tool's job, not context budget.
- **Personality fluff** ("act as a senior engineer", "think deeply") — near-zero measurable effect.
- **Task-specific instructions** — those go in the prompt, not the persistent file.
- **Full documentation** — link to it.

### Keep it under budget

Every line is loaded on *every* turn and competes for the model's attention. Target **under ~150–200 lines**. Instruction-following degrades non-linearly — past ~200 lines rules start dropping, and a focused 100-line file beats a sprawling 400-line one. Two levers when it grows: (a) split into **modular, path-scoped rules** (Claude Code's `.claude/rules/` with a `paths:` frontmatter; Cursor's glob-scoped `.mdc`) so a rule only loads when relevant; (b) use **imports/pointers** for shared chunks. Emphasis markers (`IMPORTANT`, `YOU MUST`) genuinely raise adherence — spend them on the few rules that must hold. Measured in October 2026: two repositories are over budget (the chatbot at 337 lines, price-intel at 224), and five have no `CLAUDE.md` at all (docs-review, the platform-hub root, agent-front, team-room, pair-review).

### Precedence, scopes & debugging (Claude Code specifics)

Loaded at session start; **more specific wins**: managed/enterprise policy → project (`./CLAUDE.md`, committed) → user (`~/.claude/CLAUDE.md`, personal cross-project) → local (`CLAUDE.local.md`, gitignored personal overrides) → auto-memory (notes Claude records itself from your corrections). Debug with **`/memory`** — it lists exactly which files are loaded and in what order. If a rule isn't being followed, first confirm the file is actually loaded, then check the rule is specific rather than vague.

### Don't confuse the four mechanisms

- **Steering files** (AGENTS.md / CLAUDE.md / rules) — *always-on* project context.
- **Skills** (SKILL.md) — a *task-scoped capability* the agent loads on demand.
- **MCP** (Section 5) — *live tool/data access* at runtime.
- **Hooks** — *enforced* actions. Use a hook, not a written rule, when you need a hard guarantee (e.g. "block this action regardless of what the model decides").

### Security caveat (don't skip)

Instruction files are context, not enforced config — and a config file arriving in an **untrusted or third-party repo is a known injection vector** (a malicious AGENTS.md can carry adversarial instructions to the agent). Treat instruction files from code you didn't write as *data to review*, not commands to obey.

### For the platform

Ship an `AGENTS.md` at **each connector package root** (monorepo pattern — the nearest file to the edited code wins), documenting the canonical-schema contract, the supplier's quirks, and the "normalize to X, never leak raw supplier fields" rules. Every connector becomes self-describing to any agent, and it pairs directly with the spec-driven connector flow (Section 6).

**Status:** one source of truth per repo → **Required** — `CLAUDE.md` while Claude Code is the only agent in that repo, promoted to a canonical `AGENTS.md` with a thin `CLAUDE.md` import the day a second tool touches it (owed where Codex participates: Codex posts to price-intel through the ledger, and that repository still has no `AGENTS.md`); modular path-scoped rules → **Required** (adopt once a file outgrows ~200 lines); LLM auto-generated instruction files → **avoid** (research shows they hurt); hooks wired in a repository's `.claude/settings.json` → **not yet in any repository** (the kit has one hook with fixtures; the scaffold has not yet produced a real service).

---

## Section 8 — AI coding tools & the developer inner loop

The market split into three categories; most engineers end up using one from each.

1. **Autocomplete / IDE-extension** — GitHub Copilot (cheapest entry, broad IDE support), Cline/Continue (open-source, bring-your-own-model). Fast small edits.
2. **Terminal / autonomous coding agents** — **Claude Code** (on Claude Fable 5.1 in October 2026, strong multi-file/agentic loops, flat-rate Max plans that de-risk billing), **OpenAI Codex** (OpenAI-ecosystem, strong background/parallel work; in use here on price-intel), **opencode** (most-starred open-source, model-agnostic).
3. **Agentic IDEs** — **Cursor** (category-leading single-session IDE), **Devin Desktop** (formerly Windsurf; Agent Command Center, ACP support), **Google Antigravity** (multi-agent, built-in browser), **Kiro** (spec-native — the only one with first-class SDD + hooks).

**Selection guidance (durable shape):**
- Terminal-heavy senior engineers → **Claude Code** as the deep-work agent.
- Daily editor flow → VS Code with the Claude Code extension; **Cursor** if an engineer prefers it (nobody here does yet).
- Regulated/traceable work → **Kiro** (spec traceability).
- Combining is the norm: an IDE for flow + a terminal agent for heavy tasks.

**What actually differentiates them (watch these, not the marketing):** effective context usage (not advertised window size), sandboxing model (kernel-level vs approval prompts — matters when agents run code), and billing model (flat-rate vs per-token/credit; flat-rate removes a real cognitive tax).

**Standardize the repo layer, not the tool.** Because Spec Kit, MCP, and the config/rules files in Section 7 are all tool-portable, we standardize on *those* (canonical `AGENTS.md`, spec artifacts, MCP config) and let engineers pick their agent. Avoids lock-in and lets us adopt the next tool without a migration.

**Status:** Claude Code as the deep-work agent, with Codex as the second agent where it is already in use → **Required** (Cursor, named as the pair in Ed.1, was never used and is dropped); standardizing repo-level config (Section 7 files + Spec Kit + MCP) → **Required**.

---

## Section 9 — AI DevOps / LLMOps: evals, observability, CI/CD

This is where AI-native engineering diverges hardest from classic DevOps. Standard APM (Datadog, New Relic) tracks latency, errors, uptime — none of which detect a *semantically wrong* answer. LLM systems fail **silently**. LLMOps fills that gap.

### 9.1 The evaluation pyramid (the heart of AI DevOps)

The practical split production teams land on:
- **Heuristic / rule-based evals on 100% of traffic** — cheap checks (schema valid? forbidden content? tool-call well-formed?).
- **LLM-as-judge on a 10–20% sample** — semantic quality (faithfulness, relevance, tool-selection correctness).
- **Human annotation periodically** — to (re)build and validate the ground-truth dataset.

### 9.2 The Acme internal benchmark — what we measure

The single most important asset in this section. Public leaderboards tell us general capability; they don't tell us whether a model, tool, or methodology is good enough at *our* work. The internal benchmark is our own scorecard, built from real Acme tasks. It's used two ways: to **vet** anything before it moves to Required, and as the **seed** for the production golden sets that guard shipped features (9.3).

**Domains we score** (weighted — data work counts most for the platform):

| Domain | Representative task (from real work) | How we score it | Weight |
|---|---|---|---|
| **Data manipulation / normalization** | Raw supplier payload → the canonical schema, incl. edge cases (currency, timezone, missing fields, stale-cache rules) | Field-level accuracy vs. gold; schema-valid rate; edge-case pass rate | Highest |
| **Coding** | Implement a spec'd connector feature; fix a seeded bug | First-pass tests-pass rate; diff-scope discipline (touched only what it should); review-required rate | High |
| **Automated testing** | Given a spec (EARS clauses), generate the tests | % of acceptance criteria covered; do the tests catch seeded regressions (mutation check); false-positive rate | High |
| **Tool use / agentic reliability** | A multi-step task needing correct tool selection (coding-agent tooling today; any future agentic surface) | Correct tool selection & args; recovery from a failing tool; stays within step budget | High |
| **Spec & config adherence** | Work a task under a real `AGENTS.md` + EARS spec | Rule-violation rate (touched a do-not-touch path, leaked raw supplier fields); spec-clause satisfaction | High |
| **UI quality** | Generate a component/page to a spec + our design tokens | Renders clean; uses tokens not hardcoded values; a11y basics (focus/contrast/keyboard); responsive; on-stack (shadcn) | Medium |
| **DevOps / infra** | Write a CI step / IaC; debug from logs & traces | Correctness; safety (no leaked secrets, no ungated destructive ops); idempotence | Medium |

**Cross-cutting metrics** applied to *every* domain (these are the *how*, not the *what*):
- **Quality** — the primary score above.
- **Cost** — $ per task.
- **Latency** — P50 / P99.
- **Consistency** — run each task N times; how much does the result vary? Flakiness is a real cost.
- **Safety** — guardrail / violation count.

**How we score** (per the pyramid, 9.1): heuristic checks where a task has an objective answer (schema valid? tests pass? forbidden path touched?); LLM-as-judge against a written rubric for the subjective ones (UI quality, code clarity); a human spot-check on a small sample to keep the judge honest.

**How we build & run it — keep it small and real:**
- **Real tasks, not synthetic.** ~20–50 tasks per domain drawn from actual supplier payloads, real tickets, real PRs. A small real benchmark beats a big fake one.
- **Gold answers + a frozen holdout.** Keep some tasks unseen so we don't overfit our prompts/config to the benchmark.
- **A pass threshold per domain**, ratcheted up over time — this is the go/no-go gate for moving something to Required.
- **It grows from production.** Every real failure becomes a new benchmark case (the flywheel in 9.3).
- **Versioned**, like everything else — always note which benchmark version a result came from.

**Two uses, one benchmark:** (1) *Vetting* — before adopting a model, coding tool, or methodology, run it against the benchmark and compare on quality / cost / latency. This is what Section 2's "trust our own evals" actually points to. (2) *Guarding* — the same tasks seed the production golden sets that run in CI (9.3).

**Status:** define v0 (data-manipulation domain first, since it's core to the platform) → **Required**; full seven-domain coverage with frozen holdouts → **Recommended** (build out over the next few cycles).

### 9.3 Evals-in-CI (the non-negotiable practice)

Treat quality like tests. A curated "golden set" of inputs and expected outputs runs on every change as a required status check. Each output gets the cheap heuristic checks on 100%, plus LLM-as-judge scoring on a sample; if the mean score drops below a threshold — one we ratchet upward over time — the build fails and the merge is blocked. Production edge cases get harvested back into the golden set continuously (the "flywheel"). This is the keystone practice of the whole section: it's what turns "the model seems fine" into an enforceable gate.

**The suite also gates the agent's own configuration** *(new in Ed.2 rev. 5)*: it runs on any change to `CLAUDE.md`, the skills, or the hooks — regression tests for the instruction layer, not only the product. An edit to a steering file can degrade agent behaviour as surely as a code change can break a build, and nothing else will catch it. Same flywheel as ever: every incident becomes a permanent eval, owned by the team that had the incident.

**Where this stands (October 2026).** No repository runs an eval or `make verify` as a required status check; the only CI workflows in the workspace are two deploy workflows. The practice is binding in this document and enforced nowhere, which is the first thing the enforcement plan in §15 changes, one repository at a time.

### 9.4 Observability & tracing

Agent traces are deeply nested — a single conversation can span dozens of tool calls and model calls. You need step-level visibility: planning → retrieval → tool calls → handoffs → retries → final answer. The field is converging on **OpenTelemetry (OTEL)** as the standard, which is the anti-lock-in move — *build on OTEL from day one* so trace data isn't hostage to one vendor.

Tooling:
- **Langfuse** — open-source (MIT), self-hostable, framework-agnostic tracing + prompt management + datasets. Best when data ownership/self-hosting matters (relevant to our PII posture). Recommended: in no repository yet; every service logs to Azure Log Analytics today and three carry OpenTelemetry.
- **LangSmith** — polished, near-zero-overhead tracing; deepest for LangChain/LangGraph but works with any stack via OTEL. Recommended.
- **Arize / Phoenix** — OTEL-native, ML-monitoring heritage. Recommended.
- Eval-first platforms (Braintrust, Confident AI) — evaluation as the product rather than an add-on. Recommended.

The datasets you build from traces feed directly back into the CI golden set (9.3), closing the loop from production back to the next test cycle.

### 9.5 Deployment & config discipline

- **Version prompts and specs like code.** Prompt changes go through review + eval, same as any diff.
- **Cost & latency budgets as SLOs** — track P50/P99 latency, tokens, and $ per task; alert on drift the way you alert on error rate.
- **Model pinning** — pin exact model snapshots in production; a silent model update can regress behavior. Upgrade deliberately, behind evals.
- **Secrets: one source of truth.** All secrets live in a single managed store (a vault) and are referenced from there at runtime — never a second store, never hardcoded, never in logs or IaC state. Local `.env` files are dev-only mirrors and git-ignored.
- **Infra ownership is singular.** One stack owns each shared resource; every other stack *reads* it via data sources. Never declare the same shared resource in two stacks.
- **Deployment and configuration as code; console for reading, not writing.** All infra and config is defined as code (Terraform) and applied through scripted pipelines. Read freely in the cloud console for inspection and troubleshooting, but make changes only through code — console writes are exactly how config drift happens. The payoff is portability: standing up a new environment is re-running the same code with different variables. Keep naming consistent across services.

**Status:** secrets never in a tracked file → **Enforced** since 2026-10-08 on enforced machines (`guard-secrets`, the `.env` and key-file deny rules); evals-in-CI → **Required** (this is the keystone practice, Required until the merge check exists); OTEL-based tracing → **Required** as the direction; Langfuse → **Recommended**; cost/latency SLOs → **Required**.

### 9.6 Golden rulings — human adjudications as permanent tests *(new in Ed.2)*

**The problem this solves.** In systems where an LLM makes judgment calls (matching, classification, adjudication), the human reviewing outputs becomes the only integration test — and every fix adds a rule without adding a check anyone can trust. This does not converge. The August finding, verbatim from practice: "too much information for me to check, too many variations, too many bugs and dependencies."

**The practice: every human ruling becomes a permanent, executable golden test *before* the fix ships.** Three tiers, cheapest first:

- **SQL invariants** over the LLM's outputs (zero SAME verdicts with condition conflicts; identity uniqueness). $0, run on every change.
- **Fixture goldens** for constructed structures (a knowledge graph's anchor facts: X nests inside Y; Z is never a parent). Matched by stable identity (normalized name + scope), never by row id or line number, so they survive rebuilds (Principle 13).
- **Browser-level goldens** (Playwright against our own served pages) for the layer data checks can't reach: rendering, election logic, the claim the user actually sees. A page-level JS error fails the suite — this is the permanent detector for whole bug classes that never appear server-side.

A **debate → active lifecycle** keeps the human in charge: machine-*proposed* goldens await the human's ruling; only ruled ones assert. Machine proposals are tracked, never enforced.

**The trap that motivates all of it:** aggregate validators measure counts, not truth. The August audit watched a hierarchy validator report OK over a registry containing a duplicated flagship venue, thirteen forbidden parents, and a factually wrong containment. Named anchors catch what statistics cannot. Measured result: a 22-defect worklist burned to zero against fixtures in one day; a 20-assertion page suite green in three runs.

**Status:** golden rulings (all three tiers) + "no fix ships without its permanent check" as a standing rule → **Required** (production-proven Aug 2026).

### 9.7 Validating LLM-as-judge systems *(new in Ed.2)*

When the model IS the logic, the eval discipline gets specific:

- **Identity keys, never content keys.** A verdict about two entities is keyed by their stable identifiers. Content-derived hashes as identity *guarantee* contradictions: the August audit found 5,472 conflicting verdicts, all structurally caused by content-keyed storage across re-runs. Content hashes are for staleness detection only (Principle 13).
- **One judge, one store, full provenance.** Every verdict row carries source, model, prompt version, evidence hash, and timestamp. Six writers with five prompt variants into seven tables is how the previous generation became unvalidatable.
- **Deterministic condition gates cap the judge.** Facts that make a verdict impossible (a private tour is never SAME as a group tour; conflicting stated durations) are enforced as plain code over the judge's output. The model proposes; the invariant disposes.
- **Adversarial re-judging** on the accepted population (skeptic prompt: "try to refute this verdict") as a periodic audit; contradiction mining between stores and runs as a free tripwire.
- **Judgment ≠ identity.** Where exact matches are structurally impossible (different operators selling equivalent experiences), define the standard as *customer-equivalence at the condition level* — and validate conditions, not identity.

**Status:** identity-keyed verdict store with provenance + condition gates → **Required**; scheduled adversarial re-judging → **Recommended** (run ad-hoc so far; make it periodic).

### 9.8 Run discipline for multi-stage AI pipelines *(new in Ed.2)*

- **Fail fast, not soft.** A pipeline that logs a failed step and continues serves half-built results with no flag. Every run gets a run\_id stamped on every row it writes, a per-stage status ledger, and consumers grey out scopes whose last run didn't complete.
- **Orchestrators own stage order.** When a build's correct sequence lives in prose, every run is a slightly different partial replay. One orchestrator per pipeline, refusing out-of-order stages, ending in the validator suite.
- **Population tripwires.** Fail on unacknowledged large swings (row counts, class shares) between runs — the cheapest defense against a rebuild silently replacing the population under everyone's feet.
- **Stamp hand-carried artifacts.** Anything moved between systems (an export, a built HTML) embeds git sha + data hash + validator results, or "which state produced this" is unanswerable.

**Status:** run\_id + fail-fast + population tripwires on every multi-stage pipeline → **Required** (the August pipelines are being retrofitted; new pipelines are born with it).

---

**Banded autonomy for anything that runs unattended** *(new in Ed.2 rev. 5)*. Detection is deterministic and version-controlled (a rolling baseline, plain rules — no model in the tripwire); the response is tiered by severity: at one sigma, log; at two, the agent may diagnose read-only; at three, it may act through pre-approved routes only, with production gates it cannot pass. The agent's output re-enters the pipeline as an `intent.md`, not as an action. The kit's nightly corpus loop is the instance: standing approval with a boundary enforced in code (the run refuses to push anything outside its declared paths), no ARM permissions at all, and every run auditable as a commit. It has refreshed, committed and uploaded its corpus every night since 23 August; since September every run has then overrun the job's deadline while scoring the bot under the app's own rate limit (§15), so Azure marks each run failed and the score that should gate the publish has never been recorded. A tripwire that has been red for six weeks without anyone acting is the failure this paragraph warns about, so it is repaired before it is cited as proof again. **Status:** banded autonomy with deterministic detection → **Required** (one loop publishing nightly; its scoring step broken since September, repair owed); agent-initiated fixes beyond pre-approved routes → not now.

### 9.9 Destructive operations: the disposability proof *(new in Ed.2 rev. 4)*

An agent writes code and then runs it, with its author's full authority, minutes later, against real data. That collapses the gap in which a human reviewer would have caught a dangerous line. The compensating discipline is that any code path that deletes, moves or overwrites is guilty until proven safe, and the proof is in code, not in care.

On 2026-08-20 this section was bought rather than reasoned. An agent in this workspace extended a sync script with a local-read mode; a cleanup call written for temporary clones was handed a real working copy, took `dirname()` of it, and deleted the entire workspace: every repository, the agent ledger, and requirements documents that existed nowhere else. The call was wrapped in `ignore_errors=True`, so it reported nothing and kept going. Recovery took a day and succeeded only because copies happened to exist that nobody had planned as backups.

**The rules, distilled** (the binding long form is in the workspace instruction file, the baseline has carried them since v1 and is at v3):

1. **The disposability proof.** A recursive delete asserts, in code, that its target is under the system temp directory or under a directory the same run created. `dirname()` of anything is never a deletion target. If the assert cannot be written, the delete is not written.
2. **Never silence a destructive call.** No `ignore_errors`, no `2>/dev/null`, no `|| true`. A deletion that cannot report what it deleted is a deletion nobody authorised.
3. **A return contract may not widen silently.** The root cause was not the delete; it was a variable that had always held a disposable path being handed a real one, with every downstream consumer trusting the old contract. The moment a change makes existing data more dangerous, every consumer is in scope for review.
4. **Scratch copy first, and the dry run comes before the first real run.** New destructive code is exercised against a copy, with fixtures that include the near-miss: the input that looks disposable and is not. A guard first tested in production is theatre (9.6 applies to guards too).
5. **On suspected loss: stop.** Nothing that writes, no cleanup, no retry. Assess what remains with read-only commands first, because recovery that writes can destroy the evidence it needs.

**The copy rule, which is what made recovery possible.** Everything that survived had a copy somewhere that nobody thought of as a backup: git remotes, container images in the registry, an agent session's file snapshots and transcripts. Everything that hurt existed only on one disk. Two consequences: anything valuable gets an off-disk copy as a matter of course, including prose that "is not code" (the agent ledger and two contract documents were the near-total losses, precisely because they were not in repositories); and the artifact stores already running are a recovery layer, so a deploy pipeline that stamps and keeps images is quietly also a backup system, and deleting old images has a cost beyond storage.

**Status:** the disposability proof and unsilenced destructive calls → **Enforced** since 2026-10-08 on enforced machines, by `guard-destructive` (rules 1 and 2, and the dirname shape in a script); scratch-first with near-miss fixtures, contract review and stop-on-loss → **Required** (the baseline has carried the text since v1, now v3; no product repository carries the stamp yet, §15). The script scan in `guard-destructive` is a seatbelt, not a wall: `getattr`, `subprocess` or an encoded string pass it; the sandbox's read deny on the store is the wall. Off-disk copies for every valuable artifact including non-code prose → **Required** (the workspace root and the ledger are now versioned; the rule is applied at creation, not retrofitted).

---

## Section 10 — UI frameworks & generative UI

### The consolidated stack

The frontend-design layer has largely stopped churning. The 2026 default, and the one AI tools generate best, is:

**React (+ Next.js) · Tailwind CSS v4 · shadcn/ui · Motion (formerly Framer Motion)**

Each owns exactly one job and they don't overlap: Next = app framework, Tailwind = styling, shadcn/ui = component layer, Motion = animation. This stack wins partly on DX and partly for a structural reason: **it has the largest training corpus, so AI coding tools generate it more accurately than anything else.** Ask an unspecified model to build UI and you get Tailwind + shadcn by default.

Notes:
- **Tailwind v4** moved config into CSS and adopted OKLCH color; AI tools sometimes still emit v3 syntax — pin the version and correct it in your Section 7 rules file.
- **shadcn/ui is not a component library** — it's a toolkit that copies component *source* into your repo, so you own and can theme it. This is exactly why it plays well with AI-generated code (the agent reads the real source).
- Enterprise alternatives (MUI, etc.) remain valid where an existing design system dominates — Recommended, but expect worse AI-generation fit.

### The page-building recipe (reference)

This is the sample framework to reach for when creating a page — the default for all Acme UI. In order:

1. **Page shell** — a Next.js App Router route (`app/.../page.tsx`); Server Components by default, Client Components only where interactivity actually needs them.
2. **Components** — compose from **shadcn/ui** blocks installed into the repo (you own the source). Don't hand-roll what a block already does.
3. **Styling & theme** — **Tailwind v4** utilities driven by the design tokens (§11). Never hardcode color/spacing — reference tokens so a re-theme is a token change, not a component edit.
4. **Behavior & accessibility** — use the accessible primitives under shadcn for menus, dialogs, tabs, etc. rather than rebuilding interaction and a11y by hand.
5. **Animation** — **Motion**, sparingly, for transitions that carry meaning.
6. **Data-heavy views** — for dashboards, analytics, and tables, add **Tremor** (charts, KPI cards, data tables — Tailwind-native, composes with shadcn) instead of assembling a charting stack by hand; **TanStack Table** for complex tables.
7. **Generation** — scaffold with **v0** or the component registry over MCP (below), then own and refine the output in-repo.

Standardizing this recipe matters for two reasons: it's the stack AI tools generate most accurately, and "compose from owned components + tokens" keeps pages consistent and re-brandable.

> **Heads-up (track at refresh):** shadcn/ui is built on Radix primitives, and Radix is now less actively maintained — shadcn is moving toward **Base UI** (from the Radix / MUI / Floating UI team) and React Aria. This doesn't change our default, but pin versions and expect a primitives migration over the next few editions.
>

### Generative UI (prompt → components)

- **v0** (Vercel) — generates production-ready React/Next on shadcn/ui + Tailwind; supports custom design systems via a registry; conversational iteration; deploy-to-Vercel. Required for prototyping.
- Alternatives by need: **Lovable / Bolt.new / Base44** (functional MVPs), **Magic Patterns / Builder.io** (design-system-aware), **Figma Make** (Figma-native). Recommended.

### The MCP + registry pattern for UI

Component registries now expose an **MCP server** so an agent can search, preview, and install blocks directly from a prompt — the same interop principle as Section 5, applied to the UI layer. Wire the registry once and every agent on the team inherits AI-native context on our components. Components read their own source in-repo (agent-friendly) and theme purely via CSS variables / design tokens (Section 11), so a re-brand touches tokens, not components.

**Status:** React + Next.js + Tailwind v4 + shadcn/ui + Motion → **Required** as the preferred direction. Existing components do not need to be migrated solely for conformity; apply the stack to new work and migrate incrementally where it creates value. v0 for prototyping → **Required**; component registry exposed via MCP → **Recommended**.

---

## Section 11 — Design frameworks & design systems

The key 2026 shift: **the design system moved into code, and AI standardized on it.** Because generated UI is overwhelmingly shadcn-shaped, teams whose *production* stack is React + Tailwind + shadcn can ship AI-generated code directly, while teams on a Figma-only or bespoke system must rebuild everything AI produces — a compounding speed gap.

### Design tokens are the contract

Tokens (color, type, spacing, radius) are the shared language between design and code. In the shadcn/Tailwind world they live as **CSS variables**, so components reference a variable rather than a hardcoded value and re-theming (including light/dark) is a token change only — no component edits. Three ways to manage them (pick per Principle 1 — smallest thing that works):

1. **Tailwind config + CSS variables** — full control, most flexible; theming is more manual.
2. **Export tokens from Figma → transform to Tailwind theme/CSS vars** — quick, but breaks if Figma token names don't match Tailwind conventions (e.g. "brand" vs "primary"). Name deliberately.
3. **Theme editor tools** (tweakcn and similar) — pick a base, tweak, copy the output into config; good for maintaining variables over time.

Use OKLCH for color under Tailwind v4, and keep a single dark-mode variant of the token set rather than parallel component trees.

### Design → code workflow

Modern kits (shadcn-aligned Figma libraries, Figma Make, Magic Patterns) import/export tokens (OKLCH/HEX/RGB/HSL), map Figma variables to shadcn themes, and emit CLI commands or open directly in v0 — collapsing the design-to-dev handoff that used to lose detail in translation.

**Implication for roles:** in an AI-generated-code-in-production team, designers/PMs can contribute to the codebase directly (token edits, block composition) rather than throwing designs over a wall. Worth deciding, per Acme, how far we want that role boundary to blur.

**Status:** design tokens as CSS variables → **Required**; a shared Acme token set (single source of truth, Figma ↔ code) → **Recommended**; converging production stack on shadcn to enable direct AI-code-to-prod → **Recommended** (strategic; ties to Section 10).

---

## Section 12 — Technology stack (what we build on)

The concrete stack behind the platform and the surrounding services. This is the *what*; the specifics — exact resource names, connection strings, repo layout, secret names — live in each repo's committed CLAUDE.md, not here (Principle 11: the cookbook holds the choice, the repo holds the implementation). Items marked *(target)* are where production is converging, not necessarily where every service is today.

| Layer | What we use | Notes / cross-ref |
|---|---|---|
| Language | **TypeScript** on **Node.js** for the Next.js services; plain JavaScript in supply-hub, outbound-gateway and price-intel; Python in data-pipeline | one runtime per service, chosen by the service |
| App framework | **Next.js** (App Router) | serves both UI and API routes |
| UI & styling | **React**; *(target)* **Tailwind v4 + shadcn/ui + Motion** | the AI-generatable stack — §10 |
| Models | **Azure OpenAI**, two shared resources, tiered | gpt-5.4 (strong / judge), gpt-5-mini (bulk), gpt-5.6-sol where a service needs it; **swappable** via the router, §2 |
| Semantic search | **Postgres embeddings (pgvector)** in the integration hub | not deployed; the semantic proxy is the deployed piece |
| Data | **PostgreSQL**: one shared devtest server, one database and one login per service | services own their data and talk over HTTP; the login split landed 2026-10-03 (`db-security.md`) |
| Cache | **Redis** |  |
| Cloud | **Azure Container Apps** (+ Container App Environment, **ACR**) | one region per environment |
| Secrets | **Azure Key Vault** — single source of truth | §9.5 |
| IaC | **Terraform** — one stack owns each shared resource | §9.5 |
| Deploy | **scripted CLI** (image build + `terraform apply`); never the console UI | §9.5 — new env = same code, new vars |
| VCS / CI | **GitHub**; required checks are the target, and none is enforced yet | §7, §9, §15 |
| Inter-service | **versioned HTTP contracts, enforced**; never share code by import | §13 |
| Auth | **OAuth2** to the Acme API |  |
| Observability | **Azure Log Analytics** today; *(target)* OTEL-based tracing | §9.4 |
| Coding agent | **Claude Code**, with **Codex** on price-intel | **swappable** via portable repo config (§7, §8); the committed `CLAUDE.md` is the source of truth, promoted to `AGENTS.md` where two agents share a repo |
| Dev environment | **WSL (ext4)** + **VS Code** |  |

**How to read this:** the stack follows from the principles — *buy/borrow before build* (Principle 10) drives the managed-service choices (Azure, Postgres, Redis, Key Vault rather than hand-rolled equivalents); *simplest thing that works* (Principle 1) keeps orchestration in plain TypeScript rather than a framework; *decouple* (Principle 5, and §13) keeps services independent and talking only over versioned HTTP contracts (never sharing code by import).

**Deliberately not in the stack (yet):** an agent framework (LangGraph / CrewAI — §5, only on a named need); MCP between our own services (§5: the external-agent front exists, service to service stays HTTP). These are tracked choices, not omissions.

**Status:** current build stack (Node / Next.js / Postgres / Redis / Azure OpenAI / Azure / Terraform / Claude Code and Codex) → **Required**; the shadcn-based UI stack and OTEL tracing → **Recommended** (converging).

---

## Section 13 — Reference architecture: applying this to the platform

*Once data, entities, relationships, permissions, workflows and actions are represented coherently, AI stops being a chatbot sitting on top of databases and becomes an execution layer for the enterprise.*

Pulling the sections together against the platform's thesis (a composable infra layer between data providers and UX, with UI/datasource decoupling and easy supplier loading):

```
   UX / UI
   ┌────────────────────────────────────────────────────┐
   │  Composable UI layer — React / Next / shadcn       │  §10, §11
   │  themed by design tokens; blocks via registry      │
   └────────────────────────────────────────────────────┘
                          ▲  UI depends only on the canonical shape
   ┌────────────────────────────────────────────────────┐
   │  Deterministic orchestration — you write it        │  §4, §5
   │  agent loop only where a task is truly open-ended  │
   │  tiered model routing · evaluator loops            │  §2
   └────────────────────────────────────────────────────┘
                          ▲  calls the connector interface (plain code)
   ┌────────────────────────────────────────────────────┐
   │  Supplier connectors → the canonical schema        │  §5, §13
   │  one connector per supplier; hides all quirks      │
   │  (MCP face for external agents; HTTP inside)       │
   └────────────────────────────────────────────────────┘

   Cross-cutting: specs (§6) · config/rules (§7) · evals + benchmark (§9) · guardrails (§0)
```

**What this is in October 2026.** The layers exist, spread across services rather than inside one hub: supplier connectors are the adapters in `supply-hub` (`src/supply/adapters/`, one file per supplier, the canonical shape in `src/supply/canonical/`); experiences supply is `partner-portal`; price intelligence and the POI registry are `price-intel`; every outbound partner call leaves through `outbound-gateway` (fixed IP, deny by default); external agents reach the supply through the `agent-front` MCP front; and of the original `platform-hub` only the semantic proxy is deployed. "The platform" in this section means that set of services, not one system.

**Why this composes cleanly:**
- **Suppliers behind a normalized connector contract** give the "load a supplier without UI changes" property directly: add one connector that maps to the canonical schema, and nothing upstream changes. No protocol needed, because the orchestration is code we write. An MCP adapter is optional — added only if a second consumer appears.
- **Tiered routing** keeps connector-level parsing/normalization (high volume, low difficulty) on cheap models, reserving frontier models for genuine reasoning — protecting margins.
- **Spec-driven connectors**: each supplier integration is authored as a spec with checkable acceptance criteria (the Section 6 example was deliberately a connector) → agent generates the connector + tests → evals-in-CI guard the canonical-schema contract → a per-connector `AGENTS.md` (Section 7) keeps it self-describing.
- **Design tokens + shadcn registry** make the composable UI layer both brand-consistent and AI-generatable, so UX iterations are cheap.
- **Deterministic orchestration in the middle** — plain code we write, with an agent loop only where a task is genuinely open-ended and a framework only when a specific need (durable state, HITL-across-restarts) forces it. Keeps the system debuggable. Note the boundary (Principle 9): this determinism is the connector/data path; model-driven *products* — a chat assistant, semantic search, planning — sit above it and do use models.
- **Service-layer decoupling (enforced).** Independent services talk only over versioned HTTP contracts and never share code by import; the one deliberate exception — vendored copies — is synced by hand and never symlinked. This is a boundary the workspace rules state and that a cheap cross-repo-import check should enforce; the check does not exist yet (§15), so today it is a rule, not a guarantee (Principle 11): it exists because coupling services through shared code has caused real incidents. The connector contract decouples UI from datasource; HTTP contracts decouple service from service. Same principle, one layer up.

**Open architectural questions for us (track in Section 15):**
- Answered for outbound traffic: `outbound-gateway` is the gateway (auth, allow-list, one audit trail). Still open inbound: whether the connector layer gains caching and the stale-cache rules in a service of its own. MCP's second consumer has appeared (§5).
- Where does the PII boundary sit — which steps must run on open-weight/self-hosted models (Section 3) vs. frontier APIs?
- Buy vs. build the router classifier (Section 2)?

---

## Section 14 — Agent coordination & the change ledger

**When you need this (and when you don't).** A single interactive agent editing its own repo needs none of this — skip the section. It becomes essential the moment **more than one agent can touch the same file or state**: parallel subagents, background / CI agents, or several developers each running an agent against a shared resource. Then you have a classic lost-update problem, made worse because agents run long autonomous loops and happily overwrite based on a stale read. Per the simplicity bias (Principle 1), add coordination only when concurrency is actually real.

### The failure mode

Agent A reads a file. Agent B reads the same file, edits it, saves. Agent A — still holding its stale copy — saves its own edit and silently clobbers B's work. Neither agent notices. This is the default behavior of every "read → think → write" loop, and it corrupts shared state quietly.

### The mechanism: optimistic concurrency by content hash

Compare-and-swap on content — the same idea as an HTTP ETag or a git conflict:

1. **On open / read**, record the content hash of the file (e.g. SHA-256 of the normalized bytes).
2. **Before save**, re-read the file and re-hash it; compare against the hash recorded at open.
3. **If unchanged** → no one touched it. Write, then record the new hash.
4. **If changed** → someone else wrote in the meantime. **Do not overwrite, and do not blindly retry the same write** — retrying just clobbers them on the next pass. Treat it as a conflict: re-read the current content, re-plan against it, then write (or escalate to a human if the other change conflicts with the agent's intent).

The rule in one line: **a changed hash means stop-and-reconcile, not retry.** The stale re-write is the bug; the re-read is the fix.

### The ledger

The hash-check works for free *within* one agent's session. Across *different* agents or processes it needs a shared record — the **change ledger** — so each agent can see the current authoritative hash and who last wrote it. Keep it minimal: an append-only log keyed by resource, each entry `{ resource, hash, agent_id, operation, timestamp }`. Before writing, an agent checks the ledger's latest hash for that resource; after writing, it appends its new hash. That's what turns per-session hash-checks into cross-agent coordination.

- **Where it lives:** a small shared store every agent can reach. For development agents it is the markdown ledger in its own git repository (`~/work/agent-bus/LEDGER.md`), described below; for runtime agents on our stack (§12) it would be a Postgres table or a Redis key-space, fronted by a tiny service if agents run on different machines (HTTP-only, §13). It's plain deterministic infrastructure (Principle 9), not itself agentic.
- **Hash the normalized content** (consistent line endings / whitespace) so cosmetic diffs don't register as false conflicts.
- **Optimistic by default; leases only for hot spots.** Hash-checks cost nothing until a conflict actually happens. For the handful of genuinely contended resources, add a short-lived **lease** (a soft lock in the ledger: "agent X holds `resource` until T") so agents coordinate up front instead of racing and retrying. Don't lease everything — that reintroduces the serialization you were avoiding.
- **Make writes idempotent** where you can, so the safe path (re-read → re-apply → write) is clean to repeat.
- **Cap conflict retries.** After N reconcile attempts, stop and escalate to a human — the same "don't loop forever" discipline as the agent step budget (§4.6).

### For the platform

This bites first on shared, agent-touched artifacts: the canonical schema (`supply-hub/src/supply/canonical/`), generated connector code during a parallel connector build, and spec / instruction files if multiple agents edit them. Those are exactly the paths already marked do-not-touch / owner-gated in the connector standard — the ledger is the *runtime* version of that same protection, for when the writers are concurrent agents rather than one developer.

### Production-proven: the blackboard ledger *(new in Ed.2)*

Ed.1 wrote this section as design. In August the pattern ran for real: **two autonomous coding agents worked the same repositories for a week — different sessions, no shared memory, no orchestrator — coordinated entirely through an append-only markdown ledger. Zero conflicts:** not one file, table, or design collision. What practice added to the design:

- **The pattern has a name and a lineage: blackboard architecture** (Hearsay-II, 1970s) — independent specialists coordinate by reading and writing a shared workspace instead of calling each other. Knowing the lineage matters because it tells you the pattern's boundary (below).
- **The protocol that proved out:** numbered append-only entries with `FROM → TO` addressing and a title; a status lifecycle (open/answered/closed) edited only on the status line; replies by reference (`re: [n]`), never edits to old entries; appends through a locking script (flock + hash-verify) with the rule from above made law: *a changed hash means discard-and-reread, never overwrite.*
- **The contract layer:** cross-agent interface changes are raised as change requests in a shared contract file and ratified — never coded directly into the other agent's territory. This is Architecture Decision Records applied to agent boundaries.
- **Handoff documents unblock agents** (see §4.7): when one agent stalled, the other wrote it a domain guide; the blocked agent read it, resumed, and fixed a defect the first agent had flagged — coordination through artifacts, end to end.
- **The acceptance gate between agents is the golden suite (§9.6):** any agent's change that flips a ruled golden fails, regardless of which agent made it. This is what makes parallel agents on one codebase *safe*, not merely conflict-free.
- **The boundary — don't overapply:** graph orchestration (fan-out, pipelines, DAGs, §4) is right when one conductor owns a decomposable task inside one runtime. The blackboard is for what graphs can't do: long-lived peer agents across sessions, machines, and owners, with a human in the loop. Use both, each at its layer.

**Two months on (October 2026).** The same ledger carries 308 entries under 296 distinct numbers from thirteen sender identities (one per service or workstream), and the append script is at v2: a compare-and-swap on the hash the writer read (`-e <sha>`), `setstatus.sh` for status flips, and a git commit per append, so the ledger has the off-disk copy §9.9 demands. What drifted is discipline, not mechanism: eight numbers were issued twice by appends that raced the sequence ([115], [119], [120], [192], [270], [273] to [276]); three separators are in use for multiple addressees; 272 of 308 entries are still "open" because threads are answered but never closed; and the ledger's own header lists four of the thirteen names. Each is a one-line check for the nightly sweep (§15), which is how a protocol stays one. The lock is local: every session runs on one machine today, so `flock` holds; across machines the compare-and-swap moves to the push (a non-fast-forward is rejected and the writer rebases before taking a number), or the number comes from one central place.

**Status:** hash-on-open / validate-before-save for any agent that writes shared state → **Required** (cheap, always correct); the blackboard ledger (append-only + locking append + status lifecycle + contract ratification) for parallel development agents → **Required** (production-proven Aug 2026 — promoted from Recommended); leases for hot resources → **Recommended** (no contention has required one yet).

---

## Section 15 — The bi-weekly refresh process, changelog & open questions

### Refresh ritual (every 2 weeks, ~60–90 min)

1. **Re-verify volatile facts** — model versions, prices, benchmark leaders (Appendix trackers). Update the Section 2 snapshot; leave heuristics alone unless they genuinely changed.
2. **Move items** — advance anything from Recommended to Required once we've validated it (or cut it). *Anything sitting in Recommended for two cycles needs a reason.*
3. **Harvest from practice** — anything a team learned (a win or an L) becomes a note in the relevant section. New production eval edge cases → into the golden set.
4. **Prune** — delete or archive superseded content. The cookbook should not only grow; a bloated cookbook is a dead one. (Same discipline we apply to config files in Section 7.)
5. **Log it** — one line per change in the changelog below; bump the edition.

**Cadence, honestly.** The 8 October refresh (rev. 7) is the first since 24 August: three cycles missed, during which the nightly loop's scoring step failed unnoticed every night and the model section described a provider the platform had left in July. The lesson is in the plan below: a refresh that depends on someone remembering does not happen, so the sweep opens the refresh by posting what drifted.

### Enforcement plan *(new in Ed.2 rev. 7)*

The October audit found every binding rule in this document enforced nowhere: no required check, no stamped baseline, no hook in any repository. The plan is three layers, each checking only the rules a machine can check, in this order:

1. **Fix the kit's own loop first.** Pace the evaluator under the app's rate limit, point the corpus at the real repositories (it still reads a fork of price-intel frozen in August) and cover all fourteen. A kit whose nightly has reported failure for six weeks without anyone looking cannot enforce anything on anyone.
2. **In the session: hooks from one template.** `PreToolUse` hooks installed by the scaffold into each repository's `.claude/settings.json`, with the kit's fixtures: the disposability proof (§9.9), no silenced destructive call, no secret-shaped string into a tracked file, no push without an instruction.
3. **Before merge: one reusable `kit-verify` workflow,** called from each repository and made a required status check by branch protection: the baseline stamp at the current version, `CLAUDE.md` under budget with commands first and a do-not-touch list, no cross-repo import, a secrets scan, the tests, and the eval where a repository has goldens. A required check cannot be skipped by editing a script.
4. **Periodically: the nightly sweep posts to the ledger,** as a COOKBOOK entry, which repositories are behind the baseline, missing hooks, over length or unstamped; the ledger's own hygiene (duplicate numbers, entries open more than 30 days); and the document's freshness date. Visible where the agents work, not on a dashboard nobody opens.

First repository: `partner-portal`, the most disciplined; then the rest by scaffold. What stays guidance and stops claiming to be binding: model choice, "Required" statuses, `plan.md` as a ritual. **Status:** the plan → **Required**; layers 2 to 4 → **not yet in any repository** (the next refresh reports which landed).

**Independent audit, once per edition** *(new in Ed.2 rev. 6)*. Someone with no stake in the work — an outside reviewer, or an adversarial agent briefed to refute — reads the whole system against its own claims and returns findings with file-and-line citations. Two rules make it worth the cost. First, **every finding is verified against the code before anything is changed**: of the first reviewer's mechanical findings one was wrong about what the renderer did, and acting on it would have broken a working pipeline; of the second reviewer's seven, all seven held, and the verification is what let us say so with confidence. Second, findings close with a **citation-backed closure report** — each one either fixed and pointed at in the tree, or explicitly left open with the owner named — because "we addressed the review" is a claim, and a claim is not a check. The 24 Aug audit found this repository violating its own §9.9 in the tool that syncs the corpus; the practice earns its place on that alone. The kit's `agents/adversarial-verifier.md` is the agent-shaped form. **Status:** independent audit each edition, findings verified before acted on, closed by citation → **Required** (twice run; the second time it found what the authors could not).

### Changelog

- **Ed.2, rev. 13 — 2026-10-09** — An outside review of rev. 12, every finding checked and acted on or answered. Guards: the two closed guards now fail closed on any internal error, proven by a crashing fixture; the secrets guard refuses environment dumps; the confidential guard asks before a session saves a script that references the store; a repository can declare its disposable paths; the sandbox's read deny on the store is configured for the day its dependencies are installed, with a runner that keeps store-backed test output out of the session. The appendix's deny rules now describe what is installed (hooks decide; deny only for force push, destroy and secret files). The front page's table says "Enforced on" and names the one machine; a table of Required items not yet practised, with owners and dates, sits under it; the document is marked internal. The commit rule is now a requirement on the push and a measurement on the trailer, with the check as the only gate. Status words reduced to the three levels everywhere. Also: the judge sits on both tiers by role; a mid tier named; Data Zone EU the default for personal data; MCP front controls stated; the §5 heading and §13 diagram caught up with the stance; §6 no longer tells people to bootstrap a tool nobody adopted; the §12 cross-reference and CDK fixed; the ledger's two counts reconciled and its lock's scope stated; channel instructions locked to admins; the self-correction asides moved here. Still open from the review: the split into three documents (Edition 3).
- **Ed.2, rev. 12 — 2026-10-09** — The language changed from recommendation to working process. The front page now defines three levels, Enforced, Required and Recommended, and carries the complete table of what is enforced today with the mechanism, where it runs and since when; *Required* in a status line reads as Required and *Recommended* as Recommended, and an item is Enforced only when it is in the table. §9.9 and §9.5 status lines mark the guard-covered rules Enforced since 8 October; the rest Required.
- **Ed.2, rev. 11 — 2026-10-09** — Real data on a developer's machine: what is allowed (tests, pipelines and scripts read the store; a person reads the file) and what is not (the coding agent reading it; a paste into any chat, channel or prompt), with the honest line that the guards govern agents and policy governs people; the store and the one sentence added to the onboarding example's first hour; Layer A recorded as wired on one machine.
- **Ed.2, rev. 10 — 2026-10-08** — The enforcement appendix gains the rules we abide by on data and visibility: a three-class classification of what may reach a model (ours, a partner's working material, confidential) with the check beside each; tests may read the confidential store and the coding agent may not, assertions never print values, anonymised copies for work that needs eyes on a file; company work on the organisation's commercial plan, never a personal subscription; what people can see in a session (usage and artifacts, never prompts) and in a channel (everything, by nature); the agent-with-write-access risk of Claude Tag and its controls; the Foundry and cloud-machine fallbacks for a partner who requires more. The three data rules join the enforce pile.
- **Ed.2, rev. 9 — 2026-10-08** — The enforcement appendix gains a worked onboarding example: a developer's first day and first pull request under the design, step by step, with who does each step and what proves it worked; the three things done by hand against everything that arrives by itself; what she cannot do and what she can; leaving.
- **Ed.2, rev. 8 — 2026-10-08** — The enforcement design as an appendix for review: the three piles (enforce, measure, teach), the four places a rule can be enforced, Layer A (server-managed settings on the Team plan: deny rules, three hooks with fixtures, the managed `CLAUDE.md`, spend caps), Layer B (`kit-verify` as a required check; commits reach a protected branch only through a Claude session, enforced by branch protection, the credential's home, a session trailer and the check; the GitHub Action for review), Layer C (the nightly sweep posting to the ledger, one Slack channel per repository with Claude Tag behind it and a routine reading the sweep), and the roll-out order. Checked against Anthropic's documentation the same day; nothing wired yet.
- **Ed.2, rev. 7 — 2026-10-08** — The October refresh, after three missed cycles and an independent staleness audit of every checkable claim. §2 rewritten to the stack the platform runs (shared Azure OpenAI, gpt-5.4 and gpt-5-mini, decided 2026-07-13; Claude is what the coding agents run on) and the benchmark claim withdrawn until the benchmark exists; §3, §8 and §12 aligned with it, Codex admitted as the second agent and Cursor dropped. §5: MCP's second consumer appeared (the agent-front front), so the data-path stance becomes "an MCP face for external agents, HTTP between our own services". §6, §7, §9: every rule that claimed enforcement now says where it is enforced, which is nowhere (no required check, no stamped baseline at v3, no hooks, no committed intent/spec/plan files); the nightly loop's six weeks of runs marked failed recorded in §9.8. §13 names today's services in place of the platform hub. §14 records the ledger two months on (thirteen identities, append v2, and the drift in numbering, addressing and closure). §15 gains the enforcement plan. The worked example's paths and credential pattern corrected to the real adapter layout and the gateway rule. No numbers were changed anywhere except to the ones the platform pays.
- **Ed.2, rev. 6 — 2026-08-24** — The worked example the first-day appendix implied: onboarding a fictional transfers supplier (AtlasRides) end to end, every artifact written out — intent, EARS spec, repo structure, committed plan with the drift rule, goldens red before the adapter exists, the egress route, the credential pattern, the three prompts, and the ledger entry. Its first decision is the runbook working: a supplier integration is an adapter in supply-hub, not a new repo. The Anthropic SDLC playbook joins the sources appendix with a pointer to rev. 5's harvest and the recorded dissent.
- **Ed.2, rev. 5 — 2026-08-24** — Harvested from Anthropic's AI-native SDLC playbook, taking four practices and recording one dissent. §6 gains the committed-artifact chain (intent → spec → plan → change, the audit trail as git history, the loop closed by monitoring writing the next intent). §4.7 gains plan.md as a committed artifact with the same-commit drift rule and the diff-matches-plan metric. §9.3 gains config-gating: the eval suite runs on changes to the instruction layer itself. §9.8 gains banded autonomy with deterministic detection, citing the nightly corpus loop as the production instance. §7 records the /init dissent: the playbook recommends generated instruction files, the research says they hurt, the measurement wins. New appendix: starting a new project, first day step by step — twelve steps that aggregate existing Required items into execution order.
- **Ed.2, rev. 4 — 2026-08-20** — §9.9 destructive operations: the disposability proof, harvested the hard way the same day, when an agent-written script deleted the workspace and recovery came from copies nobody had planned as backups (remotes, container images, session snapshots). Five rules distilled into the shared baseline as v1, with the version sweep flagging repos still on v0; the copy rule extended to non-code prose, which was where the near-total losses were. Status Required on all of it, enforced rather than aspirational.
- **Ed.2, rev. 3 — 2026-08-19** — §2 gains the routing rules the section had asserted but never stated: four properties that decide a task's tier (is the answer in the input, can a machine check it cheaply, how many times will it run, what does a wrong answer cost and can you take it back), collapsed into one value-relative-to-cost rule; cheap-first with escalation on a failed check, in place of a pre-classifier that must be right in advance, with the escalation rate logged as the measurement that moves the boundary; a table placing our own recurring problems on the tiers; and the two ways to overspend (buying a better model instead of writing the check, and assuming an untuned cheap tier is cheap). Difficulty is named explicitly as a bad proxy for value. No numbers were changed and nothing was removed.
- **Ed.2, rev. 2 — 2026-08-15** — Governance and reconciliation pass (from an internal review), merging the Ed.1 refinements and the August additions into one source. Corrects the changelog: three governance items had been mis-folded into the Ed.1 entry and are recorded here as the post-Ed.1 refinement they actually were — the provider-independence section (§2); the opinionated-but-non-binding framing (explicit Required/Recommended meanings, absolute language relaxed to guidance where not load-bearing); and Principle 12 (apply normal production discipline, proportionate to risk). All three predate the Ed.2 identity principle (13). Fixes applied this pass: aligned Principle 2's altitude with §6 (the spec is the source of truth; the implementation is reviewed and owned); restored two operationally load-bearing rules as *enforced* rather than merely preferred — no cloud-console writes (read freely, change only via code) and no cross-repo imports (versioned HTTP contracts only; vendored copies synced by hand); and corrected the new-principle count (12 and 13 are both new since Ed.1). Added the enterprise-execution-layer thesis line to §13. Corrected §2 and the §12 stack: Fable 5 is Anthropic's generally-available Mythos-class frontier and our default; Opus 4.8 is the reliable fallback and Fable's safeguard-reroute target (the June export-control suspension was lifted 2026-07-01). *History: this named the product default as planned in July; the products had moved to Azure OpenAI on 2026-07-13, and rev. 7 corrected the text.*
- **Ed.2 — 2026-08-15** — First refresh, four days late (the refresh itself slipped; noted so the cadence stays honest). Harvested from the August production work (price-intelligence platform, golden-suite program, two-agent coordination week): new Principle 13 (*no identity, no validation*); §2 gains measured economics (10× reasoning-effort token cut, ~80–85% per-city cost reduction, spend telemetry + spend-gate UX) → **Required**; §4.7 agent-directed development (human as adjudicator, parallel review agents, repo hygiene, handoff docs) → **Required**; §5 default-no-framework marked *validated in production*; §9.6 golden rulings (three-tier harness, debate→active lifecycle, "aggregate validators measure counts, not truth") → **Required**; §9.7 validating LLM-as-judge systems (identity keys never content keys — the 5,472-contradiction lesson; one judge one store full provenance; condition gates cap the judge) → **Required**; §9.8 run discipline (run\_id, fail-fast, population tripwires, stamped artifacts) → **Required**; §14 blackboard ledger promoted Recommended → **Required** (two agents, one week, zero conflicts) with the graph-vs-blackboard boundary stated. Ed.1 priorities status: (c) evals — advanced far beyond plan via the golden program; (a), (b), (d), (e) roll forward.
- **Ed.1 — 2026-07-28** — Initial edition. Sections 0–15 plus appendices, covering: operating principles; reference playbooks; model selection & routing; open-weight models (why / when / task-suitability); agent patterns; frameworks, connectors & MCP; spec-driven development; agent config files & onboarding; coding tools; LLMOps & the internal benchmark; UI & design (with a page-building recipe); technology stack; reference architecture; and agent coordination & the change ledger. Settled stances: default-no-framework; a two-state status model (Required / Recommended); the normalized connector contract as the decoupling primitive with MCP scoped to dev tooling and deferred on the deterministic data path; layered determinism; standards layered as decide → instruct → enforce → measure; CLI/IaC-only deployment for portability. Code examples intentionally excluded. Priorities for Ed.2: (a) ship a canonical instruction-file baseline + repo template on one real connector; (b) run SDD on that connector; (c) stand up evals-in-CI + benchmark v0 (data-manipulation domain first); (d) decide the sanctioned coding-tool pair; (e) resolve the connector gateway-vs-direct question.

### Open questions to resolve over coming editions

- ☐ Buy vs. build the model router classifier.
- ☐ PII boundary → which steps require self-hosted/open-weight models.
- ☑ Connector layer: answered for outbound traffic by `outbound-gateway`; MCP's second consumer appeared (the `agent-front` front). Still open: caching and the stale-cache rules inbound.
- ☑ shadcn is in four repositories; converging, no longer a question.
- ☐ Enforcement: which binding rules get a machine check, and where (the §15 plan); the first repository wired is the test.
- ☐ The renderer: `page.html` is still hand-maintained beside the Markdown, and rev. 7 was edited twice. Generate it.
- ☐ Edition 3: split this document into a short process (principles, the three levels, the enforced table, the runbook), a status and audit report that changes every refresh, and the appendices. It has outgrown its readers.
- ☐ Risks/dependencies + commercial framing — parallel to the roadmap doc; keep in sync.
- ☐ Benchmark: finalize per-domain weights and pass thresholds for the internal benchmark (defined in 9.2); confirm the first real task sets, starting with data-manipulation.

---

## Appendix — Starting a new project: the first day, step by step

Everything below is already Required elsewhere in this document; this appendix only puts it in execution order. It is §7's thirty-second-repo promise expanded into the runbook, so an engineer's first day needs no meeting. Steps 1–6 are the first hour; 7–10 are the first feature; 11–12 are before anything ships.

1. **Decide whether it is a repo.** One repository per independent service; services talk HTTP only, never import across repos (§13). If it is a feature of an existing service, stop here and work there. Check the workspace `CLAUDE.md` table first — the thing may exist.
2. **Scaffold it.** `ai-engineer-kit/scaffold/new-repo.sh <path>` — the repo is born with the baseline steering file (v3), `make verify`, the CI workflow and the secrets deny-list wired. Add `--shared` only if more than one session or person will commit to it at once; a guard you do not need only costs trust.
3. **Remote on day one.** Private GitHub repo, push the first commit before writing anything else, add the row to the workspace `CLAUDE.md` table. Everything valuable has a copy that is not on this disk (§9.9) — this workspace paid for that rule on 2026-08-20 and the price was a day of forensic recovery.
4. **Write the repo-specific half of `CLAUDE.md` by hand.** Commands first — the exact build, test and run invocations — then the project map, then only the conventions that differ from language defaults, then the do-not-touch list (§7). One hour, not generated, under budget.
5. **Install the skills baseline** — `ai-engineer-kit/skills/install.sh --install`, once per machine (as of October 2026 not done on the one machine in use, so this step is owed too) — and read the doctrine sections the work will touch. §2 if it calls a model, §9 if it ships one.
6. **Secrets from the vault, names only in the repo.** Every secret lives in `kv-devtest`, lowercase kebab-case; the repo carries `.env.example` with empty values. A secret-only change does not roll a Container App revision — restart explicitly, and read `store`, not `ok`, on any health endpoint.
7. **Start the first feature as artifacts, not code.** `intent.md` (the problem, plainly), then `spec.md` (§6), then plan mode until `plan.md` names files, order, risks and proof — committed before implementation, updated in the same commit as any drift (§4.7).
8. **If the feature answers from a model, write its golden set first.** Questions with expected identities, a third of them unanswerable on purpose; the gate exists before the thing it gates (§9.3, §9.6). The set validates against nothing until the feature exists — that is the intended order, not a gap.
9. **Every bug fixed gets its check in the same change** (§9.6). Reproduce as a failing test before fixing; a golden that has never been red proves nothing.
10. **Wire `make verify` into CI as a required status check.** An instruction file nudges; only a required check guarantees (§7). Until branch protection requires it, step 10 has not happened; as of October 2026 no repository has done it.
11. **Deploying:** own Terraform stack that reads the shared infra via data sources and owns only its own Container App; `ca-<service>-devtest`, <region>; deploy via the repo's `deploy.sh`, never the portal; every deploy needs explicit approval unless a written standing exception says otherwise (§9.5, §9.9).
12. **Coordination:** before touching anything another session shares, read the ledger tail; post when your change affects someone else's deploy, pin or shared file (§14). If in doubt, post — a redundant entry costs a paragraph, a missing one costs someone else a surprise.

**Status:** the runbook as a whole → **Required** (it aggregates; it introduces nothing new). The scaffold it depends on has built throwaway repos and this list — a real service born from it is still the test that matters.

## Appendix — UI & page-building frameworks (options)

Our default is the shadcn stack in §10; adding any library below is a deliberate, per-need call — every extra dependency is bundle weight and something AI tools generate less reliably. Grouped by purpose:

**Owned-component (copy into repo) — our default lane**
- **shadcn/ui** — the default: Tailwind-native, copy-paste, zero runtime, you own the code. Ecosystem add-ons for flourish: Origin UI, Kibo UI, Aceternity / Magic UI (animation-heavy marketing bits).

**Headless primitives (build bespoke, you supply the styling)**
- **Base UI** — unstyled, accessible primitives from the Radix / MUI / Floating UI creators; the forward path as Radix winds down. Reach for it when a component needs behavior shadcn doesn't cover.
- **React Aria Components** (Adobe) — maximum control + strong accessibility for a bespoke system.
- **Headless UI** (Tailwind team) — lightweight headless dropdowns / modals / tabs; a natural Tailwind companion.
- **Radix UI** — what shadcn sits on today; now less actively maintained — don't start new bespoke work on it.

**Data & dashboards**
- **Tremor** — dashboards / analytics: charts, KPI cards, data tables; Tailwind-native, composes with shadcn. The pick for ops / admin dashboards.
- **TanStack Table** — headless, powerful tables (sorting / pagination / virtualization) when shadcn's table isn't enough.
- **Recharts** — general charting (already in our React toolset).

**Batteries-included / rapid build**
- **Mantine** — 100+ components, forms, notifications, great DX; `@mantine/hooks` is useful even standalone.
- **Chakra UI / HeroUI** — themeable, fast to stand up; a different design language from shadcn (don't mix two styled systems in one app).

**Enterprise / data-grid-heavy**
- **MUI (Material UI) / Ant Design** — the largest libraries, mature data grids and date pickers; choose only where an existing design system demands it. Caveats: large bundles, opinionated styling to override, and a worse AI-generation fit than shadcn.

**Marketing / fast pages**
- **Tailwind Plus** (ex–Tailwind UI) — premium, professionally designed blocks from the Tailwind team.
- **Untitled UI React** — polished design-system components + Figma kit.

**Generative (prompt → UI)** — see §10: **v0** (our pick), Lovable, Bolt.new, Magic Patterns, Figma Make.

**Rule of thumb:** one owned-component library (shadcn) + optionally one headless primitive set (Base UI) + Tremor for data views covers almost everything. If you're reaching for a second *styled* library, question whether it belongs in a different app instead.

---

## Appendix — Worked example: integrating a new supplier, end to end

The runbook above says what to do; this shows one real-shaped project done with it, every artifact written out. The project: **onboard "AtlasRides", a fictional transfers supplier with a REST API, into the supply platform.** Names are invented; every path, rule and pattern is the real one.

### Step 0 — the intent, written before anything else

Ten minutes of conversation with the model, committed as `intent/atlasrides-integration.md`:

```
# Intent: AtlasRides supply in the transfers funnel

Problem: coverage in Portugal is thin; we lose quotes in Lisbon and the Algarve
that AtlasRides can serve.

Proposed outcome: AtlasRides offers appear in quote responses alongside existing
suppliers, bookable end to end, with live status where their API supports it.

Affected systems: supply-hub (new adapter), outbound-gateway (new upstream),
partner portal not affected (AtlasRides is API-sourced, not sheet-sourced).

Constraints: all partner traffic through the egress gateway - no direct calls
(fail closed). Their prices are net; ours must apply channel margin. No
AtlasRides field names may leak past the adapter.

Open questions: do they support free cancellation windows per vehicle class?
Who owns the commercial agreement date?
```

### Step 1 — the repo decision, and the answer is no new repo

Runbook step 1 applied: is this an independent service? It is not — it is supply inside an existing product domain. **A supplier integration is an adapter in `supply-hub`**, full stop. No scaffold, no new Container App, no new Terraform. The rest of this example happens inside `supply-hub`, which is the runbook working: the most important step of starting a project is noticing when you should not start one.

### Step 2 — the spec, with acceptance criteria a machine can check

`spec/atlasrides.md`, produced from the intent with the org skills loaded, acceptance criteria written here in EARS form — one of the accepted forms (§6); goldens are the other — because "works" is not checkable and these are:

```
WHEN a quote request covers a route AtlasRides serves,
THE SYSTEM SHALL include their offers in the canonical quote response
within the existing quote timeout.

WHEN AtlasRides returns a price,
THE SYSTEM SHALL treat it as net and apply the channel margin
before it reaches any consumer surface.

IF the egress gateway is unreachable,
THEN THE SYSTEM SHALL fail the AtlasRides leg closed and return
remaining suppliers' offers - never call the partner directly.

WHEN any AtlasRides response is mapped,
THE SYSTEM SHALL emit only canonical fields; a supplier-named field
reaching the API surface is a defect, not a style issue.
```

Plus the sections a spec owes: the mapping table (their vocabulary → canonical), error taxonomy, rate limits from their docs, and the open questions promoted from the intent with owners attached.

### Step 3 — where the files go

The adapter follows the existing adapter layout in `supply-hub`; nothing is invented:

```
supply-hub/
  src/supply/adapters/atlasrides/
    adapter.js          the only file that speaks AtlasRides
    mapping.md          their field → canonical field, with the ugly cases
    fixtures/           real captured payloads, including the nasty ones
      quote-basic.json
      quote-net-price-quirk.json
      error-soldout.json
  src/supply/adapters/atlasrides/AGENTS.md
                        the connector briefing (§7 "For the platform"): canonical
                        contract, their quirks, "normalize to X, never leak
                        raw fields"
  migrations/1xx_atlasrides_vendor.sql
  tests/unit/atlasrides.test.js
```

The `AGENTS.md` at the connector root is the §7 monorepo pattern: the nearest instruction file to the edited code wins, so the adapter is self-describing to any agent that touches it.

### Step 4 — the plan, committed before code

Plan mode against the spec until the plan stands alone, then committed as `plans/atlasrides.md`:

```
Files that change
  src/supply/adapters/atlasrides/adapter.js   (new)
  src/supply/adapters/ (the registry)         (register the adapter)
  migrations/1xx_atlasrides_vendor.sql         (vendor row, credential ref)
  outbound-gateway: src/upstreams.js             (new upstream + its vault secret)
  tests/unit/atlasrides.test.js              (new)

Order of work
  1. fixtures first: capture real payloads via their sandbox, commit them
  2. goldens over the fixtures (step 5) - red before any adapter exists
  3. egress upstream + credentials (steps 6-7), prove connectivity via gateway
  4. adapter: quote path only, behind a vendor flag, until goldens green
  5. book path, then status polling
  6. register in the fan-out; flag on in devtest only

Risks
  their sandbox rate-limits at 10 rpm - fixtures, not live calls, in tests
  net-vs-gross ambiguity in their docs v1.3 §4 - resolved in spec, margin
  applied hub-side; if wrong, prices leak low. Golden g3 exists for this.

Proof
  goldens g1-g6 green; EARS criteria each mapped to a named test;
  one end-to-end quote through devtest gateway with the flag on.
```

Drift rule in force: any departure during implementation updates this file in the same commit.

### Step 5 — goldens before the adapter exists

The mapper is a model-shaped risk even when it is plain code: judgment calls about someone else's vocabulary. So the checks come first (§9.6), red by construction:

```
g1  quote-basic.json maps to a canonical offer with zero atlasrides_* keys
g2  vehicle "EXEC_VAN" lands in tier PREMIUM, not LUXURY (spec §mapping)
g3  net 40.00 EUR with 20% channel margin surfaces as 48.00, never 40.00
g4  error-soldout maps to canonical SOLD_OUT, not a 500
g5  a NEW unmapped field in their payload fails loudly (schema reject),
    it does not pass through silently
g6  gateway timeout -> AtlasRides leg absent, other suppliers present
```

### Step 6 — the egress route, because no service calls a partner directly

New upstream in the egress gateway (its repo, its PR): the allow-listed base URL, the path prefix `/egress/atlasrides/…`, internal-token auth. The adapter only ever knows the gateway. This is fail-closed by architecture: if the gateway does not know AtlasRides, nobody can call them.

### Step 7 — credentials

The AtlasRides key lives in the egress gateway and nowhere else: `src/upstreams.js` names the Key Vault secret, the gateway injects it on the way out, and the hub never holds or sends a partner credential (that is the gateway's reason to exist). The hub's `MASTER_KEY` store is for per-tenant supplier credentials the hub itself must present, which a partner API key is not. Names in the vault, never a value in the repo; `.env.example` gains nothing, because the hub has nothing to know.

### Step 8 — the prompts that do the work

The three prompts worth keeping (the kit's `prompts/` holds the capture-golden, adversarial-rejudge, fan-out-audit and work-the-ledger prompts; these three are written out here in full):

```
Spec pass:   "Read intent/atlasrides-integration.md. Produce spec/atlasrides.md
             for integration into supply-hub, applying our skills. Acceptance
             criteria in EARS form. Flag anything where their docs and our
             canonical schema conflict rather than choosing silently."

Plan pass:   "Plan mode. Read spec/atlasrides.md and the existing vendor
             adapters under src/supply/adapters/. Produce plans/atlasrides.md:
             files, order, risks, proof. Fixtures and goldens come before the
             adapter. Do not write code."

Mapping:     "Here are three captured AtlasRides payloads. Map each field to
             the canonical offer schema. Output the mapping as a table with a
             confidence per row; any row below high confidence becomes an open
             question in mapping.md, not a guess in code."
```

### Step 9 — build, verify, review, ship

Implementation follows the plan's order; `make verify` green before every push; the PR carries the spec and plan in its description; review checks the diff against the plan, not against taste. Deploy is `supply-hub`'s own `deploy.sh` with its approval, flag on in devtest, one real quote through the gateway as the end-to-end proof named in the plan.

### Step 10 — tell the people the contract touched

The partner portal publishes supply to the hub; a new API-sourced vendor changes fan-out behaviour their tests may assume. One ledger entry, ask first: "AtlasRides live in devtest fan-out behind flag X - your republish tests will see a new vendor row; say if that breaks an assumption." Thirty seconds, and the difference between a coordinated platform and a surprise (§14).

### Done means

Every EARS criterion has a named green test; goldens g1-g6 green and g5 has been seen red; the flag is on in devtest with one real quote proven; `plan.md` matches the merged diff; the ledger entry is posted; and the supplier's name appears in exactly one directory.

**Status:** the walkthrough → **Required** as the template for supplier integrations (it is the §6 chain, §7 connector pattern, §9.6 goldens-first and §14 coordination composed on one real-shaped case; nothing in it is new doctrine). AtlasRides itself is fictional; the first real supplier onboarded against this appendix is its acceptance test.

## Appendix — Enforcement design (proposal, October 2026)

*A proposal for review, written for a team of about ten developers on the Claude Team plan. It takes §7's decide → instruct → enforce → measure and §15's enforcement plan and says, for each binding rule, which mechanism checks it and what that mechanism needs. Everything here was checked against Anthropic's documentation on 8 October 2026; the features it relies on are named so that a change in them is a change to this appendix, not a surprise.*

### What is binding, and what is not

A rule is enforceable only when a program can answer yes or no without judgement. Sorting this document by that test gives three piles, and only the first is binding.

| Pile | Rules | Treatment |
|---|---|---|
| **Enforce** (a machine says yes or no) | A recursive delete outside `/tmp` or a path the run created; a destructive call silenced with `2>/dev/null`, `\|\| true` or `ignore_errors`; a secret-shaped string in a tracked file; a push the user did not ask for; a cloud console write outside `deploy.sh`; a deploy from a dirty tree or without the tests; `CLAUDE.md` missing, over 200 lines, without the baseline stamp, without commands first or a do-not-touch list; a cross-repo import; a ledger number issued twice; a session reading the confidential store; a tracked file under a confidential name; a test that prints fixture content | Blocked by a hook in the session and by a required check before merge; reported by the sweep |
| **Measure** (observable, not decidable) | Diff scope against the plan; cost per task; the escalation rate between model tiers; how often an agent's draft is overridden; days since a document's refresh | Recorded, posted in the refresh and the sweep, never a gate |
| **Teach** (judgement) | Which tier a task belongs to; whether a framework earns its place; how to write an instruction file; when a spec is worth it | Doctrine, in this document and in the channel; no check pretends otherwise |

### Four places a rule can be enforced

| Place | What it catches | What it cannot | Strength |
|---|---|---|---|
| The agent's session (hooks, deny rules, managed settings) | A destructive action before it happens, on the developer's machine | Any path the hook does not see; a plain terminal; a cloud session | Strongest for destruction; only as strong as the client |
| The repository's instruction files | Nothing. They explain | Everything | A nudge, by the vendor's own description |
| The merge (required status checks, branch protection) | The state of the code and its configuration, from any tool, on a server the author does not control | Anything never pushed | Strongest for the repository; agent-agnostic |
| The sweep (nightly, reporting) | Drift across every repository, the ledger, the documents | Nothing in the moment | Visibility |

The session and the merge do the blocking; the sweep does the seeing; the instruction file does the explaining. Every binding rule is caught by at least one blocking layer and most by both, because any one layer can be bypassed.

### Layer A: the session, pushed to every seat

Assumed: the Claude Team plan, with **server-managed settings** pushed from the admin console to every seat. These sit above user, project and command-line settings; deny rules merge across levels so a developer can add but never remove one; `allowManagedPermissionRulesOnly` makes managed the only source if needed, and `disableBypassPermissionsMode` keeps the guard on. What the managed settings carry:

- **Deny rules**, few and only for what no session should ever do: `Bash(git push --force*)`, `Bash(terraform destroy*)`, and reading or writing `.env` and key files. Everything else is decided by the hooks, which can allow, ask or refuse; a deny rule cannot be released by a hook (deny wins), which is why `rm` and `git push` are hook decisions, not deny rules: `rm -rf /tmp/x` is allowed, `rm -rf ./data` asks, `git push` asks.
- **Five `PreToolUse` hooks** from the kit, 70 fixtures including every near-miss (§9.9 rule 5): the **confidential guard** refuses any read, list, copy or write under the store and asks a person before a session saves a script that references it, because a session that writes a reader runs it a minute later; the **destructive guard** asks before a recursive delete, reset, clean or destroy outside the temp directory and the paths a repository declares disposable, and refuses any destructive call that silences its own errors or a script that writes one; the **push guard** asks on every `git push` unless the session was released for it; the **secrets guard** refuses a key-shaped value written to a file and any dump of the shell's environment (`printenv`, `env`, `process.env`, `os.environ`); the **self guard** asks before a guard or the settings that wire one are edited. The two guards whose miss is unbounded (confidential, secrets) fail closed: any internal error is a deny, and a fixture crashes each on purpose to prove it; a hook that merely exits 1 would be treated as advice and the tool would run.
- **The sandbox, for the loophole a hook cannot close.** A hook judges tool calls; a test or script the session runs reads the store as a process. The Bash sandbox's `filesystem.denyRead` on the store is enforced by the operating system on every shell command and its children. It is configured in the settings and off until its dependencies (`bubblewrap`, `socat`) are installed and the network allowlist has been tested against the deploy scripts; store-backed tests run through `scaffold/run-real-tests.sh`, the one command excluded from the sandbox, which sends everything they print to a log in the store and returns one summary line.
- **The managed `CLAUDE.md`** carrying the seven destructive-operations rules verbatim, so every session on every seat reads them whatever repository it is in.
- **Per-seat spend caps and the usage dashboard**, which turn §2's spend telemetry from a cookbook rule into an admin setting; and SSO.

No setting can make a hook mandatory; the sweep checks that each seat's hooks are present and current. Sandboxing (`sandbox.enabled`) stays reserved for unattended runs, because it costs every developer friction daily to prevent a case the hooks catch.

### Layer B: the merge, the contract every tool obeys

- **One reusable workflow, `kit-verify`**, in the kit, called by a ten-line workflow in each repository and made a **required status check** by branch protection on `main`: the baseline stamp at the current version (`checks/baseline-version.sh`), `CLAUDE.md` shape and length, a secrets scan, the cross-repo-import grep, the repository's tests, and the eval where goldens exist. A required check cannot be edited away in the same pull request, which is what makes it a guarantee rather than a script.
- **A commit reaches a protected branch through the required check, whoever wrote it.** `kit-verify` and branch protection are the gate, and they do not care which tool or person authored the code; that is what makes Codex on price-intel, a hand-written fix and a Claude session equal before `main`, and it is consistent with §2 and §8 (the coding agent is swappable; standardise the repository, not the tool). What the process **requires** on top: the push is made from a Claude Code session on a managed seat, where the push guard, the secrets guard and the confidential guard apply, and no personal token with push rights is issued, so the push credential lives only in sessions. A session adds a `Claude-Session:` trailer to its commits; the sweep **measures** the share of commits without one per repository and per person, and a rising share is a conversation, not a blocked merge. A trailer can be forged, which is why it is a measurement and not a gate.
- **The Claude GitHub Action with the code-review plugin** on every pull request, on the organisation's key, posting inline findings. Advice beside the gate, not the gate: Anthropic's managed Code Review is documented as never blocking a merge, and at our volume the Action on our own key is the same review at a fraction of the price.

### Layer C: the sweep, and the channel it posts to

- **The nightly sweep** is the kit's nightly job with its scoring step repaired (paced under the app's rate limit, the corpus promoted only on a passing score) and a drift report added: for each repository, stamp current, hooks present, `CLAUDE.md` under budget, last green `kit-verify`; for the ledger, duplicate numbers and entries open over 30 days; for the documents, days since refresh. It posts one ledger entry, as COOKBOOK.
- **One Slack channel per repository, with Claude Tag behind it.** Claude Tag (Claude in Slack, Team and Enterprise plans) runs the Claude Code engine in a cloud sandbox per thread, with a **persistent instruction per channel** (plain text, set by an admin; members may edit it by default, which we block, because an editable instruction is a standing injection point for an agent with write access) and **the repository granted to the channel through the Claude GitHub App**, so that a request naming the repository clones it and loads its `CLAUDE.md`, rules and skills. In that channel people ask about the repository, raise an `intent.md` in conversation, and read the repository's drift. A **routine** in each channel (Claude Tag's scheduled work, running with the channel's connections) reads the agent-bus repository every weekday morning and posts that repository's line from the sweep's latest entry; the sweep writes once, the channels read. Two limits the design respects: a channel does not load a repository's `CLAUDE.md` on its own, so the channel instruction names the repository and tells Claude to clone it; and repository hooks do not run in a Claude Tag sandbox, so work that starts in a channel reaches `main` only through the same required check as everything else, which is why Layer B is the contract and Layer A is the developer's seat belt.

### Onboarding a developer, step by step (worked example)

Dana joins on a Monday. This is her first day under the design above, written as the sequence of things that happen to her, with who does each and what proves it worked. Nothing here is a meeting; every step leaves a trace a machine can check.

| When | Step | Who | Proof |
|---|---|---|---|
| Before day one | The admin adds `dana@example.com` to the Claude Team organisation on a **premium seat** (she will run Claude Code daily), with the organisation's usage-credit cap applying to her; adds her to the GitHub organisation with write access to the repositories she will work on, and no personal token with push rights; invites her to the Slack workspace and to the channels of her repositories | Admin | She appears on the usage dashboard with zero usage; the GitHub audit log shows the invitation |
| Day one, first hour | She installs Claude Code and signs in with the business account. The **server-managed settings** arrive with the sign-in: the deny rules, the three hooks, the managed `CLAUDE.md` with the destructive-operations rules. She does nothing to get them and cannot remove them | Dana; the settings, from the admin console | `/status` shows the Team seat; `claude config list` shows the managed source; a deliberate `rm -rf /tmp/x` in a session is allowed and `rm -rf ~/scratch` is refused with the reason printed |
| First hour | She clones her first repository. The committed `.claude/settings.json` adds the repository's hooks, `CLAUDE.md` gives her the commands, the project map and the do-not-touch list; `.claude/rules/` loads per path. She runs `make verify` locally and it is green before she has written anything | Dana | `make verify` green on a clean clone, which is the test that her environment works |
| First hour | She installs the skills baseline once: `ai-engineer-kit/skills/install.sh --install` | Dana | The sweep's next run lists her machine's skills version |
| First hour | The confidential store: a directory outside every repository, `CONFIDENTIAL_STORE` in her shell profile, its path in `~/.claude/confidential-paths`; the anonymised fixtures came with the clone. Someone says the one sentence: a partner's data does not go into a chat, a channel or a prompt, in any tool | Dana; a colleague for the sentence | A session's `cat` of the store is refused; `make verify` still green |
| First hour | She reads the cookbook's §0, §7 and §9.9, and the channel instruction of her repository's Slack channel, which names the repository and what the channel is for | Dana | Nothing to prove; the hooks hold whether she read it or not |
| First feature, day one or two | She starts work as artifacts: `intent.md` from the ticket, `spec.md` with checkable criteria, `plan.md` in plan mode; then the change, with Claude Code in the session. She may ask Codex or an IDE for a second opinion; the commit is made in the session, which adds the `Claude-Session:` trailer | Dana | The three files in the pull request; the trailer on every commit |
| First pull request | She pushes a branch (the push guard asks once, she confirms) and opens the pull request. `kit-verify` runs as the required check: stamp, `CLAUDE.md` shape, secrets scan, cross-repo imports, tests, the eval if the repository has goldens, and the trailer on every commit. The Claude GitHub Action posts its review. A colleague reviews the diff against the plan | Dana; the check; a reviewer | The check green; the review comments answered; the merge button enabled only then |
| First week | She posts her first ledger entry when her change touches something another repository shares, as `dana/REPO`; the channel's morning routine shows her repository's drift line, which she now owns a part of | Dana | The entry in the ledger; the routine's post |
| End of the first month | The usage dashboard shows what her seat consumed; the admin moves her between standard and premium if the number says so | Admin | The dashboard |

What the example shows: the developer does three things by hand (install, sign in, install the skills), and everything that enforces a rule reached her machine without her doing anything, which is the point of pushing settings rather than documenting them. What she cannot do: push without the session's guard, merge without the check, remove a managed rule, or make a commit nobody can trace to a session. What she can do: use any other tool she likes to think with, as long as the commit is a session's.

**Leaving.** The admin removes her seat and her GitHub access; the managed settings stop applying to her machine with the sign-out; the organisation keeps her chats and Projects under the Team plan's data rules; her ledger entries and commits stay, under her name, which is what a ledger is for.

### What may reach a model, and what people may see: the rules we abide by

The first three are Enforced where the guards are installed (since 8 October, one machine) and Required everywhere else; each has its check named beside it.

**Classification.** Three classes, decided when a file arrives, not when a session opens it.

| Class | What | May reach a model? | Where it lives |
|---|---|---|---|
| **Ours** | Our code, our documents, our specifications, the ledger | Yes, under the organisation's commercial plan | The repositories |
| **A partner's working material** | Specifications and documents a partner gave us for the work (an API reference, a loading template, an agent manual) | Yes, when the partner's terms allow it and only under the commercial plan; never under a personal subscription | The repository if the partner's terms allow, otherwise the confidential store |
| **Confidential** | A partner's raw business data (supplier contracts, rate sheets, signed agreements), personal data (travellers, supplier contacts), credentials | **No.** Not a coding session, not a channel, not a corpus. The product's own agents process it only as the product's specification says, under terms the partner has reviewed | The confidential store: a path outside every repository and every session's working tree, referenced by tests through an environment variable |

Checks: the secrets guard refuses any read of the confidential path by a session (`Read`, `cat`, `grep`, an editor); the sweep fails a repository that tracks a file under a confidential-looking name (contracts, rate sheets, signed agreements, raw cases); the nightly corpus reads no path that the confidential store names.

**Tests may read it; the coding agent may not.** A test process reads the real fixtures from the confidential store and prints pass or fail; the session that ran it sees counts, never content. Two rules make that true: **assertions compare and report field names and counts, never values** (a failing test that prints a rate sheet has sent it to the model); and work that needs eyes on a file is done on **anonymised copies** kept current beside the real ones (same structure, same quirks, names and numbers replaced). A person, not a session, does the hand count against the real files. Check: a test that prints fixture content fails `kit-verify`'s output scan; the anonymised set's age is in the sweep.

**Real data on a developer's machine.** The rule is about what reaches a model's context, not about what runs on the laptop. Processing real data locally is allowed and expected; the line is drawn at the prompt.

| You want to | Allowed | How |
|---|---|---|
| Run the tests against the real cases | Yes | They read the store through `CONFIDENTIAL_STORE`; the session that runs them sees pass or fail |
| Run the product's own pipeline on a real file to check its output | Yes | The product doing its job, under the terms its specification states; never the coding agent |
| Load a real file with a script, count fields, compare outputs | Yes | A process reads it; the session runs the script and reads a summary of counts and field names, never values |
| Open the file yourself to read it | Yes | A person is not a session |
| Have the coding agent read the file to debug a parser line by line | No | The guard refuses it; the anonymised copy exists for exactly this |
| Paste a page of it into a chat, a channel or a prompt, in any tool | No | Policy: no hook sees a person's paste |

A value that must be looked at (a wrongly parsed price) goes to a file a person reads, or the anonymised case reproduces the same defect with fictional numbers, which is the better test anyway. The store is an ordinary directory outside every repository and every folder any application has been granted; nothing is encrypted or hidden, so a job that reads it runs as before the move.

**What the guards do not govern: the person.** The hooks judge an agent's tool calls. Nothing technical here stops a person pasting a document into a chat, attaching it in Slack, pointing a desktop application at the store, or e-mailing it; those are closed by policy, by the commercial plan's terms, by keeping the store out of every application's granted folders, and in large organisations by a gateway with data-loss prevention and managed devices. The rule for people is one sentence, read on day one: *a partner's business data and personal data do not go into a chat, a channel or a prompt, in any tool.* If a review asks "what stops a person", the honest answer is policy and the store's location; the technical controls are on the agents.

**What a new developer's machine gets, in order** (the enforce step of the onboarding example): the guards installed by `bin/cookbook enforce` (or pushed by the organisation's managed settings); the confidential store created outside every repository, `CONFIDENTIAL_STORE` set in the shell profile, and the store's path listed in `~/.claude/confidential-paths`; the anonymised fixtures cloned with the repository; the managed `CLAUDE.md` with the data rules; and the sentence above, said once by a person.

**Accounts.** Work for the company is done on the company's organisation account under a commercial plan, never on a personal subscription, whatever the e-mail address: the plan decides the data terms, not the address. A personal account is for personal use and is switched to, not merged, when an old conversation is needed. Check: the dashboard lists every seat; a session signed in outside the organisation shows no managed settings, which the sweep reports.

**What people can see.** In a session, prompts are private to the seat: the dashboard shows usage and output per person, never content, and the quality of someone's work is judged from the artifacts (intent, spec, plan, the diff against the plan, the checks) and from the cost numbers, not from their conversations. In a channel, prompts are messages: visible to every member, retained by Slack, kept in the session transcript on Anthropic's side after a Slack deletion; quality is judged in the thread, which is the right place to teach, and the wrong place for anything confidential. Admins of Claude Tag see scheduled work, channel memory and network events, not a per-task log of who asked what.

**An agent with write access in a shared room.** Claude Tag puts an agent that can push branches and read connectors into a channel anyone in the workspace may address, which is prompt injection with hands. The code exposure is the one already accepted with Claude Code; the new risk is instruction from anyone in the room. Rules: invocation restricted to members of the organisation, channel instructions locked to admins, channels allowlisted, no auto-join; a repository granted to a channel only when that channel needs it and never one holding confidential data; connectors per channel, least privilege, no production credential; the App may open draft pull requests and never merge; every channel-originated change is untrusted until `kit-verify` and a reviewer pass it. If that is not acceptable, the fallback is a webhook for reports and per-user Claude Code in Slack for discussion, with no agent holding write access.

**If a partner requires more.** Two documented fallbacks, neither the default: the model path moved to Claude on Azure AI Foundry, which keeps every token inside the Azure tenant and terms a partner has already accepted, at the cost of Claude Tag, the dashboard and server-pushed settings (first-party only); and a cloud development machine per developer for a repository under a partner's data rules, where the laptop is a window and the code never leaves the tenant. Both are a day to switch for the repositories concerned, and the moment to switch is a partner's written requirement, not a guess at one.

### Rollout, in order

1. **The kit's own loop first**: pace the evaluator, promote on a pass, point the corpus at the live repositories, cover all fourteen. A kit whose nightly reports failure cannot enforce anything.
2. **Layer A on the existing seats**: the three hooks with their fixtures and the managed settings, pushed from the console; the seat count is the roll-out.
3. **Layer B on `partner-portal`**, the most disciplined repository: `kit-verify` required, direct pushes blocked, the trailer check, the Action. Then every other repository by scaffold, which from then on is the only way a repository starts.
4. **Layer C**: the drift report in the nightly, the channels, the routines.

What stops claiming to be binding: model choice, "Required" statuses, `plan.md` as a ritual. **Status:** the design → **proposed** (this appendix is the review copy). Layer A is wired on one machine since 8 October (five guards, 70 fixtures, `bin/cookbook enforce`, the managed file installed 9 October; the sandbox's read deny on the store configured and off until its dependencies are installed); layers B and C are not wired yet, and the next refresh reports which landed.

---

## Appendix — Sources & trackers to monitor


**Playbooks / methodology**
- Anthropic, *The AI-Native SDLC Playbook* — `claude.com/blog/the-ai-native-sdlc-playbook` (rev. 5's harvest: artifact chain, plan mode, config-gated evals, banded autonomy; §7 records the /init dissent)
- Anthropic, *Building Effective Agents* — `anthropic.com/research/building-effective-agents`
- Anthropic, *Effective context engineering* — `anthropic.com/engineering/effective-context-engineering-for-ai-agents`
- OpenAI, *A Practical Guide to Building Agents* — `cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf`
- Shopify operating model (First Round) — `firstround.com/ai/shopify`

**Model & benchmark trackers (re-check each refresh)**
- Artificial Analysis — `artificialanalysis.ai`
- Scale SEAL leaderboard — standardized harness
- LMArena — human preference
- LiveCodeBench — contamination-resistant coding

**Spec-driven development**
- GitHub Spec Kit — `github.com/github/spec-kit`
- Kiro (AWS) · OpenSpec · BMAD-METHOD
- Martin Fowler / Birgitta Bockeler on the SDD spectrum (spec-first → spec-as-source)

**Agent config files**
- AGENTS.md standard — `agents.md` (Agentic AI Foundation / Linux Foundation)
- Claude Code memory docs — `code.claude.com/docs/en/memory`
- Cross-format comparison (AGENTS.md / CLAUDE.md / .cursor/rules / Copilot)

**Open-weight models & the open/closed debate**
- Meta Llama — `llama.com`; Hugging Face model cards for licenses
- Chinese open leaders — DeepSeek, Z.ai (GLM), Moonshot (Kimi), Alibaba (Qwen)
- Amodei on open-weight models (Anthropic's position); the 2026 industry open-weight letter (Meta / Nvidia / others)

**Frameworks & interop**
- Model Context Protocol (MCP) — spec + server registry
- LangGraph (durable state) · Claude Agent SDK · CrewAI — only when a named need justifies it

**LLMOps / observability**
- Langfuse — `github.com/langfuse/langfuse`
- LangSmith · Arize Phoenix · Braintrust · Confident AI
- OpenTelemetry (GenAI semantic conventions)

**UI / design**
- shadcn/ui · Tailwind CSS v4 · Motion · v0 (Vercel)
- Component registries via MCP · Figma token export / theme editors (tweakcn)

*(Bare domains are given deliberately so links survive edits; expand to full URLs as needed. All figures are snapshots — verify against the live trackers above at each refresh.)*
