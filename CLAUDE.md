# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Reduce Pangram v3.1 AI-detection scores on academic English writing to below 15%. The critical threshold is 30% — above it, desk rejection rates jump ~30 percentage points. The benchmark target is 8.8% (the paper's own Pangram score despite heavy AI use).

## Two Components

### 1. `de-aigc-skill/` — Claude Code slash command (`/de-aigc`)
A single-pass rewriter invoked directly in the Claude Code CLI. Reads `SKILL.md` for rules and the `references/` folder for supporting lookup tables. No server, no API key setup — runs inline as a Claude skill.

### 2. `de-aigc-web/` — Flask web app (the primary tool)
A browser UI that applies a three-phase pipeline with streaming SSE output, then an optional on-demand Review step.

**Run the web app:**
```
cd de-aigc-web
pip install -r requirements.txt   # flask, requests
python app.py                      # → http://localhost:5000
```

## Web App Architecture

### Pipeline phases (all async/SSE)

| Phase | Model | Mode | Purpose |
|---|---|---|---|
| 1. Scan | `deepseek-v4-flash` | thinking=True | Classify each sentence: LOCKED / CAUTION / FREE. Run per-paragraph in parallel. |
| 2. Light | `deepseek-v4-pro` | temperature=0.9 | Single call, conservative rewrite of all non-LOCKED sentences. |
| 3. Heavy | `deepseek-v4-pro` | temperature=0.9 | Chunked parallel rewrite (CHUNK_SIZE=5 sentences, CONTEXT_SIZE=2 sliding window). Highest Pangram impact. |
| 4. Review | `deepseek-v4-pro` | thinking=True | On-demand POST to `/api/review`. Removes fabricated sentences + restores paragraph structure from original. Triggered by user after sentence selection. |

### Sentence classification
- **LOCKED**: Statistical results, APA citations as grammatical subject, formulas, % values — never rewritten, never included in output
- **CAUTION**: Causal mechanism descriptions, variable names — rules 1, 4, 5 only (splitting allowed, no fabrication)
- **FREE**: Prose, literature review, transitions — all rules applied

### Paragraph-awareness
Input is split by `\n\n` before scanning. Each paragraph is scanned separately in parallel. IDs are reassigned sequentially after merge. `para_breaks` (list of last sentence IDs per paragraph) is sent to the frontend, which inserts `\n\n` in `updateComposition()`.

### Deduplication
Heavy chunks use a sliding window: the 2 preceding sentences are sent as read-only context. The frontend applies first-wins dedup (`if (!heavyRewrites[r.id])`) to prevent context sentences from appearing as output.

## Critical DeepSeek API Behavior

DeepSeek v4 models have thinking **enabled by default**. Temperature is silently ignored when thinking is active. To use temperature, you must explicitly disable thinking:

```python
# WRONG — temperature is silently ignored
payload["temperature"] = 0.9

# CORRECT
payload["thinking"] = {"type": "disabled"}
payload["temperature"] = 0.9
```

The `_call_deepseek()` helper in `app.py` handles this correctly — always use it rather than calling the API directly.

## Key Constants (`app.py`)

```python
SCAN_MODEL     = "deepseek-v4-flash"
REWRITE_MODEL  = "deepseek-v4-pro"
CHUNK_SIZE     = 5      # sentences per heavy chunk
CONTEXT_SIZE   = 2      # read-only preceding sentences per chunk
HEAVY_THINKING = False  # True reverts to ~95% AI detection — do not enable
```

## Prompt Design Principles

Prompts are structured in priority tiers (CRITICAL → IMPORTANT → STYLE) so attention decay affects only lower-priority rules. The highest-impact Pangram rules come first:

1. **SPLIT** — sentences over 25 words → two of 10–20 words (strongest single signal)
2. **DE-NOMINALIZE** — `-tion/-ment/-ance/-ence/-ity/-ization` → verb phrases
3. **LENGTH VARIETY** — never 3+ consecutive sentences in same word-count band
4. **PLAIN VERBS** — utilize→use, demonstrate→show, etc.
5. **PASSIVE** — keep "we" in contribution sentences; passive in methods/data
6. **HEDGE** — max 1 hedge marker per 4 sentences; never hedge statistical findings

The "lost-in-the-middle" attention decay problem (0% AI at front, 100% at back) was the original motivation for chunked processing. Each chunk of 5 sentences gets its own API call, keeping the full prompt in the model's active attention window.

## Pangram Detection Dimensions

The 9 dimensions scored (from `references/detection-dimensions.md`):

| Dimension | AI text direction | Primary rules targeting it |
|---|---|---|
| Flesch Reading Ease | Lower (harder) | SPLIT, DE-NOMINALIZE, PLAIN VERBS |
| FK Grade Level | Higher | SPLIT, DE-NOMINALIZE |
| FOG / SMOG | Higher | SPLIT, DE-NOMINALIZE, PLAIN VERBS |
| Nominalization | Higher — strongest fingerprint | DE-NOMINALIZE |
| Passive Voice | Lower (AI writes more actively) | PASSIVE rule |
| Jargon | Higher | PLAIN VERBS, sentence compression |
| Hedging | Lower (AI over-asserts) | HEDGE rule |

Pangram scores each ~400-word window independently. Human-writing characteristics must be distributed throughout, not front-loaded.
