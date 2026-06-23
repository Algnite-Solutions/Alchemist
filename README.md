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
| `.claude/commands/` | Slash commands — currently `/paperignition_agent` |
| `.claude/agents/` | Subagent definitions — currently `paperignition_agent` |
| `.claude-plugin/` | Plugin manifest (`plugin.json`, `marketplace.json`) |
| `packages/paperignition-cli/` | `paperignition` CLI — httpx-only client for the PaperIgnition API (supports `--since`/`--until` date filtering) |
| `packages/paddleocr-parser/` | `paddleocr-parse` CLI — PDF/image parsing via Baidu PaddleOCR |
| `hermes-skills/` | Portable [agentskills.io](https://agentskills.io)-compatible skill artifacts for the Hermes Agent runtime (installed separately) |

## Skills

### paperignition

Search PaperIgnition for similar papers (semantic + BM25) and read the user's daily digest / personalized blog. Triggers when the user asks to find related papers, brainstorm research ideas, or summarize today's digest. See [`.claude/skills/paperignition/SKILL.md`](.claude/skills/paperignition/SKILL.md).

### paddleocr-doc-parsing

Parse PDFs and images (JPG, PNG, BMP, TIFF) using PaddleOCR. Extract text, tables, formulas, and layout as Markdown. See [`.claude/skills/paddleocr-doc-parsing/SKILL.md`](.claude/skills/paddleocr-doc-parsing/SKILL.md).

## `/paperignition_agent` — interview / pulse / research

A three-mode agent that replaces the PaperIgnition *website* pipeline end-to-end. The website pipeline is single-pass and lossy (orchestrator retrieve+rerank → top-N → one-shot Gemini blog per paper). The agent runs its own **multi-facet retrieve** against the raw arxiv corpus, reads full OCR text, and reasons across papers itself. It never touches the orchestrator's recommendation/blog endpoints.

| Invocation | Mode | What it does |
|---|---|---|
| `/paperignition_agent --interview` | interview | 5–7 Socratic questions to capture your research arc → writes `profile.local.md` → auto-chains into a full-corpus research pass to bootstrap → sets the pulse cursor to today |
| `/paperignition_agent` | pulse (default) | Incremental catch-up from `state.last_read_date` to today. Multi-facet retrieve → full-text deep read → thematic synthesis (3–5 themes, ~8–12 papers). Advances the cursor |
| `/paperignition_agent --research "<question>"` | research | One-shot deep dive over the whole corpus, query-driven. ARS-style pipeline (RQ → multi-facet retrieve → verify → synthesize → devil's advocate → APA-lite report, 1500–3000 words) |
| `/paperignition_agent 2026-06-15` | pulse | Pulse ending on the supplied date instead of today |

**Runtime files** (gitignored, per-user):
- `.claude/skills/paperignition_agent/profile.local.md` — research arc + facet queries, captured during interview
- `.claude/skills/paperignition_agent/state.local.json` — `{last_read_date: "YYYY-MM-DD"}` cursor, advanced by pulse

**First-time use**: run `/paperignition_agent --interview` once. Subsequent daily runs use `/paperignition_agent` (pulse). Use `/paperignition_agent --research "..."` for ad-hoc deep questions over the whole corpus.

See [`.claude/agents/paperignition_agent.md`](.claude/agents/paperignition_agent.md) for the full agent spec.

## Development

Each `packages/*` subdir is its own Python package with a `pyproject.toml`. Editable installs via `pipx install --editable packages/<name>` keep the binary on PATH while letting you edit source in place.

```bash
# Verify a CLI works end-to-end
paperignition --help
paperignition --pretty search "graph neural networks" --top-k 3
paddleocr-parse --help
paddleocr-parse packages/paddleocr-parser/tests/test_pdf.pdf --format json
```
