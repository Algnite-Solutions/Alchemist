---
name: pi-deepresearch
description: PaperIgnition-only deep research over the user's curated CS-paper corpus. Takes an open question in chat, formulates a tight RQ, sweeps PaperIgnition (semantic + BM25), synthesizes across papers (convergence / contradiction / gap), runs three advisory Devil's-Advocate passes, and ships a cited markdown report. No web search. Two modes — `fast` (search + metadata, abstract-level citations) and `full` (adds paragraph-grounded `paperignition full-text` reading with `[doc_id:lines L-L]` provenance).
version: 0.1.0
metadata:
  hermes:
    tags: [research, literature, paperignition, deep-research]
    category: research
    requires_toolsets: [terminal]
    config:
      - key: paperignition.api_key
        description: "PaperIgnition API key (passed to CLI as PI_API_KEY)"
        prompt: "Enter your PI_API_KEY"
      - key: paperignition.base_url
        description: "PaperIgnition base URL"
        default: "https://www.paperignition.com"
required_environment_variables:
  - name: PI_API_KEY
    prompt: PaperIgnition API key
    help: Get one from https://www.paperignition.com/settings/api-keys
    required_for: corpus retrieval
  - name: PI_BASE_URL
    prompt: PaperIgnition base URL (optional)
    help: Defaults to https://www.paperignition.com if unset
    required_for: full functionality
---

# Deep Research over PaperIgnition

ARS-style 5-phase deep research pipeline, with `web_search` replaced by the PaperIgnition CLI. The PaperIgnition corpus is the only index. Devil's-Advocate findings surface as soft caveats in the report — they NEVER block delivery.

## When to Use

Trigger this skill when:
- The user asks an open research question and expects a synthesized, cited answer (not a single-paper summary).
- The user wants a "literature pull" / "what does the corpus say about X" / "cross-paper synthesis" of a topic.
- The user wants the answer **grounded in their own PaperIgnition corpus**, not a generic web answer.

Do NOT trigger for:
- Single-paper Q&A — use a paper-specific reader.
- Anchor-PDF synthesis (user supplies one PDF + wants a comparison table) — that's `/pi-anchor` in the Claude Code companion repo.
- Tasks needing live web data (news, recent non-paper sources) — this skill cannot reach the web by design.

### Inputs

- **Question**: free-form natural language (rest of the slash-command line).
- **`--mode fast|full`** (default `fast`).
  - `fast`: `paperignition search` + `paperignition metadata` only. Citations tagged `[abstract]` or `[metadata]`. ~30s end-to-end on a typical shortlist.
  - `full`: additionally caches `paperignition full-text` for every shortlisted paper and grounds claims at `[doc_id:lines L-L]`. Slower; higher token cost; survives a citation re-check.
- **`--top-k N`** (default 8): per-query result count.

### Mode is sticky

Switching from `fast` to `full` mid-pipeline requires returning to Phase 2 — the agent does not retrofit grounding. If the user asks "now do this in full mode," start over from Phase 2 with the existing shortlist.

## Procedure

### Phase 0 — Connectivity probe

```bash
paperignition --pretty search "transformer" --top-k 1
```

| CLI exit | Meaning | Agent response |
|---|---|---|
| 0 | OK | Proceed to Phase 1. |
| 2 | Missing API key | Stop. Tell user to set `PI_API_KEY` (Hermes will have prompted; if not, surface the env var). |
| 3 | 401 unauthorized | Stop. "API key invalid; regenerate at https://www.paperignition.com/settings/api-keys." |
| 4 | 429 rate limit | Wait `Retry-After`, retry once, then proceed. |
| 5 | 5xx server | Retry once after 2s. If still failing, stop with "PaperIgnition backend unreachable at `${PI_BASE_URL}`." |

Never silently swallow Phase 0 failures. The whole point of this skill is corpus access; if access is broken, say so before pretending to research.

### Phase 1 — Research-question formulation

Take the user's free-form input. Produce a **Research Brief** with exactly four parts:

1. **RQ** — one declarative sentence the corpus could answer.
2. **Sub-questions** — 2–3 bullets that decompose the RQ into testable pieces.
3. **Scope boundaries** — explicit "in-scope" and "out-of-scope" lines. (FINER-style scoping; see `references/synthesis_rubric.md` § "FINER lite".)
4. **Success criteria** — what evidence pattern would make the answer "yes," "no," or "it depends, conditional on Z."

