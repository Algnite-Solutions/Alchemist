#!/usr/bin/env python3
"""Shared library for paddleocr-doc-parsing skill.

Self-contained — no imports from core/ or backend/.
Uses requests (project-wide) and PyMuPDF / Pillow (optional, for PDF pre-processing).
"""

from __future__ import annotations

import base64
import io
import os
import random
import shutil
import sys
import tempfile
import time
from pathlib import Path

import requests

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def get_config() -> tuple[str, str]:
    """Read API credentials from environment variables.

    Checks PADDLEOCR_* first, then falls back to BAIDU_OCR_* (existing project vars).
    """
    api_url = os.environ.get("PADDLEOCR_API_URL") or os.environ.get("BAIDU_OCR_URL") or ""
    token = os.environ.get("PADDLEOCR_ACCESS_TOKEN") or os.environ.get("BAIDU_OCR_TOKEN") or ""
    if not api_url or not token:
        print(
            "Error: set PADDLEOCR_API_URL (or BAIDU_OCR_URL) and "
            "PADDLEOCR_ACCESS_TOKEN (or BAIDU_OCR_TOKEN) env vars",
            file=sys.stderr,
        )
        sys.exit(1)
    return api_url, token


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"}


def detect_file_type(path: str | Path) -> int:
    """Return 0 for PDF, 1 for image based on file extension."""
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return 0
    if suffix in _IMAGE_EXTENSIONS:
        return 1
    print(f"Warning: unrecognized extension '{suffix}', treating as image", file=sys.stderr)
    return 1


def load_file_as_base64(path: str | Path) -> str:
    """Read a file and return its base64-encoded content."""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def copy_to_temp(path: str | Path) -> Path:
    """Copy file to a temp directory and return the new path."""
    src = Path(path)
    tmp_dir = tempfile.mkdtemp(prefix="paddleocr_")
    dst = Path(tmp_dir) / src.name
    shutil.copy2(src, dst)
    return dst


# ---------------------------------------------------------------------------
# PDF pre-processing
# ---------------------------------------------------------------------------


def trim_pdf(path: str | Path, max_pages: int | None = None) -> None:
    """Trim PDF to *max_pages* if set. Modifies file in-place.

    Ported from core/arxiv/pdf_extractor.py:PDFExtractorBase._trim_pdf_pages (lines 81-102).
    """
    if max_pages is None:
        return

    import fitz

    doc = fitz.open(str(path))
    total = doc.page_count
    if total > max_pages:
        print(
            f"Warning: PDF has {total} pages, trimmed to {max_pages} — "
            f"data beyond page {max_pages} is discarded",
            file=sys.stderr,
        )
        doc.delete_pages(list(range(max_pages, total)))
        trimmed_path = Path(path).with_suffix(".trimmed.pdf")
        doc.save(str(trimmed_path), garbage=4, deflate=True)
        doc.close()
        trimmed_path.replace(path)
    else:
        doc.close()


def compress_pdf(path: str | Path, max_size_mb: float = 4.5) -> None:
    """Compress PDF to fit under *max_size_mb*. Modifies file in-place.

    Two-tier approach:
    1. PyMuPDF image quality reduction (fast, works for text-based PDFs).
    2. Pillow fallback: re-render pages at reduced quality (for scanned PDFs).

    Ported from core/arxiv/downloader.py:compress_pdf (lines 162-276).
    """
    file_path = Path(path)
    if file_path.stat().st_size <= max_size_mb * 1024 * 1024:
        return

    original_size = file_path.stat().st_size
    max_bytes = max_size_mb * 1024 * 1024
    tmp_path = file_path.with_suffix(".compress_tmp.pdf")

    import fitz

    # --- Tier 1: PyMuPDF quality reduction ---
    try:
        from PIL import Image

        pillow_available = True
    except ImportError:
        pillow_available = False

    quality = 90
    best_buf: bytes | None = None

    while quality >= 10:
        doc = fitz.open(str(file_path))

        if pillow_available:
            for page_idx in range(len(doc)):
                page = doc[page_idx]
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    try:
                        img_dict = doc.extract_image(xref)
                        img_bytes = img_dict.get("image")
                        if not img_bytes:
                            continue
                        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                        buf = io.BytesIO()
                        img.save(buf, format="JPEG", quality=quality)
                        doc.update_image(xref, stream=buf.getvalue())
                    except Exception:
                        continue

        out_buf = io.BytesIO()
        doc.save(out_buf, garbage=4, deflate=True, clean=True, incremental=False)
        doc.close()

        size = len(out_buf.getvalue())
        if size <= max_bytes:
            tmp_path.write_bytes(out_buf.getvalue())
            tmp_path.replace(file_path)
            print(
                f"Compressed: {original_size / 1024 / 1024:.2f} MB -> {size / 1024 / 1024:.2f} MB "
                f"(quality={quality})",
                file=sys.stderr,
            )
            return

        if best_buf is None or size < len(best_buf):
            best_buf = out_buf.getvalue()
        quality -= 10

    # --- Tier 2: Pillow page re-render fallback ---
    if pillow_available and best_buf is not None and len(best_buf) > max_bytes:
        try:
            doc = fitz.open(str(file_path))
            total_pages = len(doc)
            for dpi in [150, 120, 96, 72]:
                out_pages = fitz.open()
                for page_idx in range(total_pages):
                    page = doc[page_idx]
                    pix = page.get_pixmap(dpi=dpi)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    img_buf = io.BytesIO()
                    img.save(img_buf, format="JPEG", quality=quality or 30)
                    img_buf.seek(0)
                    rect = page.rect
                    new_page = out_pages.new_page(width=int(rect.width), height=int(rect.height))
                    new_page.insert_image(rect, stream=img_buf.getvalue())
                out_buf = io.BytesIO()
                out_pages.save(out_buf, garbage=4, deflate=True)
                out_pages.close()
                size = len(out_buf.getvalue())
                if size <= max_bytes:
                    doc.close()
                    tmp_path.write_bytes(out_buf.getvalue())
                    tmp_path.replace(file_path)
                    print(
                        f"Compressed (Pillow re-render dpi={dpi}): "
                        f"{original_size / 1024 / 1024:.2f} MB -> {size / 1024 / 1024:.2f} MB",
                        file=sys.stderr,
                    )
                    return
                if best_buf is None or size < len(best_buf):
                    best_buf = out_buf.getvalue()
            doc.close()
        except Exception as e:
            print(f"Pillow re-render fallback failed: {e}", file=sys.stderr)

    # Best effort — save whatever we achieved
    if best_buf is not None:
        tmp_path.write_bytes(best_buf)
        tmp_path.replace(file_path)
        print(
            f"Warning: could not compress below {max_size_mb:.1f} MB, saved best effort",
            file=sys.stderr,
        )
    else:
        tmp_path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

