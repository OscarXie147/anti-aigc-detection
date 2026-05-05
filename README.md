# Anti-AIGC Detection — Academic Writing Humanizer

Reduce Pangram v3.1 AI-detection scores on academic English writing to below 15%.  
Critical threshold is 30% — above it, desk rejection rates jump ~30 percentage points.  
Benchmark target: **8.8%** (the source paper's own Pangram score despite heavy AI use).

---

## Source Paper

> Gartenberg, C., Greenwald, A., King, M. D., Litov, L. P., Luca, M., Malmendier, U., Mukherjee, A., & Rossi, A. G. (2026). More versus better: Artificial intelligence incentives and the emerging crisis in peer review. *Organization Science*.

This tool operationalizes the detection-evasion methodology described in the paper's own writing process. The paper's authors used AI extensively in drafting yet scored 8.8% on Pangram v3.1 — proof that AI-assisted writing can read as fully human when carefully revised. The six rules below are reverse-engineered from the 9 Pangram detection dimensions the paper documents.

---

## Two Components

### 1. `de-aigc-skill/` — Claude Code slash command (`/de-aigc`)

A single-pass rewriter invoked directly in the Claude Code CLI. No server, no API key setup — runs inline as a Claude skill.

```bash
# In Claude Code CLI:
/de-aigc path/to/your-draft.txt

# Or paste text directly:
/de-aigc "Your academic paragraph here..."
```

### 2. `de-aigc-web/` — Flask web app (three-phase pipeline)

A browser UI that applies a three-phase pipeline with streaming SSE output, then an optional on-demand Review step.

```bash
cd de-aigc-web
pip install -r requirements.txt   # flask, requests
python app.py                      # → http://localhost:5000
```

The web app requires a DeepSeek API key set as the `DEEPSEEK_API_KEY` environment variable.

---

## The Six Rewriting Rules

Derived from reverse-engineering the 9 Pangram v3.1 detection dimensions.

### Rule 1 — Vary Sentence Lengths (strongest single signal)

Mix short sentences (5–8 words) with longer compound ones (30+ words).  
Never let three consecutive sentences fall within the same word-count band.  
Uniform sentence length is the single strongest statistical fingerprint of LLM output.

**Targets:** Flesch Reading Ease ↑, FK Grade Level ↓, FOG Index ↓

### Rule 2 — Convert Nominalizations Back to Verbs

Change `-ization`, `-tion`, `-ment`, `-ance`, `-ence`, `-ity` abstract nouns to verb phrases.

| Before (AI) | After (Human) |
|---|---|
| conceptualization | how we conceptualize |
| operationalization | how the variable is operationalized |
| utilization | using / the use of |
| implementation | how it is implemented |
| consideration | considering / weighing |

This is the single most recognizable stylistic fingerprint of LLM output in academic prose.

**Targets:** Nominalization dimension (strongest AI fingerprint)

### Rule 3 — Use Plain Verbs

| Replace | With |
|---|---|
| utilize | use |
| demonstrate | show |
| indicate | suggest / point to |
| leverage | use / draw on |
| facilitate | help / enable |
| elucidate | clarify |
| underscore | highlight |
| endeavor | try / aim |
| encompass | include / cover |
| substantiate | support / back up |

**Targets:** Jargon dimension, Flesch Reading Ease

### Rule 4 — Restore Hedging and Natural Passive Voice

AI writes with excessive confidence and over-actively. Both are detectable.

- **Hedging**: Add epistemic markers where appropriate: *"arguably"*, *"to some extent"*, *"it seems that"*, *"one might argue"* — max one per 4 sentences.
- **Passive voice**: Use naturally in methods and results sections: *"was measured by"*, *"were collected from"*. Academic writing expects passive; AI unexpectedly avoids it.

**Targets:** Hedging dimension ↑, Passive Voice dimension (AI is anomalously active)

### Rule 5 — Use Subordination Over Parallelism

Replace parallel lists ("First… Second… Third…") with subordinate clauses.

| Before (AI) | After (Human) |
|---|---|
| First, we did X. Second, we did Y. Third, we did Z. | We started with X, then followed up with Y to add depth. Because X alone could not capture Z, we also... |
| Furthermore, X. Moreover, Y. Additionally, Z. | X. That said, Y — a pattern that, in our experience, is not always easy to obtain. |

Non-linear paragraph flow: **assert → qualify → reconcile**

**Targets:** Transitional phrase patterns, structural uniformity

### Rule 6 — Compress Jargon-Dense; Expand Descriptive

- **3+ technical terms in one sentence** → shorten to essentials
- **Descriptive sentence with few proper nouns** → expand with background, qualification, or a brief aside

Creates natural density variation. Human drafts are uneven; AI output is suspiciously consistent.

**Targets:** Jargon dimension, sentence-level specificity variation

---

## Pangram Detection Dimensions

The 9 dimensions scored by Pangram v3.1 (from the source paper):

| Dimension | AI text pattern | Rules targeting it |
|---|---|---|
| Flesch Reading Ease | Lower (harder to read) | 1, 2, 3 |
| FK Grade Level | Higher | 1, 2 |
| FOG Index | Higher | 1, 2, 3 |
| SMOG Index | Higher | 2, 3 |
| **Nominalization** | **Much higher** — strongest fingerprint | **2** |
| Passive Voice | Lower (AI writes more actively) | 4 |
| Jargon | Higher | 3, 6 |
| Hedging | Lower (AI over-asserts) | 4 |
| Specificity | Slightly higher | 6 |

### Critical Score Thresholds

| Score | Meaning |
|---|---|
| < 15% | "Little to no AI writing" — editorial outcomes indistinguishable from 0% |
| 15–30% | "Collaborative" use — slightly elevated acceptance rates |
| **30%** | **Critical threshold** — desk rejection rate jumps ~30 percentage points |
| 70%+ | "Primarily AI-generated" — only 3.2% receive R&R |
| **8.8%** | Source paper's own score — benchmark target |

---

## Web App Architecture

### Pipeline phases

| Phase | Model | Mode | Purpose |
|---|---|---|---|
| 1. Scan | `deepseek-v4-flash` | thinking=True | Classify each sentence: LOCKED / CAUTION / FREE, per paragraph in parallel |
| 2. Light | `deepseek-v4-pro` | temperature=0.9 | Single call, conservative rewrite of all non-LOCKED sentences |
| 3. Heavy | `deepseek-v4-pro` | temperature=0.9 | Chunked parallel rewrite (CHUNK_SIZE=5, CONTEXT_SIZE=2 sliding window) |
| 4. Review | `deepseek-v4-pro` | thinking=True | On-demand: removes fabricated sentences, restores paragraph structure |

### Sentence classification

- **LOCKED**: Statistical results, APA citations as grammatical subject, formulas, % values — never rewritten
- **CAUTION**: Causal mechanism descriptions, variable names — minimal edits only
- **FREE**: Prose, literature review, transitions — all rules applied

### Why chunked processing?

The "lost-in-the-middle" attention decay problem: models apply rules at 0% rate by the final sentences of a long prompt. Each chunk of 5 sentences gets its own API call, keeping the full prompt in the model's active attention window. Pangram scores each ~400-word window independently — chunking ensures every window is treated.

### DeepSeek API note

DeepSeek v4 models have thinking enabled by default. Temperature is silently ignored when thinking is active.

```python
# WRONG — temperature silently ignored
payload["temperature"] = 0.9

# CORRECT
payload["thinking"] = {"type": "disabled"}
payload["temperature"] = 0.9
```

---

## Project Structure

```
Anti-AIGC-Detection-Skill/
├── de-aigc-skill/              # Claude Code slash command
│   ├── SKILL.md                # Skill definition + all 6 rules
│   └── references/
│       ├── detection-dimensions.md   # Theoretical basis (9 Pangram dimensions)
│       ├── ai-word-blacklist.md      # AI-frequent words + replacements
│       └── examples.md              # Before/after rewriting examples
└── de-aigc-web/                # Flask web app
    ├── app.py                  # Backend: pipeline + DeepSeek API calls
    ├── index.html              # Frontend: SSE streaming UI
    └── requirements.txt
```

---

## License

MIT
