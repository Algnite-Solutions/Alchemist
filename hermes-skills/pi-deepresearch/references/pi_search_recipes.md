# PaperIgnition Search Recipes

Used by `/pi-deepresearch` Phase 2 (corpus sweep) and Phase 3 (cross-paper synthesis). Adapted from the anchor-driven recipes in `Alchemist/.claude/skills/paperignition-anchor/references/retrieval_recipe.md` for question-driven retrieval.

## Phase 2 — Query expansion

The goal is to produce **3–5 distinct seed queries** that hit the same RQ from different angles, so that the union by `doc_id` covers the corpus's relevant subset without being one query's idiosyncratic recall.

### The four query archetypes (use 3–5 of them)

| Archetype | Pattern | When to use |
|---|---|---|
| **Verbatim** | The user's own words, lightly cleaned | Always — establishes baseline recall. |
| **Synonym** | Swap domain terms for their canonical synonyms (e.g., "self-rewarding" ↔ "self-feedback" ↔ "online preference learning") | Always — catches papers that use different vocabulary. |
| **Method-or-dataset** | Name the implied method or dataset that papers in this area would mention (e.g., "GRPO", "DPO", "PPO", "MathVista", "GSM8K") | When the RQ implies a specific technical lineage. |
| **BM25-precise** | A multi-word exact phrase via `paperignition search-bm25` | When the user named a precise term that semantic search would soften (e.g., a specific equation name, a compound benchmark name). |

### Concrete recipe

```bash
# Always run these:
paperignition --pretty search "<verbatim user phrasing>" --top-k 8
paperignition --pretty search "<one-synonym swap>" --top-k 8

# Run when applicable:
paperignition --pretty search "<RQ + implicit method or dataset>" --top-k 8
paperignition --pretty search-bm25 "<precise multi-word phrase>" --top-k 8
```

### Synonym tables — common CS-research swaps

These are starting points; the agent should adapt to the RQ's specific subdomain.

| Concept | Synonyms / siblings |
|---|---|
| RLHF | DPO, PPO, GRPO, RLAIF, online preference learning, preference optimization |
| Test-time compute | inference-time scaling, slow thinking, deliberate reasoning, self-reflection, tree-of-thought |
| VLM | vision-language model, multimodal LLM, MLLM, image-text model |
| Long-context | extended context, context extension, position interpolation, ALiBi, RoPE scaling |
| Agentic | agent, tool-use, function calling, ReAct, planner-executor |
| Distillation | KD, knowledge distillation, teacher-student, soft-label training |
| RAG | retrieval-augmented generation, retrieve-then-read, in-context retrieval |

### Anti-patterns (do not do these in Phase 2)

- **One query and ship**: a single seed query is recall-poor; agent must run ≥3.
- **Five near-duplicate queries**: "transformer", "Transformer", "transformer model", "transformer architecture", "transformer networks" — these collapse to one effective query. Pick distinct angles.
- **Drifting from the RQ**: a query so loose it returns papers not on-topic ("attention" when the RQ is about RLHF). Coverage is good; drift is noise.
- **No BM25 when a precise term was named**: if the user typed `"chain-of-thought"` in quotes or named a benchmark like `MathVista`, run BM25 — semantic search may dilute the exact-phrase match.

## Phase 3 — Reading recipes (full mode only)

In `full` mode, every shortlisted paper has its full text cached at `/tmp/pi-deepresearch-cache/<doc_id>.md`. Use Hermes's terminal sandbox + builtins (`Grep`, `Read`/`head`/`tail`) to extract paragraph-level positions on each sub-question.

### Standard navigation pattern

```bash
# 1. Recover a working table-of-contents from section headings
grep -nE "^[0-9]+(\.[0-9]+)?[[:space:]]" /tmp/pi-deepresearch-cache/<doc_id>.md

# 2. Search for sub-question keywords across the cache
grep -nE "(synonym1|synonym2|synonym3)" /tmp/pi-deepresearch-cache/*.md

# 3. At each hit, read context (5 lines before, 15 lines window)
# (use Hermes Read with offset = hit_line - 5, limit = 20)
```

### Per-sub-question retrieval pattern

For each sub-question Sj:

1. Derive 2–3 keyword variants of Sj (the same archetype palette used in Phase 2).
2. `grep -nE "(kw1|kw2|kw3)" /tmp/pi-deepresearch-cache/*.md` to find candidate passages across the whole shortlist.
3. For each `<doc_id>:<line>` hit, `Read offset=<line-5> limit=20` to confirm context.
4. Extract one position sentence per (paper, sub-question), or "not addressed" if context disqualifies.
5. Citation format: `[<doc_id>:lines <L>-<L+n>]` — line range must wrap the supporting passage, not just the keyword line.

### Known limits of the cached markdown (lift from `paperignition` skill)

- **No tables**: `paperignition full-text` returns concatenated `text_chunks` only. Hyperparameter tables and result tables live in a separate, unexposed `table_chunks`. Claims that need table values are `[abstract]` at best, or surfaced as a Gap.
- **No bibliography**: the References section is dropped. In-text `[N]` citations remain; resolve by `paperignition --pretty search "<surrounding sentence>"` if needed for the Reading list.
- **No chunk markers**: provenance is line ranges in the cached file, not chunk IDs. The cache file is the ground truth — re-running the agent later may yield different line numbers if `text_chunks` reordering ever ships.

### Anti-patterns (do not do these in Phase 3)

- **Citing a one-line keyword hit**: a grep hit's line by itself usually doesn't show the claim — it shows the keyword. Always Read a window.
- **Inventing line ranges**: every `[doc_id:lines L-L]` must come from a real hit + Read. The verification step re-checks 3 random citations; one fabrication poisons the report.
- **Mixing fast and full provenance**: a single sentence with `[doc_id:lines L-L]` next to another `[doc_id, abstract]` in the same paragraph is a contract violation. The mode is per-run, not per-citation.
