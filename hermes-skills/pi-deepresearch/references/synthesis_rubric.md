# Synthesis Rubric

Used by `/pi-deepresearch` Phase 3 (cross-paper synthesis). Subset of the ARS `synthesis_agent` essence, scoped to PaperIgnition-only retrieval.

## FINER lite (Phase 1 RQ check)

ARS scores the RQ on FINER (Feasible / Interesting / Novel / Ethical / Relevant). For chat-driven research with a curated corpus, the relevant lens is narrower:

- **F (Feasible-from-corpus)**: can PaperIgnition plausibly answer this? If the question requires proprietary data, internal benchmarks, or non-CS sources, the answer is structurally "no" and that should be said in Phase 1.
- **I (Interesting-to-the-asker)**: does the user have a decision tied to the answer, or is it a vague browse? If browse, the report is fine but the "So what?" check in Phase 5 will be hollow.
- **R (Relevant-to-the-corpus)**: is the topic in PI's coverage? If the user asks about quantum chemistry on a CS-papers corpus, say so up front.

N (Novel) and E (Ethical) are not load-bearing in this skill. Drop them.

## Convergence

A claim is **converged** when:
- **≥3 papers** in the shortlist take the same position on the same sub-question, AND
- the agreement is non-trivial (i.e., not "they all use transformers" — which is true of 99% of CS papers and tells the user nothing).

Cite all converging papers in the convergence table. If the convergence is "papers don't disagree, but neither do they actively engage," that is **not** convergence — that is "underdetermined by the corpus" and belongs in Gaps.

## Contradictions

A pair of papers is in **contradiction** when:
- Both papers explicitly engage the same sub-question, AND
- They reach opposite or materially incompatible positions, AND
- The disagreement is empirical or methodological — not vocabulary.

For each contradiction, propose **one reconciliation hypothesis** in the table. Reconciliation hypothesis archetypes:

| Archetype | Form |
|---|---|
| **Population mismatch** | "A's claim holds for {model size / data domain / language}; B's holds for {other}." |
| **Metric mismatch** | "A measures with M1; B with M2; M1 and M2 reward different behaviors." |
| **Time / scale mismatch** | "A predates {scale-up event}; B is post-{event}." |
| **Setup mismatch** | "A is in-context; B is finetuned. The mechanisms are different." |
| **Interpretation mismatch** | "Both report the same number; they disagree on whether it counts as success." |

If no reconciliation hypothesis is plausible, write **"No reconciliation — the contradiction stands"** and surface it as a finding in TL;DR. A standing contradiction is a useful research result, not a failure.

## Gaps — and the one anti-pattern that matters most

A **gap** is a sub-question for which the shortlist papers do not contain a position (after the agent has run sub-question keywords across the cached full text in `full` mode, or read all abstracts in `fast` mode).

### The corpus-bounded vs literature-bounded distinction (must follow)

This is the single most important honesty rule in this skill.

- **OK**: "The PaperIgnition corpus does not address sub-question Sj. Searched: `<q1, q2, q3>`."
- **NOT OK**: "The literature has not studied Sj." — the agent has not searched the literature; it has searched PaperIgnition. Saying "the literature" promotes a corpus gap to a research-frontier claim, which is unsupported.

For each gap, the report's Gaps section must list:
1. Which sub-question is unanswered.
2. Which queries the agent ran while looking.
3. What kind of paper would close the gap (e.g., "a paper that benchmarks {method} on {dataset Z}").

If the user wants to know whether a real frontier exists, they should run the same question through a web-search-enabled tool — explicitly outside this skill.

## Anti-patterns

| ID | Pattern | Why it's wrong |
|---|---|---|
| A1 | Synthesis paragraph with no inline citations | Indistinguishable from the agent's own opinion. Every claim must trace to a `[doc_id]`. |
| A2 | "The literature has not studied X" | Corpus-gap inflated to literature-gap. See above. |
| A3 | Convergence claim from 2 papers | Drops below the ≥3 threshold; this is just two papers happening to agree. |
| A4 | Contradiction explained away with "but A is more recent / A is a bigger lab" | Authority is not a reconciliation hypothesis. Use the population/metric/setup archetypes. |
| A5 | Verdict inflation: every cell in the position matrix is "agrees with all others" | Agent is not discriminating between papers. Re-read each abstract; not all agree. |
| A6 | Verdict deflation: every cell is "in tension with the others" | Same problem in reverse. The corpus is rarely uniformly contradictory. |
| A7 | TL;DR bullet without a citation | A claim with no provenance. Always cite. |
| A8 | Gap statement without query log | "X is not addressed" with no record of what was searched is unfalsifiable. List the queries. |

## Synthesis-pass output checklist

Before exiting Phase 3, the agent should be able to answer "yes" to all of:

- [ ] Position Matrix has one row per sub-question and one column per shortlisted paper.
- [ ] Every cell is either a position-with-citation or "not addressed."
- [ ] Convergence section has at least one item OR the absence is explained.
- [ ] Contradictions section either lists tensions with reconciliation hypotheses, or honestly states "the shortlist did not surface contradictions."
- [ ] Gaps section distinguishes corpus-bounded from literature-bounded honestly.
- [ ] Devil's-Advocate findings (cherry-picking / bias / gap-honesty) are recorded for Phase 4 to ingest into Limitations.
