# paperignition-cli

Thin command-line client for the [PaperIgnition](https://www.paperignition.com) API. Searches papers (semantic + BM25), fetches metadata / OCR full text, and reads daily digest recommendations and personalized blog summaries.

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
| `search <query>` | Semantic vector search (supports `--since` / `--until`) |
| `search-bm25 <query>` | BM25 keyword search (supports `--since` / `--until`) |
| `metadata <doc_id>` | Paper metadata |
| `content <paper_id>` | LLM-generated blog summary |
| `full-text <doc_id>` | OCR full text from `text_chunks` |
| `digest-list <username>` | Today's recommended papers |
| `digest-blog <paper_id> <username>` | Personalized blog for a paper |

`--pretty` indents JSON output for display; default emits compact JSON to stdout.

### Date filtering

`search` and `search-bm25` accept `--since YYYY-MM-DD` and `--until YYYY-MM-DD` to scope results to papers published in a date window (based on the arxiv `published_date`). Either bound can be omitted.

```bash
# Papers published June 10–15, 2026
paperignition --pretty search "RLHF" --since 2026-06-10 --until 2026-06-15 --top-k 5

# Papers published from June 1 onwards (no upper bound)
paperignition --pretty search-bm25 "GRPO" --since 2026-06-01 --top-k 5
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Argument error / connection error |
| 2 | Missing API key |
| 3 | Unauthorized (401) |
| 4 | Rate limited (429) |
| 5 | Server error (5xx) |
