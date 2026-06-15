# alchemist-skills (Claude Code plugin)

A Claude Code plugin marketplace bundling two skills backed by CLIs that ship from this same repo:

| Skill | Backing CLI | Purpose |
|---|---|---|
| `paperignition` | `paperignition` (`packages/paperignition-cli`) | Search PaperIgnition for similar papers + read daily digest |
| `paddleocr-doc-parsing` | `paddleocr-parse` (`packages/paddleocr-parser`) | Parse PDFs/images to Markdown via Baidu PaddleOCR |

## Install

```bash
# 1. Install the plugin from this GitHub repo
claude plugin install <github-url-of-Alchemist>

# 2. Install the backing CLIs (so skills can shell out to them)
cd <path-to-Alchemist>
pipx install --editable packages/paperignition-cli
pipx install --editable packages/paddleocr-parser

# 3. Set credentials (choose the ones you use)
export PI_API_KEY=pi_live_...
export PI_BASE_URL=https://www.paperignition.com
export PADDLEOCR_API_URL=...
export PADDLEOCR_ACCESS_TOKEN=...
```

Verify the skills load by listing them in a Claude Code session running from this repo, or by invoking them via the Skill tool.
