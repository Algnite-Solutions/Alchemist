# paddleocr-parser

CLI for parsing PDFs and images (JPG, PNG, BMP, TIFF) via Baidu's PaddleOCR API. Extracts text, tables, formulas, and layout as Markdown. Supports 110+ languages.

Runtime dependencies: `requests`, `PyMuPDF`, `Pillow`.

## Install

From this repo:

```bash
pipx install --editable packages/paddleocr-parser
# or, inside a venv:
pip install -e packages/paddleocr-parser
```

Verify:

```bash
paddleocr-parse --help
```

## Configure

Set environment variables (or pass `--api-key` / `--base-url` on each call):

```bash
export PADDLEOCR_API_URL=https://...    # or BAIDU_OCR_URL
export PADDLEOCR_ACCESS_TOKEN=...       # or BAIDU_OCR_TOKEN
```

## Commands

```bash
paddleocr-parse /path/to/file.pdf                              # Markdown to stdout
paddleocr-parse /path/to/file.pdf --format json                # JSON envelope
paddleocr-parse /path/to/file.pdf --download-images            # Save images locally
paddleocr-parse /path/to/file.pdf --max-pages 10               # Limit pages
paddleocr-parse /path/to/file.pdf --output /tmp/result.md      # Save to file
```

## Output

- **Default** (`--format markdown`): Markdown to stdout. Images appear as URLs (temporary, may expire).
- **JSON** (`--format json`): Envelope `{ok, text, pages, images, error}`. Each page has `{page_num, markdown, images}`.
- **With `--download-images`**: Images saved to disk, Markdown URLs replaced with local paths.

## QPS limits

PaddleOCR free tier has rate limits. Avoid parallel requests — serialize calls when processing multiple files. The CLI retries with exponential backoff for transient 429/5xx errors.

## Smoke test

```bash
python -m paddleocr_parser.tests.smoke_test
# or
python packages/paddleocr-parser/tests/smoke_test.py
```
