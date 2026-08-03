# Alchemist

Agent skills and their backing CLIs for research workflows. The repository exposes a repo-level Codex skill and keeps the existing Claude Code plugin marketplace.

## Codex quickstart

```bash
# Install the backing CLIs
cd Alchemist
python -m pip install -e packages/paperignition-cli
python -m pip install -e packages/paddleocr-parser

# Configure credentials outside the repository
export PI_API_KEY=pi_live_...
export PI_BASE_URL=https://www.paperignition.com
export PADDLEOCR_API_URL=...
export PADDLEOCR_ACCESS_TOKEN=...

# Launch Codex from this repository, then invoke the skill
codex
# Prompt example: Use $paperignition to find papers related to long-context memory.
```

Codex discovers repository skills under `.agents/skills/` when launched from the repository or one of its subdirectories.

## Claude Code quickstart

```bash
# Install the plugin (registers both Claude Code skills)
claude plugin install <github-url-of-Alchemist>

# Install the same backing CLIs
python -m pip install -e packages/paperignition-cli
python -m pip install -e packages/paddleocr-parser
```

## What's inside

| Path | Description |
|---|---|
| `.agents/skills/paperignition/` | Codex-native PaperIgnition daily listing, search, reading, and digest skill |
| `.claude/skills/` | Claude Code skill definitions for PaperIgnition and PaddleOCR |
| `.claude-plugin/` | Claude Code plugin manifest and marketplace metadata |
| `packages/paperignition-cli/` | `paperignition` CLI for publication-day listing, semantic/BM25 search, metadata, OCR text, and digests |
| `packages/paddleocr-parser/` | `paddleocr-parse` CLI for PDF/image parsing via Baidu PaddleOCR |

## Skills

### Codex: paperignition

List all papers for a publication day, search PaperIgnition with time-bounded semantic or BM25 retrieval, inspect metadata, PDFs, and OCR full text, and read daily digests or personalized blog summaries. See [`.agents/skills/paperignition/SKILL.md`](.agents/skills/paperignition/SKILL.md).

### Claude Code: paperignition

Search PaperIgnition for related papers and read daily digests or personalized blog summaries. See [`.claude/skills/paperignition/SKILL.md`](.claude/skills/paperignition/SKILL.md).

### Claude Code: paddleocr-doc-parsing

Parse PDFs and images using PaddleOCR and return text, tables, formulas, and layout as Markdown. See [`.claude/skills/paddleocr-doc-parsing/SKILL.md`](.claude/skills/paddleocr-doc-parsing/SKILL.md).

## Development

Each `packages/*` directory is a Python package. Editable installs keep the binaries on `PATH` while using the checked-out source.

```bash
paperignition --help
paperignition --pretty daily-list 2026-07-20 --all
paperignition --pretty search "graph neural networks" --top-k 3
paddleocr-parse --help
paddleocr-parse packages/paddleocr-parser/tests/test_pdf.pdf --format json
```
