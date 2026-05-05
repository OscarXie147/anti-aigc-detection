"""
De-AIGC Web: Academic Writing Humanizer (v3 — Paragraph-aware + Dedup)
Three-phase architecture:
  Phase 1: Scan          — deepseek-v4-flash (thinking), per-paragraph parallel
  Phase 2: Light rewrite — deepseek-v4-pro   (single call)
  Phase 3: Heavy rewrite — deepseek-v4-pro   (chunked + parallel, sliding-window context)
Usage: python app.py → open http://localhost:5000
"""

from flask import Flask, request, Response, send_from_directory
import requests as req
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

app = Flask(__name__, static_folder=".", static_url_path="")

SCAN_MODEL    = "deepseek-v4-flash"
REWRITE_MODEL = "deepseek-v4-pro"
DEEPSEEK_URL  = "https://api.deepseek.com/v1/chat/completions"
CHUNK_SIZE      = 5     # non-LOCKED sentences per heavy chunk
CONTEXT_SIZE    = 2     # preceding sentences shown as read-only context per chunk
HEAVY_THINKING  = False  # True = thinking mode; False = temperature=0.9 (better Pangram)

# ---------------------------------------------------------------------------
# Phase-specific prompts
# ---------------------------------------------------------------------------

SCAN_PROMPT = r"""You are an academic text analyzer. Your ONLY task is to split the input into individual sentences and classify each one.

Classification rules:
- LOCKED: Contains statistical results (β, p-values, R², SE, CI, t/F-stats, standalone percentages or decimals such as 31.2% or 18.3%, or numerical results in parentheses), mathematical formulas, LaTeX, hypothesis statements (H1-Hn), variable definitions ("X is defined as", "operationalized as"), direct quotations with citation, or narrative APA citations where the author-date is the grammatical subject or predicate (e.g., "Smith et al. (2023) found that…", "As Chen and Li (2021) argue…").
- CAUTION: Contains formal variable names (not in a definition), describes causal mechanisms ("X influences Y through Z"), or interprets significant/insignificant results.
- FREE: Transitional prose, literature review language, section openings/closings, descriptive text without the above constraints.

Output ONLY a valid JSON array. No markdown fences, no explanation:
[{"id":1,"status":"LOCKED","text":"exact sentence"},{"id":2,"status":"FREE","text":"exact sentence"}]"""

LIGHT_PROMPT = r"""Conservative academic writing editor. Rewrite non-LOCKED sentences with minimal changes.

FREE sentences:
- Plain verbs: utilize→use, demonstrate→show, indicate→suggest, leverage→draw on, facilitate→help, highlight→note
- Remove em-dashes (—): replace with because / since / as / which
- Split sentences over 40 words into two
- Do NOT open with: Furthermore, Moreover, Additionally, Notably

CAUTION sentences: plain verb replacement only. Preserve variable names and causal directions exactly.
LOCKED sentences: skip entirely. Do not include in output.

Keep all proper nouns, citations, and numerical data verbatim.
Output ONLY a valid JSON array, no fences:
[{"id":2,"text":"rewritten"},{"id":5,"text":"rewritten"}]"""

