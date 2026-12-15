<!-- cookbook §7 (agent config files) · status: Adopting · purpose: What makes a prompt worth keeping as an artifact -->

# Prompts

An agentic developer's unit of work is a prompt, so a practice that ships without one
makes every reader reinvent it. These are the prompts behind practices the cookbook
already argues for — copy, fill the bracketed parts, run.

A prompt earns a place here only if it meets all four:

1. **It enacts a cookbook practice**, and its header names the section.
2. **It encodes the order that matters.** Most of the value is sequencing — check before
   fix, refute before confirm, audit before edit. If the steps could be reordered freely,
   it is a description, not a prompt.
3. **It says what to do when the model is unsure** — stop and ask, or default to the safe
   answer. A prompt without that clause invents its way past ambiguity.
4. **It carries a "why it is shaped like this" note.** Someone will want to change it, and
   they should know which parts are load-bearing.

Keep them short enough to read before running. A prompt nobody reads is a prompt nobody
can correct.
