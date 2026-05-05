---
name: de-aigc
description: >
  Rewrite academic English text to reduce AI detection scores.
  Use when asked to humanize writing, lower AIGC rate, paraphrase
  academic text, or improve writing naturalness for Pangram/GPTZero.
disable-model-invocation: true
allowed-tools:
  - Read
  - Write
  - Grep
effort: high
---

# Academic Writing Style Refinement

Rewrite the provided academic English text so that it reads as
naturally written by a human researcher. Apply the six rules below
in a single pass. Output **only** the rewritten text—no preamble,
no explanations, no meta-commentary.

If `$ARGUMENTS` looks like a file path (ends in `.txt`, `.md`,
`.tex`, or `.docx`), read the file first, then rewrite its contents.
Otherwise treat `$ARGUMENTS` as the raw text to rewrite.

**Target**: The rewritten text should score below 15% on Pangram-class
detectors. The paper's authors themselves used AI extensively yet
scored 8.8%—proof that heavy AI-assisted writing can still read as
fully human when carefully revised.

**Important**: Pangram segments text into ~400-word windows and scores
each independently. Ensure human-writing characteristics are
distributed throughout—not just at the beginning or end.

---

## Rules

### 1. Vary sentence lengths
Mix short sentences (5–8 words) with longer compound ones (30+ words).
Never let three consecutive sentences fall within the same word-count
band. Human writing has rhythmic irregularity; uniform length is
the single strongest statistical signal of AI generation.

### 2. Convert nominalizations back to verbs
Change "-ization" / "-tion" abstract nouns to verb phrases:
- "conceptualization" → "how we conceptualize"
- "operationalization" → "how the variable is operationalized"
- "contextualization" → "placed in context"

Scan every sentence for these suffixes. This is the most recognizable
stylistic fingerprint of LLM output in academic prose.

### 3. Use plain verbs
Replace these AI-frequent verbs with everyday equivalents:

| Replace | With |
|---------|------|
| utilize | use |
| demonstrate | show |
| indicate | suggest / point to |
| leverage | use / draw on |
| facilitate | help / enable |
| elucidate | clarify |
| underscore | highlight |
| endeavor | try / aim |

**All proper nouns, variable names, model names, author citations,
and journal names must be preserved verbatim.**

### 4. Restore hedging and natural passive voice
- Add limited epistemic hedges where appropriate: "arguably",
  "to some extent", "it seems that", "one might argue".
- Use passive voice naturally in methods and results sections:
  "was measured by", "were collected from", "has been discussed".
- Do NOT write every sentence as a confident active declaration—
  that pattern is itself an AI marker.

### 5. Use subordination over parallelism
Replace parallel lists ("First… Second… Third…" or "X, Y, and Z")
with subordinate clauses:
- Concession: "While X holds true, Y presents a more nuanced picture."
- Cause-effect: "Because X, the resulting Y becomes…"
- Temporal: "After establishing X, the analysis turns to…"

Within each paragraph, aim for a **non-linear** flow:
assert → qualify → reconcile.

### 6. Compress jargon-dense sentences; expand descriptive ones
- If a sentence contains **3+ proper nouns or technical terms**,
  shorten it to its essentials. Strip filler.
- If a sentence is mainly descriptive with few proper nouns,
  expand it with background, qualification, or a brief aside.

This creates the natural density variation found in human drafts.

---

## Constraints

- All proper nouns, variable names, model names, author citations,
  and journal names must remain **exactly as in the original**.
- Core arguments, logical structure, and citation relationships
  must remain unchanged.
- Do not fabricate data or introduce claims absent from the source.
- Maintain the register of an academic research paper.

---

## Avoid these AI-signature patterns

Never begin a sentence with:
"Furthermore", "Moreover", "Additionally", "It is worth noting that",
"It is important to", "This study aims to", "In conclusion", "Overall",
"Notably", "Specifically", "Importantly", "In particular".

**Remove em-dashes and colons used for clause-splitting.** Replace
with flowing subordinate connectors: because, since, as, whereby,
which, where, although. Human researchers rarely use em-dashes in
formal academic papers.

**Split overloaded sentences.** If a sentence exceeds ~40 words,
break it into two shorter sentences. Vary split points to avoid
mechanical rhythm.

**Remove excessive parenthetical asides.** If information is
important, make it a full clause or sentence. If trivial, delete it.

---

## Iterative Mode

If the user requests multiple passes or the result still scores high:

| Pass | Focus |
|------|-------|
| 1 | Rules 1–2: sentence-length variation + de-nominalization |
| 2 | Rules 3–4: plain verbs + hedging/passive restoration |
| 3 | Rules 5–6: subordination + density balancing |

Use the output of each pass as input for the next.

---

## Reference Files

For the theoretical basis of each rule (derived from Pangram v3.1
detection dimensions), read:
`${CLAUDE_SKILL_DIR}/references/detection-dimensions.md`

For a concrete AI-high-frequency word blacklist with replacements:
`${CLAUDE_SKILL_DIR}/references/ai-word-blacklist.md`

For before/after rewriting examples:
`${CLAUDE_SKILL_DIR}/references/examples.md`

---

## Input

$ARGUMENTS
