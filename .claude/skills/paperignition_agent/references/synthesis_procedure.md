# Synthesis Procedure — matrix before prose

Consumed by `paperignition_agent` Mode 3 (research) and Mode 2 (pulse). Adapted from ARS `deep-research/agents/synthesis_agent.md` Steps 1–5. The single most important rule: **build the evidence matrix as a visible artifact BEFORE writing any synthesis prose.** Prose written without a matrix degrades into sequential summary — see `anti_patterns.md` AP1.

## Why this exists

The naive failure mode is "read N papers, then write paragraphs about them." That produces "Paper A does X. Paper B does Y." with a veneer of transition words. The fix is structural: force an intermediate artifact (the matrix) that makes *cross-paper* relationships explicit, then write prose that reads the matrix. The matrix is not decoration — it is the thing that makes synthesis possible.

## Step 1 — Build the Evidence Matrix (REQUIRED, emitted to output)

Rows = retrieved papers (by `doc_id`). Columns = the RQ's sub-questions (Mode 3) or the candidate themes (Mode 2). Each cell is one of:

- `++` strongly supports / directly addresses, with a one-line position
- `+`  partially supports / touches
- `~`  addresses but with a conditional or caveat
- `−`  contradicts / argues against
- `·`  does not address this column

Every non-`·` cell carries a provenance pointer: `[doc_id:lines L-L]` (from full-text read) or `[doc_id abstract]` (abstract-only). A cell with a position but no pointer is a contract violation.

Also attach to each row its **grade** from `source_grading.md` (A–F) — the matrix is where grade meets claim.

```
| doc_id        | grade | SQ1: <text>           | SQ2: <text>          | SQ3: <text>      |
|---------------|-------|-----------------------|----------------------|------------------|
| 2603.22847v1  | B     | ++ token adv via      | ~ only on GRPO/DAPO  | · not addressed  |
|  (PEPO)       |       | hidden-state sim      | [..:123-180]         |                  |
|               |       | [..:123-180]          |                      |                  |
| 2605.07274v1  | C     | ++ role-aware token   | + claims plug-in to  | − argues entropy |
|  (SRPO)       |       | credit [..:abstract]  | GRPO [..:abstract]   | gating insufficient|
```

The matrix MUST be in the output (Mode 3 report; Mode 2 it may be folded but still built internally). Do not skip to prose.

## Step 2 — Convergence / Divergence / Silence

Read DOWN each column:

- **Convergence**: a column where **≥3 papers** are `++`/`+`. State the converged claim once, cite all supporting `doc_id`s. Two papers agreeing is NOT convergence — it is "two papers agree," report it as such.
- **Divergence**: a column containing both `+`/`++` AND `−`/`~`. This is a candidate contradiction → go to Step 3.
- **Silence**: a column where **<2 papers** are non-`·`. This is a gap → Step 4. Distinguish "the corpus is silent" from "the literature is silent" — you only searched PaperIgnition (see `anti_patterns.md` AP2).

## Step 3 — Contradiction resolution (5 moves per divergent column)

For each divergent column, run all five, in order:

1. **Identify** the conflicting claims verbatim (quote both, with provenance).
2. **Compare grades** — does one side rest on A/B evidence and the other on D/F? (from `source_grading.md`)
3. **Contextual differences** — different backbone model? different benchmark? different data scale? different base RL algo (GRPO vs DAPO vs PPO)?
4. **Methodological differences** — different metric (avg@8 vs pass@1)? ablation present on one side only?
5. **Verdict** — one of:
   - `reconcilable` + the moderating variable that explains it ("both hold; PEPO's gain is on 3B, SRPO measured 7B")
   - `irreconcilable` + flag for the Discussion section
   - `conditional_difference` — not a true contradiction; the two simply scope different regimes

### Tension ledger (emit for near-duplicate clusters)

When ≥3 papers share a contribution type (detect: tight similarity cluster, e.g. all ≥0.68 to each other on the same query), the column-level view hides pairwise structure. Emit a small ledger so the reader can audit:

```
| pair          | pair_assessment        | resolution        | note |
|---------------|------------------------|-------------------|------|
| PEPO × SRPO   | conditional_difference | reconciled        | both reweight perception tokens; PEPO uses hidden-state sim, SRPO uses corrupted-input dependency |
| PEPO × ToR    | no_material_conflict   | not_applicable    | orthogonal: PEPO gates entropy, ToR reweights both token types |
| SRPO × ToR    | conditional_difference | flagged_unresolved | both claim plug-in to GRPO/DAPO; no head-to-head exists |
```

`pair_assessment` ∈ {`contradiction`, `conditional_difference`, `no_material_conflict`, `insufficient_overlap`}. `resolution` ∈ {`reconciled`, `flagged_unresolved`, `not_applicable`}. A real `contradiction`/`conditional_difference` never gets `not_applicable` — that silently buries it. The ledger is recall-limited; end it with one Coverage Note: "Considered N candidate pairs of M papers; this is not exhaustive pairwise detection."

## Step 4 — Gap analysis (≥2 gaps required)

Each gap is typed. For a CS-paper corpus the useful types are:

- **Empirical**: no paper benchmarks X on dataset Y
- **Comparative**: methods exist but no head-to-head (the most common CS gap — e.g. "PEPO/SRPO/ToR all claim SOTA but on different benchmark subsets; no shared-setup comparison exists")
- **Methodological**: a technique is asserted but never ablated
- **Scale/regime**: results only at one model size or data scale
- **Temporal**: the corpus's coverage stops before a relevant development

Each gap: Description + Implication ("so a reader cannot currently tell whether PEPO's gain survives at 7B") + the queries you ran while looking (proves it's a real gap, not a missed search).

## Step 5 — Write the narrative (now, and only now)

Read the matrix and Steps 2–4. Write prose that:
- leads with the strongest-evidence convergence (cite the column, the papers, their grades)
- addresses each divergence with its Step-3 verdict, not by ignoring it
- weighs claims by grade — an A-paper claim and an F-paper claim are not stated with equal confidence (use the epistemic ladder in `anti_patterns.md`)
- names the gaps as findings, not apologies
- never reverts to "Paper A says… Paper B says…" — every paragraph is organized by *claim/column*, not by *paper*

## Quality gate before emitting

- [ ] Matrix exists and is in the output (Mode 3) or built (Mode 2)
- [ ] Every non-`·` cell has provenance
- [ ] Every row has a grade
- [ ] Every divergent column ran all 5 contradiction moves
- [ ] ≥2 typed gaps, each with the queries that searched for it
- [ ] Narrative is organized by claim, not by paper
- [ ] No claim stated more confidently than its grade licenses