Then run the **RQ Devil's Advocate pass** (advisory only — see `references/devils_advocate_checklist.md` § "Check 1"):
- Is the RQ specific enough to be answerable from PaperIgnition, or does it implicitly require evidence the corpus structurally lacks (proprietary data, internal benchmarks, non-CS sources)?
- Is the scope sharp enough that retrieval can converge?
- Do the success criteria smuggle in a preferred answer?

Surface the brief and any advisory findings inline. Proceed to Phase 2 unless the user explicitly says "fix the RQ first."

### Phase 2 — Corpus sweep (mode-dependent retrieval)

Generate **3–5 distinct seed queries** following the patterns in `references/pi_search_recipes.md`:
- One verbatim from the user's wording
- One swapping in domain synonyms
- One naming a method or dataset that the RQ implies
- (optional) One BM25 query for any precise term named by the user

For each query:
```bash
paperignition --pretty search "<seed>" --top-k <top-k>
# and where applicable:
paperignition --pretty search-bm25 "<exact-phrase>" --top-k <top-k>
```

Dedup the union by `doc_id`. Surface the candidate list (one row per `doc_id`: title + first sentence of abstract + score) and **wait for the user to confirm the shortlist**. Do not silently shrink — if the union has 30 papers, show all 30 briefly and ask which to include.

Once the shortlist is confirmed, cache per mode:

```bash
mkdir -p /tmp/pi-deepresearch-cache

# fast mode (always run this)
paperignition --pretty metadata <doc_id> > /tmp/pi-deepresearch-cache/<doc_id>.meta.json

# full mode (additionally)
paperignition full-text <doc_id> > /tmp/pi-deepresearch-cache/<doc_id>.md
```

Failure handling for `full-text`:
- 404 → drop that `doc_id` with a one-line note ("no indexed chunks; either not in corpus or extraction incomplete"). Do not abort the whole run.
- 5xx → retry once. If still failing, drop with a different note ("backend transient error during full-text fetch").

Maintain a running **methodology log** for the appendix:
```
{
  "queries": [
    {"q": "<verbatim>", "mode": "semantic", "hits": 8, "kept": 5},
    {"q": "<synonym>",  "mode": "semantic", "hits": 8, "kept": 3},
    ...
  ],
  "shortlist": [<doc_id>, ...],
  "dropped": [{"doc_id": "...", "reason": "..."}, ...]
}
```

### Phase 3 — Cross-paper synthesis

For each shortlisted paper, extract a paragraph-level **position relative to each sub-question**:
- **fast mode**: position is derived from title + abstract + metadata. Tag every claim `[abstract]` or `[metadata]`.
- **full mode**: use `Grep -n` and `Read` (offset/limit) over `/tmp/pi-deepresearch-cache/<doc_id>.md`. See `references/pi_search_recipes.md` § "Reading recipes". Cite `[doc_id:lines L-L]`.

Build a **Position Matrix**:
- Rows: sub-questions
- Columns: shortlisted papers (one column per `doc_id`)
- Cells: one-line position with provenance, or "not addressed" if the paper does not engage the sub-question.

From the matrix, derive three artifacts (rules from `references/synthesis_rubric.md`):
- **Convergence**: claims where ≥3 papers agree. Cite all.
- **Contradictions**: claims where ≥2 papers disagree, plus a one-line **reconciliation hypothesis** (different population? different metric? different scale? different time period?).
- **Gaps**: sub-questions the corpus does not address. Distinguish honestly between "unaddressed in the corpus" (corpus-bounded gap) and "unaddressed in the literature" (which this skill cannot claim — see anti-pattern in `references/synthesis_rubric.md`).

Then run the **Synthesis Devil's Advocate pass** (advisory — see `references/devils_advocate_checklist.md` § "Check 2"):
- Cherry-picking: did we only quote passages that support a tidy story?
- Confirmation bias: was a contradiction explained away rather than reconciled?
- Gap-honesty: is "gap" being confused with "absent from PaperIgnition"?

Record findings; do not block. They will appear in the report's "Acknowledged Limitations."

### Phase 4 — Report composition

Fill the skeleton at `templates/report_template.md`. Required sections in this order:

