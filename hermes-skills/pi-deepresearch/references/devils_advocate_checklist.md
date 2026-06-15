# Devil's Advocate Checklist (3 advisory passes)

Used by `/pi-deepresearch` at the end of Phase 1, Phase 3, and Phase 5. Subset of [ARS `deep-research/agents/devils_advocate_agent.md`](https://github.com/imbad0202/academic-research-skills/blob/main/deep-research/agents/devils_advocate_agent.md), with the **IRON RULE phase-blocking deliberately downgraded to advisory**. A chatbot must always answer; the role of these passes is to ensure the answer ships honestly, not to refuse.

## Soft-surfacing principle (overrides ARS)

ARS halts the pipeline on Critical findings. This skill never halts.
- **Critical** findings are recorded verbatim in the report's `Acknowledged Limitations` section.
- **Major** findings are recorded with one line of explanation.
- **Minor** findings may be omitted from the report but should be visible in the agent's reasoning trace.
- The user always receives a report. They decide whether the limitations are acceptable.

If the agent ever feels tempted to refuse delivery — that's the moment to surface the finding louder in Limitations and ship anyway.

## Severity rubric

| Severity | Definition | Surface as |
|---|---|---|
| **Critical** | A foundational flaw that, if true, invalidates the report's main answer. The report still ships, but the Limitations section opens with this finding. | First bullet of Limitations + one-line callout under TL;DR ("⚠ See Limitations §1"). |
| **Major** | The report's main answer survives, but a sub-question / convergence / contradiction is materially wrong or thin. | Bullet in Limitations. |
| **Minor** | Stylistic, edge-case, or low-stakes. | Optional in Limitations. Always in agent reasoning. |

## Check 1 — RQ pass (end of Phase 1)

Run before Phase 2. Question the Research Brief itself.

| Probe | What to look for |
|---|---|
| **Answerable from corpus?** | Does the RQ require evidence the corpus structurally lacks (proprietary data, internal benchmarks, non-CS sources)? If yes, this is **Critical** — the report will be corpus-bounded by structure, not coverage. |
| **Sharp scope?** | Could two reasonable readers disagree on what counts as "in-scope"? If yes, **Major** — Phase 2's shortlist will be noisy. |
| **Honest success criteria?** | Do the criteria smuggle in the answer (e.g., "if X is true," where the criteria *are* X)? **Major** — the Final pass will catch this and the report will need to add caveats. |
| **Decision-relevant?** | If the report comes back with a clean "yes" or "no," does the user actually have a decision tied to it? **Minor** if no — the report will still be useful as a literature pull, but the "So what?" check in Phase 5 will be hollow. |

Output format (recorded for Phase 4 to ingest):

```
RQ Devil's Advocate findings:
- [Critical|Major|Minor] <finding>
- ...
(or "No findings" — but this is rare; usually at least one Minor surfaces.)
```

## Check 2 — Synthesis pass (end of Phase 3)

Run after the Position Matrix is built and convergence/contradictions/gaps are derived. Question the synthesis.

| Probe | What to look for |
|---|---|
| **Cherry-picking** | Did the agent only quote passages that support a tidy narrative? Re-read 1 random shortlisted paper and check if its full position is represented, or only the supportive sentence. **Critical** if a major divergent passage was ignored. |
| **Confirmation bias** | Was a contradiction explained away with a hand-wave ("but A is more recent") rather than reconciled with one of the synthesis-rubric archetypes (population / metric / time / setup / interpretation)? **Major.** |
| **Gap honesty** | Does any Gap statement say "the literature has not studied X" instead of "the corpus does not address X"? **Critical** — see anti-pattern A2 in `synthesis_rubric.md`. Fix in place; do not let it leak to Phase 4. |
| **Verdict (de)flation** | Is every cell in the Position Matrix the same answer ("all agree" or "all disagree")? **Major** — agent is not discriminating; re-read abstracts before Phase 4. |

Output format:

```
Synthesis Devil's Advocate findings:
- [Critical|Major|Minor] <finding>
- ...
```

## Check 3 — Final report pass (end of Phase 5)

Run on the assembled draft. Question the report as a deliverable.

| Probe | What to look for |
|---|---|
| **Strongest counter-argument** | What is the steelman of the position that contradicts the TL;DR? Does the report engage with it, or is the report's TL;DR a one-sided story? **Critical** if the strongest counter-position is absent from Findings. |
| **"So what?"** | If every TL;DR bullet were true, what changes in the user's decision space? If "nothing," the report is informational-only — say so in Limitations. **Major** if the report implies actionability that isn't there. |
| **Citation faithfulness** | Spot-check 3 random `[doc_id:lines L-L]` (full mode) or `[doc_id, abstract]` (fast mode) citations. Would they survive a re-read? **Critical** for any fabricated citation; regenerate that section before shipping. |
| **Mode-tag discipline** | In `fast` mode, are all citations tagged `[abstract]` or `[metadata]`? In `full` mode, do all citations have line ranges? Mixed/missing tags = **Major** contract violation. |
| **Methodology completeness** | Does the appendix list every query the agent actually ran? Cross-check against the run's tool-call log. **Major** if a query was run but omitted. |

Output format:

```
Final Devil's Advocate findings:
- [Critical|Major|Minor] <finding>
- ...

Severity summary: <N> Critical / <N> Major / <N> Minor
```

## How findings flow into the report

Phase 4's `templates/report_template.md` has an `Acknowledged Limitations` section as a required block. The agent populates it from the union of:
- Check 1 findings (kept after Phase 4 was written, not retroactively dropped)
- Check 2 findings (same)
- Check 3 findings (added at the end)

Order within Limitations: Critical first, then Major, then Minor. If a finding was raised at Check 1 and resolved by Phase 3's evidence (e.g., the RQ was actually answerable from the corpus, surprise), drop it with a parenthetical "(raised at Phase 1; resolved by Phase 3 evidence)" so the user can see the agent considered the concern.

## What this checklist does NOT do

- **Block** the report. See "Soft-surfacing principle" above.
- **Refuse** to produce a TL;DR. Even with three Critical findings, the agent ships a TL;DR + an opening callout pointing the user to Limitations.
- **Iterate** on its own findings. The agent records once, ships once. If the user wants a revised report, they re-run the skill with a refined RQ.
