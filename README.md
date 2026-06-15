# Alchemist

A Claude Code plugin marketplace bundling skills + the backing CLIs that ship from this same repo. From a clean clone alone, a user can install the skills and their CLIs without reaching for any sibling repo.

## Quickstart

```bash
# 1. Install the plugin (registers both skills with Claude Code)
claude plugin install <github-url-of-Alchemist>

# 2. Install the backing CLIs
cd Alchemist
pipx install --editable packages/paperignition-cli
pipx install --editable packages/paddleocr-parser

# 3. Set credentials
export PI_API_KEY=pi_live_...
export PI_BASE_URL=https://www.paperignition.com
export PADDLEOCR_API_URL=...
export PADDLEOCR_ACCESS_TOKEN=...
```

## What's inside

| Path | Description |
|---|---|
| `.claude/skills/` | Claude Code skill definitions (`paperignition/`, `paddleocr-doc-parsing/`) — installed via the plugin |
| `.claude-plugin/` | Plugin manifest (`plugin.json`, `marketplace.json`) |
| `packages/paperignition-cli/` | `paperignition` CLI — httpx-only client for the PaperIgnition API |
| `packages/paddleocr-parser/` | `paddleocr-parse` CLI — PDF/image parsing via Baidu PaddleOCR |
| `hermes-skills/` | Portable [agentskills.io](https://agentskills.io)-compatible skill artifacts for the Hermes Agent runtime (installed separately) |
| `paddleocr-doc-parsing/` | (removed — superseded by `packages/paddleocr-parser/` + `.claude/skills/paddleocr-doc-parsing/`) |

## Skills

### paperignition

Search PaperIgnition for similar papers (semantic + BM25) and read the user's daily digest / personalized blog. Triggers when the user asks to find related papers, brainstorm research ideas, or summarize today's digest. See [`.claude/skills/paperignition/SKILL.md`](.claude/skills/paperignition/SKILL.md).

### paddleocr-doc-parsing

Parse PDFs and images (JPG, PNG, BMP, TIFF) using PaddleOCR. Extract text, tables, formulas, and layout as Markdown. See [`.claude/skills/paddleocr-doc-parsing/SKILL.md`](.claude/skills/paddleocr-doc-parsing/SKILL.md).

## Development

Each `packages/*` subdir is its own Python package with a `pyproject.toml`. Editable installs via `pipx install --editable packages/<name>` keep the binary on PATH while letting you edit source in place.

```bash
# Verify a CLI works end-to-end
paperignition --help
paperignition --pretty search "graph neural networks" --top-k 3
paddleocr-parse --help
paddleocr-parse packages/paddleocr-parser/tests/test_pdf.pdf --format json
```
