---
name: paddleocr-doc-parsing
version: 1.0.0
description: Parse PDFs and images (JPG, PNG, BMP, TIFF) using PaddleOCR. Extract text, tables, formulas, and layout as Markdown. Supports 110+ languages. Triggers on OCR, document parsing, PDF to markdown, table extraction, scanned document, or layout analysis requests.
---

# PaddleOCR Document Parsing

Parse PDF and image files using Baidu's PaddleOCR API. Outputs structured Markdown preserving document layout, tables, and formulas.

## Prerequisites

1. **Environment variables** — set one of each pair:
   - `PADDLEOCR_API_URL` or `BAIDU_OCR_URL` — API endpoint URL
   - `PADDLEOCR_ACCESS_TOKEN` or `BAIDU_OCR_TOKEN` — API access token
2. **Python packages** — `requests`, `PyMuPDF` (already in project deps)

## QPS Limits

PaddleOCR free tier has rate limits. Avoid parallel requests — serialize calls when processing multiple files. The script includes retry with exponential backoff for transient errors.

## Commands

### Parse a document

```bash
python3 scripts/parse_document.py /path/to/file.pdf
python3 scripts/parse_document.py /path/to/invoice.jpg
```

### Parse with image download

Downloads embedded images and replaces temporary URLs with local paths in the Markdown output:

```bash
python3 scripts/parse_document.py /path/to/file.pdf --download-images --image-dir /tmp/output
```

### JSON output

```bash
python3 scripts/parse_document.py /path/to/file.pdf --format json
```

### Limit pages (only when needed)

```bash
python3 scripts/parse_document.py /path/to/file.pdf --max-pages 10
```

**Note**: No page limit by default. Only use `--max-pages` for oversized documents. A stderr warning is printed when pages are trimmed.

### Save to file

```bash
python3 scripts/parse_document.py /path/to/file.pdf --output /tmp/result.md
```

### Verify setup

```bash
python3 scripts/smoke_test.py
```

## Output

- **Default** (`--format markdown`): Markdown to stdout. Images appear as URLs (temporary, may expire).
- **JSON** (`--format json`): Envelope `{ok, text, pages, images, error}`. Each page has `{page_num, markdown, images}`.
- **With `--download-images`**: Images saved to disk, Markdown URLs replaced with local paths.

## Supported Formats

| Format | Extensions |
|--------|-----------|
| PDF | `.pdf` |
| JPEG | `.jpg`, `.jpeg` |
| PNG | `.png` |
| BMP | `.bmp` |
| TIFF | `.tiff`, `.tif` |

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Missing env vars | Exit 1 with clear message |
| 429 rate limited | Retry after `Retry-After` header |
| 5xx server error | Retry with exponential backoff + jitter (3 attempts) |
| 4xx client error | Fail immediately, no retry |
| PDF too large | Auto-compress via PyMuPDF + Pillow fallback |
