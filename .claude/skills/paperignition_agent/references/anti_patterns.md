# Anti-Patterns & Epistemic Calibration

Consumed by all modes of `paperignition_agent`. Adapted from ARS `deep-research/agents/synthesis_agent.md` Anti-Patterns and `references/argumentation_reasoning_framework.md` epistemic ladder. Each anti-pattern is shown as **Bad → Good** because telling the model "don't summarize sequentially" without an exemplar does not work — it needs to see the transformation.

## AP1 — Sequential summarization (the #1 quality killer)

**Bad** (organized by paper):
> PEPO proposes perception-exploration policy optimization using hidden-state similarity. SRPO proposes structured role-aware optimization with self-distilled contrasts. ToR proposes token reweighting for perception and reasoning tokens. PRPO proposes perception-reinforced optimization with robust visual dependency.

This is four mini-abstracts in a trench coat. The reader learns nothing about how they relate.

**Good** (organized by claim/mechanism):
> Four 2026 papers converge on one diagnosis — sequence-level RLVR rewards under-credit the sparse perception tokens in multimodal CoT — but split on the *signal* used to find those tokens. PEPO derives a perception prior from hidden-state similarity [PEPO:123-180]; SRPO measures token dependency under *corrupted* visual input [SRPO:abstract]; ToR identifies critical tokens of both types and reweights jointly [ToR:abstract]. The disagreement is not whether to do token-level credit assignment (all four assume yes) but whether the perception signal should come from the model's internals (PEPO) or from input perturbation (SRPO/PRPO) — a testable split no paper has run head-to-head.

The Good version is organized by the *axis of disagreement*, cites at claim level, and ends on a gap. That is synthesis.

## AP2 — Corpus-silence mistaken for literature-silence

**Bad**: "No work has studied whether perception-token reweighting transfers to video LVLMs."

You searched PaperIgnition, not the literature. **Good**: "The PaperIgnition corpus contains no paper applying perception-token reweighting to video LVLMs (searched: `video LVLM token credit assignment`, `temporal perception reward RLVR`). This is a corpus gap; the broader literature may cover it."

## AP3 — Unresolved contradiction left dangling

**Bad**: "Some papers find entropy gating helps [PEPO] while others find it insufficient [SRPO]."

Stated and abandoned. **Good**: "PEPO reports entropy gating improves exploration [PEPO:123-180], while SRPO argues entropy alone is insufficient without role-awareness [SRPO:abstract]. These are reconcilable: PEPO *combines* entropy with a perception prior rather than using entropy alone, so SRPO's critique targets pure-entropy methods, not PEPO's gated variant. The two are closer than their framing suggests."

## AP4 — Verdict inflation / deflation

If every paper in your matrix is `++` on every column, or every pair is a "contradiction," you are not discriminating — you are pattern-matching on shared vocabulary. Re-read the abstracts. In a tight cluster, most pairs are `conditional_difference` or `no_material_conflict`, with at most one or two genuine contradictions. Uniform verdicts are a signal to re-grade.

## AP5 — Confidence not matched to evidence

A claim from an A-grade paper (code + ablation + standard benchmarks) and a claim from a D-grade paper (table-only, no ablation) must not be written with the same verb. Use the ladder below.

## Epistemic-status ladder (match the verb to the evidence)

| Status | When | Language to use |
|---|---|---|
| **Established** | ≥3 A/B papers converge, no credible contradiction | "X is the case", "studies establish" |
| **Supported** | 1–2 A/B papers, or several with minor caveats | "X appears to", "evidence indicates" |
| **Preliminary** | single paper, or C-grade evidence | "one paper reports", "preliminary results suggest" |
| **Speculative** | D-grade, table-only, or extrapolated | "it is claimed, though unverified, that" |
| **Contested** | A/B papers genuinely disagree | "papers disagree: X holds … while Y holds …" |

Overclaiming heuristic: if you wrote "X is the case" but only one C-grade paper supports it, downgrade the verb to "one paper reports X."

## AP6 — Citing a number that didn't survive OCR

The `full-text` endpoint drops result tables. If a paper's gain only exists in a table (`\tabref` with no prose number), you may NOT state the figure. **Bad**: "SRPO improves +4.2 points." **Good**: "SRPO reports improvements over GRPO, though the per-benchmark magnitudes live in tables not present in the indexed text [SRPO:abstract]." This is also why such papers hit the integrity floor in `source_grading.md`.

## The one-line test

Before emitting any synthesis paragraph, ask: *is this paragraph organized by a claim, or by a paper?* If by a paper, rewrite it. Synthesis is claim-first, always.