1. **Title** (derived from RQ)
2. **Research question** (one-sentence RQ from Phase 1)
3. **TL;DR** (3–5 cited bullets)
4. **Findings** (one subsection per sub-question, paragraph synthesis with inline citations)
5. **Convergence** (table — claim, papers, provenance)
6. **Contradictions** (table — claim A, claim B, reconciliation hypothesis, provenance)
7. **Gaps** (one bullet per gap; for each, list the queries that searched for it and what the corpus would need to close the gap)
8. **Reading list** (ranked, with one-line "why read this first")
9. **Methodology appendix** (mode, queries run with hit counts, shortlist, dropped doc_ids with reasons)
10. **Acknowledged Limitations** (Devil's Advocate findings from Phases 1, 3, and 5)

### Phase 5 — Adversarial pass on the report

Before shipping, run the **Final Devil's Advocate pass** (advisory — see `references/devils_advocate_checklist.md` § "Check 3"):

- **Strongest counter-argument**: steelman the position that contradicts the TL;DR. Does the report engage with it, or talk past it?
- **"So what?" check**: if every TL;DR bullet were true, does the user's decision space change? If not, the report has no decision-relevance and Limitations should say so.
- **Citation re-check**: every `[doc_id:lines L-L]` must be reproducible by re-running the same `Read` against the cache; every `fast`-mode citation must be tagged `[abstract]` or `[metadata]`; no claim is unmarked.

Append findings to **Acknowledged Limitations** and ship the report. Critical issues are **never** hard blocks — they are surfaced verbatim.

For long reports on chat platforms that truncate inline messages (Telegram, WhatsApp), use Hermes's `[[as_document]]` directive at the top of the response to force document-style delivery.

## Pitfalls

Failure modes the agent must recognize and recover from honestly:

- **Empty corpus return** — Phase 2's union has zero papers. Do NOT fall back to web search (forbidden by design). Report it as: "No papers in PaperIgnition matched any of the seed queries `<q1, q2, ...>`. Either the corpus does not cover this topic, or the queries need rephrasing." Surface the queries tried verbatim.
- **Single-paper return** — only 1 unique `doc_id` survives. Report honestly that synthesis is impossible with one source; produce a single-paper summary instead, marked as such.
- **`full-text` 404 on most of shortlist** — many papers have no indexed chunks. In `full` mode, drop them with notes; if >50% of the shortlist drops, surface this as a *Limitations* item ("`full` mode degraded toward `fast` mode for these papers").
- **Tables-only evidence** — claims that depend on hyperparameter or result tables: the `paperignition full-text` endpoint omits tables. Mark these claims `[abstract]` and call out the gap; do NOT fabricate values from prose if the prose only says "see Table 3."
- **Gap inflation** — claiming "the literature has not studied X" when the agent actually only checked PaperIgnition. Always say "the corpus does not address X." See `references/synthesis_rubric.md` anti-pattern A2.
- **Verdict inflation/deflation in synthesis** — every paper marked "agrees with the others" or every paper marked "in tension" is a sign the agent is not discriminating. Re-read the convergence threshold (≥3 papers) and contradiction definition.
- **Mid-run mode swap** — user says "actually do this in full mode" after Phase 3. Do not retrofit grounding onto an existing report; restart from Phase 2 with the same shortlist and produce a fresh report.
- **Phase 0 silent failure** — if the connectivity probe was skipped (e.g., agent began retrieving directly), the first failed `paperignition` call will look like a query-specific issue when it is actually an API-key issue. Always run Phase 0 first.
- **Citation drift** — agent paraphrases a paper, then cites a `doc_id` that the search log doesn't actually contain. Every `[doc_id]` in the report must be reachable from the methodology appendix's logged queries.

## Verification

How to confirm a run is grounded and not hallucinated:

1. **Methodology appendix is concrete** — every query string the agent reports is one that could be re-run on the CLI and would return the cited papers. Spot-check 1 query.
2. **Citations are reproducible** —
   - For `fast` mode: pick 3 random `[doc_id]` mentions and run `paperignition --pretty metadata <doc_id>`. The title/abstract must support the claim.
   - For `full` mode: pick 3 random `[doc_id:lines L-L]` mentions and run `Read /tmp/pi-deepresearch-cache/<doc_id>.md` with `offset=L` `limit=10`. The cited passage must support the claim.
3. **No untagged claims in `fast` mode** — any uncited or untagged sentence in the Findings section is a contract violation; the report should be regenerated with explicit `[abstract]` / `[metadata]` markers.
4. **No web access** — the run's tool log should contain no `web_search` / `web_fetch` / `curl` calls except to PaperIgnition hosts.
5. **Soft-surfacing intact** — if the report has zero Devil's-Advocate findings across three checkpoints, the agent likely skipped the passes. There should almost always be at least one finding worth recording (even if minor).
6. **Mode promise honored** — `fast` mode produced no `paperignition full-text` calls; `full` mode produced one per non-dropped shortlist entry.
