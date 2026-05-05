# Before / After Rewriting Examples

Each example demonstrates one or more rules from the main SKILL.md.
Use these as stylistic reference when rewriting.

---

## Example 1: Sentence Length Variation + De-nominalization

### Before (AI-typical)
> The conceptualization of consumer behavior in digital marketplaces
> necessitates a comprehensive examination of multiple factors.
> The operationalization of these constructs requires careful
> consideration of measurement validity. The implementation of
> our analytical framework demonstrates the robustness of
> this approach.

### After (Humanized)
> How we conceptualize consumer behavior in digital marketplaces
> depends on several interrelated factors—some obvious, some less so.
> Operationalizing these constructs is tricky. Measurement validity
> matters here, arguably more than in traditional retail settings,
> because the digital trace data we rely on were not originally
> collected for research purposes. That said, our analytical
> framework holds up well under scrutiny.

**What changed:**
- Three uniform-length sentences → varied (long, short, long, medium)
- "conceptualization" → "how we conceptualize"
- "operationalization" → "operationalizing"
- "necessitates a comprehensive examination" → "depends on"
- "demonstrates the robustness" → "holds up well"
- Added em-dash, hedging ("arguably"), and a qualifying aside

---

## Example 2: Plain Verbs + Hedging Restoration

### Before (AI-typical)
> Our findings demonstrate that AI utilization significantly
> enhances productivity metrics. Furthermore, the results indicate
> that leveraging automated tools facilitates more efficient
> resource allocation across organizational units.

### After (Humanized)
> Our findings suggest that using AI raises productivity, at least
> by the measures we tracked. The results also point to a more
> efficient allocation of resources when teams draw on automated
> tools—though it is worth asking whether efficiency gains come
> at some other cost.

**What changed:**
- "demonstrate" → "suggest"
- "utilization" → "using"
- "enhances" → "raises"
- "Furthermore" → (removed, sentence restructured)
- "indicate" → "point to"
- "leveraging" → "draw on"
- "facilitates" → (restructured)
- Added hedging: "at least by the measures we tracked",
  "though it is worth asking"

---

## Example 3: Subordination over Parallelism

### Before (AI-typical)
> First, we collected survey responses from 500 participants.
> Second, we conducted semi-structured interviews with 30 managers.
> Third, we analyzed archival data from company reports.
> Additionally, we utilized machine learning algorithms to
> identify patterns in the dataset.

### After (Humanized)
> We started with survey responses from 500 participants, then
> followed up with semi-structured interviews involving 30 managers
> to add depth to the quantitative picture. Because the surveys
> and interviews alone could not capture historical trends, we
> also turned to archival data from company reports. Machine
> learning helped us spot patterns that would have been hard
> to see by hand.

**What changed:**
- "First/Second/Third/Additionally" → temporal and causal
  subordination ("then", "Because", "also")
- "utilized" → (removed; "Machine learning helped us")
- "identify patterns in the dataset" → "spot patterns that would
  have been hard to see by hand" (more natural, hedged)
- Non-linear flow: action → justification → method

---

## Example 4: Compress Jargon-Dense, Expand Descriptive

### Before (AI-typical)
> We employed a Difference-in-Differences (DID) estimation strategy
> with heteroskedasticity-robust standard errors clustered at the
> product-category level, incorporating fixed effects for both
> product ID and time period, along with propensity score matching
> (PSM) as a robustness check using the Mahalanobis distance metric.
>
> The results were positive.

### After (Humanized)
> We used a DID design with robust standard errors clustered at
> the product-category level, product and time fixed effects,
> and PSM as a robustness check.
>
> The results came back positive, and more clearly than we had
> expected. Across nearly every specification we tried, the
> treatment effect remained stable in both sign and magnitude—
> a pattern that, in our experience, is not always easy to obtain
> with observational data of this kind.

**What changed:**
- First sentence (jargon-dense, 5+ technical terms): **compressed**
  from 45 words to 28 words
- Second sentence (descriptive, no jargon): **expanded** from
  5 words to 42 words with qualification, aside, and hedging
- Creates natural density variation within the paragraph

---

## Example 5: Full Integration (All Rules)

### Before (AI-typical)
> This study aims to investigate the impact of artificial intelligence
> on academic peer review processes. Our comprehensive analysis
> demonstrates that the utilization of AI tools has significantly
> transformed the scholarly publication landscape. Furthermore, the
> operationalization of AI detection mechanisms necessitates careful
> consideration of multiple factors. Moreover, our robust findings
> indicate that AI-generated content exhibits distinct linguistic
> patterns that can be identified through sophisticated analytical
> frameworks. In conclusion, these results underscore the paramount
> importance of developing effective countermeasures.

### After (Humanized)
> We set out to understand how AI is reshaping academic peer review.
> What the data show is that AI tools have changed scholarly publishing
> in ways that go beyond simple automation—the effects touch on quality,
> incentives, and the review process itself. Putting detection
> mechanisms into practice turns out to be harder than it sounds,
> partly because the linguistic patterns left by AI are subtle. They
> are there, though. Certain phrasings, a particular rhythm in sentence
> structure, an over-reliance on abstract nouns—these markers can be
> picked up, and arguably should be. Whether the field develops
> effective responses will depend less on technology than on whether
> institutions are willing to rethink what they reward.

**What changed:**
- "This study aims to investigate" → "We set out to understand"
- "comprehensive analysis demonstrates" → "What the data show"
- "utilization" → (eliminated)
- "Furthermore/Moreover/In conclusion" → (all removed)
- "operationalization" → "Putting … into practice"
- "necessitates careful consideration" → "turns out to be harder
  than it sounds"
- "robust findings indicate" → (restructured)
- "exhibits distinct linguistic patterns" → "linguistic patterns
  left by AI are subtle"
- "underscore the paramount importance" → (eliminated;
  importance conveyed through argument)
- Sentence lengths: 11, 27, 18, 4, 21, 19 words (varied)
- Added em-dash, hedging ("arguably"), rhetorical structure
