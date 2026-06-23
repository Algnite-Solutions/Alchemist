# Source Grading — two axes, A–F, for arxiv CS preprints

Consumed by `paperignition_agent` Mode 3 (and optionally Mode 2). Adapted from ARS `deep-research/references/source_quality_hierarchy.md`. ARS's medical evidence pyramid (RCTs, meta-analyses, cohort studies) does **not** apply to arxiv CS preprints — almost everything in the PaperIgnition corpus is a preprint, so "is it peer-reviewed" is nearly useless as a discriminator. This rubric replaces the medical axis with a CS-empirical one.

The grade exists for ONE reason: to **weight claims in synthesis**. An A-paper's claim and an F-paper's claim must not be stated with equal confidence. The grade flows into the matrix (`synthesis_procedure.md` Step 1) and the epistemic ladder (`anti_patterns.md`).

## Two orthogonal axes

Grade each paper on two axes, then combine. Keep them separate — a paper can be rigorous-but-narrow or broad-but-shaky.

### Axis 1 — Empirical strength (design quality, field-neutral)

Score 0–5 from observable signals in the full text / metadata:

| Signal | + if present |
|---|---|
| Code released (repo link in abstract/paper) | +1 |
| Ablation study isolating the claimed contribution | +1 |
| Evaluated on ≥2 **standard** benchmarks (not a bespoke one only) | +1 |
| Fair baselines (same backbone, same data, same compute as the method) | +1 |
| Multiple model scales or seeds (not a single lucky run) | +1 |

A paper that releases code, ablates its contribution, uses MathVista/MathVerse/etc., compares against GRPO/DAPO on the same backbone, and reports 3B+7B → 5/5. A position paper with one number on a custom benchmark → 0–1.

### Axis 2 — Fitness for the specific claim

Does this paper actually support the claim you want to cite it for? A 5/5-empirical paper is grade-C *for a claim it only mentions in passing*. Score:

- **A-fit**: the claim is the paper's headline contribution, directly measured
- **B-fit**: the claim is a supporting result, measured
- **C-fit**: the claim appears in discussion/related-work, not measured here
- **D-fit**: the claim is only implied; you are extrapolating

## Combining into an overall grade

1. **Integrity floor**: if the claimed result lives ONLY in a table the OCR dropped (no prose number), or the paper has no method detail in full text (extraction incomplete), cap at **D** — you cannot verify it. Flag `[unverifiable: table-only]` or `[unverifiable: extraction-incomplete]`.
2. **Base**: map Axis-1 score → letter (5→A, 4→B, 3→C, 2→D, 0–1→F), then cap at the Axis-2 fitness letter (a B-empirical paper cited for a C-fit claim is C).
3. **Result** → usage rule:

| Grade | Use in synthesis |
|---|---|
| **A** | Primary evidence. State its claim directly. |
| **B** | Supporting evidence. State with mild hedge. |
| **C** | Use with explicit caveats ("X reports, though without ablation, that…"). |
| **D** | Use only if no better source; name the weakness inline. |
| **F** | Do not use as evidence; cite only to critique or to note existence. |

## Metadata-incompleteness handling (PaperIgnition-specific)

Live search returns uneven metadata — some papers have null `published_date`, `authors`, `pdf_path` (observed: CLIPO had all three null). When a field needed for grading is null:
- Do NOT score the missing signal as absent (null ≠ no-code; it means unknown).
- Mark the axis `[partial: <field> unknown]` and grade on what is present.
- Never make a temporal claim ("X predates Y") off a null `published_date` — flag it instead.

## Worked example (the RLVR cluster)

| doc_id | Axis-1 signals | A1 | A2 (for "token-level credit beats sequence-level") | Grade |
|---|---|---|---|---|
| PEPO 2603.22847v1 | code✓, ablation✓ (§4.3), MathVista/MathVerse/LogicVista✓, GRPO+DAPO baselines✓, 3B+2B✓ | 5 | A-fit (headline) | **A** |
| SRPO 2605.07274v1 | code?, ablation?, benchmarks in prose✓, baselines claimed, scale unclear; `pdf_path` null | 2 | A-fit (headline) | **D** (integrity floor: numbers table-only) |
| ToR 2603.25077v1 | plug-in claim, "consistent gains" but cells table-only, `pdf_path` null | 2 | B-fit | **D** |

This is exactly the differentiation a flat "all papers equal" synthesis loses: PEPO's claim should anchor the narrative; SRPO/ToR's identical-sounding claims are D-grade *here* because their numbers didn't survive OCR — so the report should say "PEPO demonstrates X with released code and ablations; SRPO and ToR report similar gains but their result tables are not in the indexed text, so the magnitude is unverified."
