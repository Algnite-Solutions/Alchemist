# <Title — derived from RQ>

> ⚠ Read **Acknowledged Limitations** before acting on TL;DR — Devil's-Advocate findings live there.

## Research question

<one-sentence RQ from Phase 1>

**Mode**: `<fast|full>` · **Shortlist**: <N> papers · **Run date**: <YYYY-MM-DD>

## TL;DR

- <claim 1> [<doc_id1>, <doc_id2>] [<provenance-tag>]
- <claim 2> [<doc_id3>] [<provenance-tag>]
- <claim 3> [<doc_id4>] [<provenance-tag>]
- (3–5 bullets total; every bullet cites at least one doc_id)

## Findings

### Sub-question 1 — <verbatim sub-question text from Phase 1 Research Brief>

<synthesis paragraph — 3–6 sentences. Inline citations: `[doc_id, abstract]` for fast mode; `[doc_id:lines L-L]` for full mode. Mixing in one paragraph is a contract violation.>

### Sub-question 2 — <...>

<...>

### Sub-question 3 — <...>

<...>

## Convergence

| Claim | Papers | Provenance |
|---|---|---|
| <converged claim 1> | `<doc_id_a>`, `<doc_id_b>`, `<doc_id_c>` | `[abstract]` or `[lines L-L]` |
| <converged claim 2> | ... | ... |

(≥3 papers per row. If no convergence: "The shortlist did not produce a converged claim. See Gaps.")

## Contradictions

| Claim A | Claim B | Reconciliation hypothesis | Provenance |
|---|---|---|---|
| <position from doc_X> | <opposite position from doc_Y> | <one of: population / metric / time / setup / interpretation mismatch — OR "no reconciliation, contradiction stands"> | `<doc_X:...>` vs `<doc_Y:...>` |

(If none: "The shortlist did not surface contradictions on the formulated sub-questions.")

## Gaps

- **Sub-question Sj is not addressed by the corpus.**
  - Searched: `<q1>`, `<q2>`, `<q3>`
  - What would close the gap: <a paper that benchmarks {method} on {dataset Z} / a paper that compares {A vs B} on {metric M} / etc.>
  - Note: this is a **corpus-bounded** gap — the literature outside PaperIgnition may address it; this skill cannot check.
- (one bullet per gap)

## Reading list (ranked)

1. **<title 1>** (`<doc_id>`) — read first because <one-line reason: foundational / most-cited convergence point / clearest reconciliation>.
2. **<title 2>** (`<doc_id>`) — <reason>.
3. ...

## Methodology appendix

**Mode**: `<fast|full>`
**Top-k per query**: <N>

### Queries run

| # | Query | Mode (semantic/BM25) | Hits | Kept (after dedup) |
|---|---|---|---|---|
| 1 | `<verbatim user phrasing>` | semantic | <N> | <N> |
| 2 | `<synonym swap>` | semantic | <N> | <N> |
| 3 | `<implied method/dataset>` | semantic | <N> | <N> |
| 4 | `<precise multi-word phrase>` | BM25 | <N> | <N> |

### Shortlist

- `<doc_id_1>` — <title>
- `<doc_id_2>` — <title>
- ...

### Dropped (with reason)

- `<doc_id_X>` — full-text 404 (no indexed chunks)
- `<doc_id_Y>` — off-topic on second-pass screening
- (or: "None.")

## Acknowledged Limitations

(Populated from Devil's Advocate Checks 1, 2, 3. See `references/devils_advocate_checklist.md`. Order: Critical first, then Major, then Minor.)

1. **[Critical] <finding from any check>** — <one line of why this matters for the TL;DR>.
2. **[Major] <finding>** — <one line>.
3. **[Minor] <finding>** — <one line>.

If at least one finding is Critical, the TL;DR's opening callout (`⚠ Read Acknowledged Limitations…` at the top of this report) is mandatory.

If no Devil's-Advocate findings surfaced across all three passes: write **"No Devil's-Advocate findings recorded. Re-run the checks before shipping — zero findings is rare and usually means the passes were skipped."** and re-run the passes. Do not ship a report claiming no limitations.