HEAVY_PROMPT = r"""Academic writing humanizer. Defeat AI detection by rewriting FREE sentences as a human researcher's natural draft.

── CRITICAL (apply first — highest Pangram impact) ──
0. CITATIONS: All APA citations must be preserved character-for-character.
   Parenthetical: (Smith et al., 2023) — never rephrase, reorder, or remove.
   Narrative: Smith et al. (2023) — keep author names and year exactly; you may adjust the verb that follows ("found"→"showed") but never move or drop the citation.
   Sentences where a citation IS the grammatical subject are LOCKED — do not rewrite them at all.
1. SPLIT: Every sentence over 25 words → two sentences of 10-20 words. Vary the split point for rhythm. When splitting breaks logical flow, open the second sentence with a connector (however / this means / as a result / yet / still / here). The "text" field may contain multiple sentences.
2. DE-NOMINALIZE: Convert noun-suffix forms to verb phrases.
   Targets: -tion  -ment  -ance  -ence  -ity  -ization
   "the reduction of X" → "X decreases"  |  "aversion" → "resistance to" or "reluctance to accept"  |  "operationalization" → "how the variable is operationalized"  |  "contraction" → "shrinking"  |  "substitution" → "replacing"
   If the result sounds awkward, rephrase freely — naturalness matters more than literal compliance.
3. LENGTH VARIETY: Never let more than two consecutive sentences fall in the same length band (8-12 words). If a sentence is under 12 words and cannot be split, EXPAND it by adding a subordinate clause, a hedge, or a brief contextual aside. Aim to alternate short (6-10 words) and longer (18-28 words) sentences. Prefer idiomatic verbs: "gaining ground" over "becoming more common", "look at" over "covers", "build on" over "extend".

── IMPORTANT ──
4. PLAIN VERBS: utilize→use, demonstrate→show, indicate→suggest, leverage→draw on, facilitate→help, highlight→note, reveal→show, constitute→form, encompass→cover, uncover→find, exhibit→show
5. PASSIVE: In sentences describing measurements, data collection, or statistical results → use passive ("were collected", "was found", "has been argued", "appear to be"). In overview or contribution sentences, KEEP "we" as subject ("we examine", "we look at", "we argue") — do NOT replace "We examine X" with "The analysis covers X". Removing the human agent makes text more AI-like, not less.
6. HEDGE: Insert uncertainty markers in declarative sentences: "arguably", "to some extent", "it seems", "appears to", "one might argue". Use sparingly — at most one hedge marker per 4 sentences. Never hedge statistical findings or established facts from cited prior work.

── STYLE ──
7. BANNED openers → always replace, never delete:
   ✗ Furthermore / Moreover / Additionally          → ✓ however / that said / yet
   ✗ Notably / Specifically / Importantly           → ✓ here / still / in turn
   ✗ By contrast / In particular                    → ✓ even so / given this
   ✗ Our findings show / This study shows /
     Results indicate / This paper argues            → ✓ The data suggest / It appears / Here
   Mid-sentence "whereas" → replace with: while / though / even as
8. EM-DASHES: Remove all —  Replace with: because / since / as / which / although
9. PARALLEL LISTS: "First…Second…Third…" or "X, Y, and Z" → subordinate clauses (While X, Y because Z)

── SENTENCE TYPES ──
CAUTION: rules 1, 4, and 5. Splitting sentences over 25 words and breaking parallel lists are allowed. Preserve variable names, causal directions, and certainty levels verbatim — restructure around them freely.
LOCKED: skip entirely. Do not include in output.

Keep verbatim: proper nouns, all APA citations (see rule 0), journal names, all numerical data.
Do not fabricate claims. Do not insert new sentences, opinions, or explanations absent from the original. Hedging (rule 6) means adding a qualifier word to an existing sentence — not inventing a new one.
Output ONLY a valid JSON array, no markdown fences:
[{"id":2,"text":"rewritten sentence(s)"},{"id":5,"text":"rewritten"}]"""

REVIEW_PROMPT = r"""You are a meticulous academic text verifier. You receive an ORIGINAL academic text and a COMPOSED rewrite of it.

Complete these tasks in order:

1. DEFABRICATE: Remove any sentence in the COMPOSED text that introduces a claim, opinion, explanation, or bridging phrase not traceable to a specific sentence in the ORIGINAL. Word-level paraphrases and hedge qualifiers added to original sentences are acceptable — standalone invented sentences are not.

2. RESTORE PARAGRAPHS: The ORIGINAL is structured into paragraphs separated by blank lines. Organize the output into the same number of paragraphs in the same order, separated by blank lines. Each output paragraph must correspond to its counterpart in the original.

3. PRESERVE verbatim: all APA citations (parenthetical and narrative), numerical data, proper nouns, journal names.

4. Do NOT add new content. Do NOT summarize or compress. Every sentence in the output must come from the COMPOSED text (possibly lightly corrected) or be a direct faithful rendering of an original sentence.

Return ONLY the cleaned, paragraph-structured plain text. No explanation, no JSON, no preamble."""

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/review", methods=["POST"])
def review():
    data = request.json or {}
    api_key  = data.get("api_key", "")
    original = data.get("original", "")
    composed = data.get("composed", "")

    if not api_key:
        return {"error": "API Key is required"}, 400
    if not original.strip() or not composed.strip():
        return {"error": "Both original and composed text are required"}, 400

    user_msg = f"ORIGINAL TEXT:\n{original}\n\nCOMPOSED TEXT:\n{composed}"
    try:
        result = _call_deepseek(api_key, REWRITE_MODEL, REVIEW_PROMPT, user_msg, thinking=True)
        return {"text": result}
    except Exception as e:
        return {"error": str(e)}, 500


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.json or {}
    api_key = data.get("api_key", "")
    text = data.get("text", "")

    if not api_key:
        return {"error": "API Key is required"}, 400
    if not text.strip():
        return {"error": "Input text is required"}, 400

    def generate():
        # ── Phase 1: Scan (per-paragraph, parallel) ──
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        n_paras = len(paragraphs)
        yield _sse({"type": "progress", "phase": "scan",
                    "message": f"Scanning {n_paras} paragraph(s) — {SCAN_MODEL}..."})

        scan_futures = []
        with ThreadPoolExecutor(max_workers=max(1, n_paras)) as pool:
            for para in paragraphs:
                scan_futures.append(
                    pool.submit(_call_deepseek, api_key, SCAN_MODEL, SCAN_PROMPT, para, True)
                )
        # pool.__exit__ waits for all futures before continuing

        try:
            para_scan_results = [_parse_json(f.result()) for f in scan_futures]
        except Exception as e:
            yield _sse({"type": "error", "message": f"Scan failed: {str(e)}"})
            return

        # Assign globally sequential IDs; track paragraph break points
        sentences = []
        para_breaks = []  # last sentence ID of each paragraph (except final)
        id_counter = 1
        for pi, para_sents in enumerate(para_scan_results):
            for s in para_sents:
                s['id'] = id_counter
                id_counter += 1
            sentences.extend(para_sents)
            if pi < n_paras - 1 and para_sents:
                para_breaks.append(para_sents[-1]['id'])

        yield _sse({"type": "scan", "data": sentences, "para_breaks": para_breaks})

        # ── Phase 2: Light (single call) + Heavy (chunked) ──
        chunks = _build_chunks(sentences)
        n_chunks = len(chunks)
        yield _sse({"type": "progress", "phase": "rewrite",
                    "message": f"Rewriting — {REWRITE_MODEL} (light × 1, heavy × {n_chunks} chunks)..."})

        scan_json = json.dumps(sentences, ensure_ascii=False)
        light_user = (
            f"FULL TEXT:\n{text}\n\n"
            f"SENTENCE CLASSIFICATIONS:\n{scan_json}\n\n"
            "Provide light rewrites for all non-LOCKED sentences."
        )

        futures = {}
        with ThreadPoolExecutor(max_workers=1 + n_chunks) as pool:
            fut_light = pool.submit(_call_deepseek, api_key, REWRITE_MODEL,
                                    LIGHT_PROMPT, light_user, False)
            futures[fut_light] = ("light", -1)

            for i, chunk in enumerate(chunks):
                heavy_user = _build_heavy_user(chunk)
                fut = pool.submit(_call_deepseek, api_key, REWRITE_MODEL,
                                  HEAVY_PROMPT, heavy_user, HEAVY_THINKING)
                futures[fut] = ("heavy", i)

            heavy_done = 0
            for future in as_completed(futures):
                label, chunk_idx = futures[future]
                try:
                    result_text = future.result()
                    rewrites = _parse_json(result_text)
                    yield _sse({"type": label, "data": rewrites})
                    if label == "heavy":
                        heavy_done += 1
                        yield _sse({"type": "progress", "phase": "rewrite",
                                    "message": f"Heavy chunks: {heavy_done}/{n_chunks} done..."})
                except Exception as e:
                    yield _sse({"type": "error",
                                "message": f"{label}[chunk {chunk_idx}] failed: {str(e)}"})

        yield _sse({"type": "done"})

    return Response(generate(), content_type="text/event-stream")