# Retry delays (seconds) per attempt index: [0]=immediate, [1]=~2s, [2]=~8s
_RETRY_BASE_DELAYS = [0, 2, 8]
_MAX_RETRIES = 3


def call_api(
    api_url: str,
    token: str,
    file_b64: str,
    file_type: int,
    timeout: int = 300,
) -> dict:
    """POST to PaddleOCR API with exponential backoff + jitter.

    - 429: respects Retry-After header.
    - 5xx: exponential backoff with jitter.
    - 4xx (non-429): raises immediately, no retry.
    """
    headers = {
        "Authorization": f"token {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "file": file_b64,
        "fileType": file_type,
        "useDocOrientationClassify": False,
        "useDocUnwarping": False,
        "useChartRecognition": False,
    }

    last_exc: Exception | None = None

    for attempt in range(_MAX_RETRIES):
        try:
            resp = requests.post(api_url, json=payload, headers=headers, timeout=timeout)

            if resp.status_code == 200:
                return resp.json()

            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", _RETRY_BASE_DELAYS[attempt]))
                jitter = random.uniform(0, 1)
                delay = retry_after + jitter
                print(f"429 rate limited, waiting {delay:.1f}s (attempt {attempt + 1}/{_MAX_RETRIES})", file=sys.stderr)
                time.sleep(delay)
                continue

            if resp.status_code >= 500:
                base = _RETRY_BASE_DELAYS[attempt]
                jitter = random.uniform(0, min(2, base * 0.5)) if base else 0
                delay = base + jitter
                print(
                    f"Server error {resp.status_code}, retrying in {delay:.1f}s "
                    f"(attempt {attempt + 1}/{_MAX_RETRIES})",
                    file=sys.stderr,
                )
                time.sleep(delay)
                continue

            # 4xx (non-429): don't retry
            resp.raise_for_status()

        except requests.exceptions.Timeout as e:
            last_exc = e
            base = _RETRY_BASE_DELAYS[attempt]
            jitter = random.uniform(0, min(2, base * 0.5)) if base else 0
            delay = base + jitter
            print(f"Timeout, retrying in {delay:.1f}s (attempt {attempt + 1}/{_MAX_RETRIES})", file=sys.stderr)
            time.sleep(delay)
            continue

        except requests.exceptions.RequestException as e:
            last_exc = e
            if attempt < _MAX_RETRIES - 1:
                base = _RETRY_BASE_DELAYS[attempt]
                jitter = random.uniform(0, min(2, base * 0.5)) if base else 0
                delay = base + jitter
                print(f"Request failed: {e}, retrying in {delay:.1f}s", file=sys.stderr)
                time.sleep(delay)
                continue
            break

    raise RuntimeError(f"API call failed after {_MAX_RETRIES} attempts") from last_exc


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------


def parse_pages(raw_result: dict) -> list[dict]:
    """Extract per-page data from PaddleOCR response.

    Returns list of {page_num, markdown, images} dicts.
    """
    pages = []
    layout = raw_result.get("result", {}).get("layoutParsingResults", [])
    for i, page in enumerate(layout):
        md_data = page.get("markdown", {})
        pages.append(
            {
                "page_num": i + 1,
                "markdown": md_data.get("text", ""),
                "images": md_data.get("images", {}),
            }
        )
    return pages


# ---------------------------------------------------------------------------
# Image handling
# ---------------------------------------------------------------------------


def download_images(image_map: dict[str, str], output_dir: str | Path) -> dict[str, str]:
    """Download images from URL map to *output_dir*.

    Returns {original_url_or_key: local_path} mapping.
    """
    if not image_map:
        return {}

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    url_to_local: dict[str, str] = {}

    for img_key, img_url in image_map.items():
        img_name = Path(img_key).name
        local_path = output_dir / img_name
        try:
            resp = requests.get(img_url, timeout=60)
            resp.raise_for_status()
            local_path.write_bytes(resp.content)
            url_to_local[img_url] = str(local_path)
            url_to_local[img_key] = str(local_path)
            print(f"Downloaded: {local_path}", file=sys.stderr)
        except Exception as e:
            print(f"Failed to download {img_name}: {e}", file=sys.stderr)

    return url_to_local


def replace_image_urls(markdown: str, url_to_local: dict[str, str]) -> str:
    """Replace image URLs in markdown with local file paths.

    Prevents broken links when temporary PaddleOCR URLs expire.
    """
    for original, local in url_to_local.items():
        markdown = markdown.replace(original, local)
    return markdown
