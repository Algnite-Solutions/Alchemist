---
name: paperignition
description: Search and read the user's PaperIgnition research corpus. Use when Codex should find related papers with semantic or BM25 search, inspect paper metadata or OCR full text, brainstorm research ideas grounded in retrieved papers, or read PaperIgnition digest recommendations and personalized blog summaries.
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

## Search papers

Prefer semantic search for conceptual similarity:

```bash
paperignition --pretty search "graph neural networks for code optimization" --top-k 10
```

Use BM25 for exact terminology, method names, benchmarks, equations, or when semantic search is unavailable:

```bash
paperignition --pretty search-bm25 "reinforcement learning human feedback" --top-k 5
```

Report which retrieval method was used. If one method fails, do not silently present results from the other as equivalent.

## Inspect a paper

Fetch metadata before making claims about a paper:

```bash
paperignition --pretty metadata <doc_id>
```

Read indexed OCR text when the user needs details beyond the abstract:

```bash
paperignition full-text <doc_id>
```

Treat `full-text` as text-chunk evidence. Do not invent table values, figure details, or bibliography entries that the endpoint does not expose.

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
- Cite the returned `doc_id` for search, metadata, and full-text claims.
- Distinguish abstract/metadata evidence from OCR full-text evidence.
- Distinguish “not found in PaperIgnition” from “not present in the literature.”
- Keep API keys and authorization headers out of saved logs and final answers.

## Handle failures

| Exit code | Meaning | Action |
|---|---|---|
| 2 | Missing API key | Ask the user to set `PI_API_KEY` outside the transcript. |
| 3 | Unauthorized | Ask the user to revoke or recreate the key. |
| 4 | Rate limited | Respect `Retry-After` and retry once. |
| 5 | Server error | Retry once, then report the affected endpoint or retrieval method. |

If access fails, stop rather than fabricating corpus results.