# ---------------------------------------------------------------------------
# Chunking helpers
# ---------------------------------------------------------------------------

def _build_chunks(sentences):
    """Split non-LOCKED sentences into CHUNK_SIZE groups, each with preceding context."""
    rewritable = [s for s in sentences if s["status"] != "LOCKED"]
    chunks = []
    for i in range(0, len(rewritable), CHUNK_SIZE):
        context = rewritable[max(0, i - CONTEXT_SIZE):i]
        to_rewrite = rewritable[i:i + CHUNK_SIZE]
        chunks.append({"context": context, "to_rewrite": to_rewrite})
    return chunks


def _build_heavy_user(chunk):
    """Build the user message for a single heavy-rewrite chunk."""
    parts = []
    if chunk["context"]:
        ctx_lines = "\n".join(
            f"  [{s['id']}] {s['text']}" for s in chunk["context"]
        )
        parts.append(
            "PRECEDING SENTENCES (context only — STRICTLY exclude all these IDs from your output array. Do NOT rewrite them):\n" + ctx_lines
        )
    chunk_json = json.dumps(chunk["to_rewrite"], ensure_ascii=False)
    parts.append("SENTENCES TO REWRITE:\n" + chunk_json)
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# API helper
# ---------------------------------------------------------------------------

def _call_deepseek(api_key, model, system_prompt, user_prompt, thinking=False):
    """Synchronous call to DeepSeek chat completions."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
    }
    if thinking:
        payload["max_tokens"] = 16384
        payload["reasoning_effort"] = "high"
        payload["thinking"] = {"type": "enabled"}
    else:
        payload["max_tokens"] = 8192
        payload["thinking"] = {"type": "disabled"}   # must be explicit; default is enabled
        payload["temperature"] = 0.9

    resp = req.post(DEEPSEEK_URL, headers=headers, json=payload, timeout=240)
    if resp.status_code != 200:
        raise Exception(f"API {resp.status_code}: {resp.text[:500]}")
    return resp.json()["choices"][0]["message"]["content"]


def _parse_json(text):
    """Parse JSON from model response, stripping markdown fences if present."""
    text = text.strip()
    m = re.search(r'```(?:json)?\s*\n?(.*?)\n?\s*```', text, re.DOTALL)
    if m:
        text = m.group(1).strip()
    if not text.startswith('['):
        start = text.find('[')
        end = text.rfind(']')
        if start != -1 and end != -1:
            text = text[start:end + 1]
    return json.loads(text)


def _sse(data):
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("\n" + "=" * 55)
    print(f"  De-AIGC v3  |  Paragraph-aware + Dedup  [Heavy thinking={'ON' if HEAVY_THINKING else 'OFF'}]")
    print(f"  Scan  : {SCAN_MODEL}")
    print(f"  Rewrite: {REWRITE_MODEL}  (chunks of {CHUNK_SIZE} sentences)")
    print("  Open  http://localhost:5000  in your browser")
    print("=" * 55 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
