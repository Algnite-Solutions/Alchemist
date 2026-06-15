# hermes-skills

Portable [agentskills.io](https://agentskills.io/specification)-compatible skill artifacts for [Hermes Agent (Nous Research)](https://hermes-agent.nousresearch.com/), authored in this repo and intended to be installed into a separate Hermes runtime (no runtime code lives here).

## Skills in this directory

| Skill | Slash command | Purpose |
|---|---|---|
| `pi-deepresearch/` | `/pi-deepresearch` | ARS-style deep research over the PaperIgnition corpus (no web search). Question-in, cited markdown report-out. Two modes: `fast` (search + metadata) and `full` (adds paragraph-grounded full-text reading). |

## Install

Hermes loads skills from `~/.hermes/skills/` (default) or any directory listed in `skills.external_dirs` in `~/.hermes/config.yaml`.

**Option A — symlink (recommended for dogfood)**:
```bash
mkdir -p ~/.hermes/skills/research
ln -s "$(pwd)/pi-deepresearch" ~/.hermes/skills/research/pi-deepresearch
hermes skills list   # confirm pi-deepresearch shows up under category: research
```

**Option B — external_dirs**:
Add to `~/.hermes/config.yaml`:
```yaml
skills:
  external_dirs:
    - ~/Desktop/AIgnite-Solutions/Alchemist/hermes-skills
```

After install, set `PI_API_KEY` (and optionally `PI_BASE_URL`) per the skill's `required_environment_variables`. Hermes prompts at first use.

## Why these skills exist (lineage)

`pi-deepresearch` is a deliberate port of the [`imbad0202/academic-research-skills` (ARS) `deep-research` skill](https://github.com/imbad0202/academic-research-skills/tree/main/deep-research) into Hermes, with two structural changes:

1. **`web_search` → PaperIgnition CLI.** Web search is frequently blocked from China and the user's curated index is PaperIgnition anyway. This is the entire point of the port.
2. **IRON RULE phase blocking → soft surfacing.** ARS halts the pipeline on Critical Devil's-Advocate findings; in chat (Feishu) that translates to "the bot refuses to answer," which is wrong UX. Findings are surfaced verbatim in `Acknowledged Limitations`; delivery is never blocked. This matches the existing `pi-anchor` Claude Code skill in this repo.

Other ARS sub-agents are dropped or merged inline; see `pi-deepresearch/SKILL.md` for the ARS-lineage table.

## Sibling: `/pi-anchor` (Claude Code, separate)

`Alchemist/.claude/skills/paperignition-anchor/` is the Claude Code sibling — anchor-PDF input, contribution-tested comparison table. Same retrieval primitives (PaperIgnition CLI), different unit of work. The two skills are intentionally separate; some drift between their reference docs is acceptable for v0.1.0.
