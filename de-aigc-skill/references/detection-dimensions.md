# Detection Dimensions: Theoretical Basis

This file explains the 9 writing-quality indicators used by AI
detection tools (documented in the Organization Science AI Task Force
paper, based on Pangram v3.1). Each dimension maps to one or more
rules in the main SKILL.md.

---

## Readability Indicators

### Flesch Reading Ease
- Scale: 0–100, higher = easier to read
- AI pattern: AI text scores **lower** (harder to read), ρ = −0.4
  with AI score (p ≤ .001)
- Targeted by: Rules 1, 2, 3 (shorter sentences, simpler words,
  plain verbs all raise Flesch)

### Flesch-Kincaid Grade Level
- Converts text difficulty to US school grade
- AI pattern: AI text scores **higher** (requires more education)
- Targeted by: Rules 1, 2 (de-nominalization and sentence variation
  lower grade level)

### FOG Index (Gunning FOG)
- Formula: 0.4 × (Avg Sentence Length + % Complex Words)
- "Complex words" = 3+ syllables
- AI pattern: **significantly higher** in AI text
- Targeted by: Rules 1, 2, 3 (breaking long sentences, replacing
  multi-syllable nominalizations, using plain verbs)

### SMOG Index
- Simple Measure of Gobbledygook
- Emphasizes polysyllabic word density
- AI pattern: **significantly higher** in AI text
- Targeted by: Rules 2, 3 (same mechanism as FOG)

---

## Style Indicators

### Nominalization
- Converting verbs/adjectives to nouns:
  conceptualize → conceptualization
- AI pattern: **significantly higher** — the single most
  recognizable AI stylistic fingerprint
- Targeted by: **Rule 2** (primary target)

### Passive Voice
- Proportion of passive constructions ("was analyzed by…")
- AI pattern: **lower** than human (AI writes more actively)
- Counter-intuitively, this makes AI text *less* natural in
  academic contexts where passive is expected
- Targeted by: **Rule 4** (restore natural passive)

### Jargon
- Density of domain-specific terminology
- AI pattern: **significantly higher**
- Targeted by: Rules 3, 6 (plain verbs + compression of
  jargon-dense sentences)

### Hedging
- Frequency of uncertainty markers: "might", "could", "suggests",
  "appears to"
- AI pattern: **lower** — AI writes with excessive confidence
- Targeted by: **Rule 4** (restore epistemic hedging)

### Specificity
- Density of concrete information (numbers, statistics, names)
- AI pattern: slightly **higher** — AI tends to list more
  numbers and specific claims
- Note: This is the only dimension where AI performs marginally
  "better", but superficial specificity ≠ quality

---

## Summary: Direction of Each Indicator

| Direction | Indicator | AI Text |
|-----------|-----------|---------|
| Higher = Better | Flesch Reading Ease | **Lower** (worse) |
| Higher = Better | Specificity | Slightly higher |
| Higher = Worse | Grade Level | **Higher** (worse) |
| Higher = Worse | FOG Index | **Higher** (worse) |
| Higher = Worse | SMOG Index | **Higher** (worse) |
| Higher = Worse | Nominalization | **Higher** (worse) |
| Higher = Worse | Passive Voice | Lower (marginally better) |
| Higher = Worse | Jargon | **Higher** (worse) |
| Higher = Worse | Hedging | Lower (marginally better) |

The 6 rules in SKILL.md collectively reverse 7 of the 9 dimensions
where AI text deviates from human writing. Specificity is left
untouched (no harm), and passive voice is actively restored to
natural academic levels.

---

## Detection Mechanism: 400-Word Windows

Pangram segments text into approximately 400-word windows and
scores each independently. For multi-segment texts (full manuscripts),
a word-count-weighted average is computed across all segments.
For single-segment texts (abstracts), the score blends confidence
that AI was used with the estimated proportion of AI involvement.

**Implication for rewriting**: Human-writing characteristics must
be distributed throughout the entire text, not concentrated at the
beginning or end. Each ~400-word block should independently
exhibit the patterns targeted by Rules 1–6.

---

## Critical Score Thresholds (from the paper)

| Threshold | Meaning |
|-----------|---------|
| < 15% | "Little to no AI writing" — editorial outcomes indistinguishable from 0% |
| 15–30% | "Collaborative" use — slightly elevated success rates |
| **30%** | **Critical dividing line** — desk rejection rate jumps ~30 percentage points above this |
| 70%+ | "Primarily AI-generated" — only 3.2% receive R&R |
| **8.8%** | The paper's own Pangram score, despite extensive AI use in production — benchmark for "human-first" AI collaboration |

The paper explicitly states: "Submitted manuscripts with scores
below 30% receive editorial outcomes that are indistinguishable
from those with a score near 0%. Above it, outcomes deteriorate."

**Target for rewriting: < 15%, ideally approaching 8.8%.**
