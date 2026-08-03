# paperignition-cli

Thin command-line client for the [PaperIgnition](https://www.paperignition.com) API. Lists papers by publication date, searches papers (semantic + BM25), fetches metadata / OCR full text, and reads daily digest recommendations and personalized blog summaries.

Runtime dependency: `httpx` only.

## Install

From this repo:

```bash
pipx install --editable packages/paperignition-cli
# or, inside a venv:
pip install -e packages/paperignition-cli
```

Verify:

```bash
paperignition --help
```

## Configure

Set environment variables (or pass `--api-key` / `--base-url` on each call):

```bash
export PI_API_KEY=pi_live_...
export PI_BASE_URL=https://www.paperignition.com
```

## Commands

| Command | Purpose |
|---|---|
| `daily-list <date>` | List papers published on a UTC date |
| `search <query>` | Semantic vector search, optionally bounded by publication date |
| `search-bm25 <query>` | BM25 keyword search, optionally bounded by publication date |
| `metadata <doc_id>` | Paper metadata |
| `content <paper_id>` | LLM-generated blog summary |
| `full-text <doc_id>` | OCR full text from `text_chunks` |
| `digest-list <username>` | Today's recommended papers |
| `digest-blog <paper_id> <username>` | Personalized blog for a paper |

`--pretty` indents JSON output for display; default emits compact JSON to stdout.

List one page from a publication day, or fetch its complete manifest:

```bash
paperignition --pretty daily-list 2026-07-20
paperignition --pretty daily-list 2026-07-20 --all
```

Without `--all`, continue with the returned opaque `next_cursor`:

```bash
paperignition --pretty daily-list 2026-07-20 --cursor '<next_cursor>'
```

Use date bounds to prevent future papers from leaking into a timeline experiment:

```bash
paperignition --pretty search "long-context memory" --as-of-date 2026-07-20
paperignition --pretty search-bm25 "claim evidence" \
  --from-date 2026-07-01 --to-date 2026-07-20
```

`daily-list` enumerates the date's complete ingested-paper population when all pages are fetched. Search remains relevance-ranked and limited by `--top-k`; a date filter does not make search exhaustive.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Argument error / connection error |
| 2 | Missing API key |
| 3 | Unauthorized (401) |
| 4 | Rate limited (429) |
| 5 | Server error (5xx) |
