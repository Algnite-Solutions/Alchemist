---
description: PaperIgnition agent — interview bootstraps your research arc; pulse catches you up thematically; research deep-dives a question over the whole corpus
model: opus
argument-hint: "[--interview | --research [query] | YYYY-MM-DD]"
---

Dispatch to the `paperignition_agent` subagent. Pass `$ARGUMENTS` through unchanged; the agent parses the flag shape:

- `--interview` → Mode 1 (Socratic capture of research arc + auto-chained full-corpus research pass to bootstrap)
- `--research [query]` → Mode 3 (one-shot deep dive over the whole corpus, query-driven)
- bare `YYYY-MM-DD` → Mode 2 (pulse ending on that date instead of today)
- no args → Mode 2 (pulse ending today UTC)

The agent is a full alternative to the PaperIgnition *website* pipeline — it runs its own multi-facet retrieve against the raw arxiv corpus via `paperignition search --since ... --until ...`, reads full OCR text via `paperignition full-text`, and reasons across papers itself. It never touches the orchestrator's recommendation/blog endpoints (`digest-list`, `digest-blog`, `/api/digests/recommendations/*`).

Prerequisites: `paperignition` CLI on PATH (already installed via `pipx install --editable packages/paperignition-cli`); `PI_API_KEY` and `PI_BASE_URL` env vars set.
