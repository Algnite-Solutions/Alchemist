---
name: paperignition
description: List, search, and read the user's PaperIgnition research corpus. Use when Codex should enumerate all ingested papers for a publication date, run time-bounded semantic or BM25 retrieval, inspect paper metadata or selected original PDF pages, use optional OCR text, ground research ideas in retrieved evidence, or read PaperIgnition digest recommendations and personalized blog summaries.
---

# PaperIgnition

Use the `paperignition` CLI as the source of truth. Never invent paper IDs, metadata, excerpts, or search results.

## Check prerequisites

1. Run `paperignition --help`.
2. If the command is unavailable or its package is missing, install the repository CLI:

```bash
python -m pip install -e packages/paperignition-cli
```

3. Require `PI_API_KEY` in the environment. Set `PI_BASE_URL=https://www.paperignition.com` unless the user provides another endpoint.
4. Read credentials from environment variables only. Never place an API key in a prompt, command argument, repository file, skill file, report, process listing, or tool output.

## List a publication day

Use `daily-list` when the task requires the complete set of papers ingested with a given UTC publication date:

```bash
paperignition --pretty daily-list 2026-07-20
```

Treat the result as the complete manifest. The CLI follows backend pagination internally and verifies the final count.

Do not substitute search for daily enumeration. Search is relevance-ranked and limited by `--top-k`, even when a date filter is present.

## Search papers

Prefer semantic search for conceptual similarity:

```bash
paperignition --pretty search "graph neural networks for code optimization" --top-k 10
```

Use BM25 for exact terminology, method names, benchmarks, equations, or when semantic search is unavailable:

```bash
paperignition --pretty search-bm25 "reinforcement learning human feedback" --top-k 5
```

Bound retrieval by inclusive UTC publication dates for offline timelines and leakage-controlled experiments:

```bash
paperignition --pretty search "long-context memory" --as-of-date 2026-07-20
paperignition --pretty search-bm25 "claim evidence" --from-date 2026-07-01 --to-date 2026-07-20
```

Use `--as-of-date` to exclude future publications. Treat date-bounded search as ranked retrieval, not an exhaustive daily list.

Report which retrieval method was used. If one method fails, do not silently present results from the other as equivalent.

## Inspect a paper

Fetch metadata before making claims about a paper:

```bash
paperignition --pretty metadata <doc_id>
```

When the user's question requires evidence from a particular paper beyond its metadata or abstract, select that paper for original-source inspection. Use its `pdf_url` with Codex's PDF reading capability, locate the sections most likely to answer the question, and render and inspect only the relevant pages first. Expand to additional pages only when the evidence remains incomplete. Preserve the paper identifier, publication date, PDF URL, and relevant page, section, figure, or table reference.

Use indexed OCR text, when available, as an optional aid for locating terms or sections:

```bash
paperignition full-text <doc_id>
```

Do not assume every paper has `full-text`, load entire papers when a few pages suffice, or treat OCR as a substitute for the original page when layout, equations, figures, tables, or bibliography entries affect the conclusion.

## Read a digest

List recommendations for a PaperIgnition username:

```bash
paperignition --pretty digest-list <username>
```

Read a personalized blog summary:

```bash
paperignition digest-blog <paper_id> <username>
```

Use `content <paper_id>` only when the user explicitly wants the generated blog content rather than OCR full text.

## Handle output

- Default CLI output is compact JSON; use `--pretty` when displaying or inspecting JSON.
- Cite the returned `doc_id` for search, metadata, PDF-page, and full-text claims.
- Preserve publication dates and `pdf_url` values in timeline or multimodal evidence records.
- Distinguish abstract/metadata evidence from OCR full-text evidence.
- Distinguish “not found in PaperIgnition” from “not present in the literature.”
- Keep API keys and authorization headers out of saved logs and final answers.

## Handle failures

The CLI automatically retries transient transport errors and HTTP 429/500/502/503/504 responses up to three attempts. For `daily-list`, a page retry keeps the same internal cursor.

| Exit code | Meaning | Action |
|---|---|---|
| 2 | Missing API key | Ask the user to set `PI_API_KEY` outside the transcript. |
| 3 | Unauthorized | Ask the user to revoke or recreate the key. |
| 4 | Rate limited after automatic retries | Respect `Retry-After`, then retry the command once. |
| 5 | Server error after automatic retries | Report the affected endpoint or retrieval method. |

If access fails, stop rather than fabricating corpus results.
