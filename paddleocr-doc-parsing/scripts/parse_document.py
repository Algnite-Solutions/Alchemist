#!/usr/bin/env python3
"""Parse PDF or image documents via PaddleOCR API.

Usage:
    python3 parse_document.py /path/to/file.pdf
    python3 parse_document.py /path/to/file.pdf --format json
    python3 parse_document.py /path/to/file.pdf --download-images
    python3 parse_document.py /path/to/file.pdf --max-pages 10
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

# Allow importing lib from same directory
sys.path.insert(0, str(Path(__file__).parent))
from lib import (
    call_api,
    compress_pdf,
    copy_to_temp,
    detect_file_type,
    download_images,
    get_config,
    load_file_as_base64,
    parse_pages,
    replace_image_urls,
    trim_pdf,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse PDF/image via PaddleOCR API")
    parser.add_argument("file", help="Path to PDF or image file")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--download-images", action="store_true", help="Download images and replace URLs with local paths")
    parser.add_argument("--image-dir", help="Directory for downloaded images (default: <file_stem>_images/)")
    parser.add_argument("--max-pages", type=int, default=None, help="Max PDF pages (default: no limit)")
    parser.add_argument("--output", "-o", help="Save output to file instead of stdout")

    args = parser.parse_args()
    src_path = Path(args.file)
    if not src_path.exists():
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    api_url, token = get_config()
    file_type = detect_file_type(src_path)

    # Work on a temp copy to avoid modifying the original
    tmp_path = copy_to_temp(src_path)
    tmp_dir = tmp_path.parent

    try:
        # Pre-process PDF
        if file_type == 0:
            trim_pdf(tmp_path, max_pages=args.max_pages)
            compress_pdf(tmp_path)

        # Call API
        file_b64 = load_file_as_base64(tmp_path)
        raw = call_api(api_url, token, file_b64, file_type)
        pages = parse_pages(raw)

        # Build merged markdown
        merged_parts = []
        for p in pages:
            md = p["markdown"]
            if len(pages) > 1:
                merged_parts.append(f"## Page {p['page_num']}\n\n{md}")
            else:
                merged_parts.append(md)
        merged_md = "\n\n".join(merged_parts)

        # Download images + replace URLs if requested
        url_to_local: dict[str, str] = {}
        if args.download_images:
            image_dir = args.image_dir or str(src_path.parent / f"{src_path.stem}_images")
            for p in pages:
                if p["images"]:
                    mapping = download_images(p["images"], image_dir)
                    url_to_local.update(mapping)
            if url_to_local:
                merged_md = replace_image_urls(merged_md, url_to_local)
                for p in pages:
                    p["markdown"] = replace_image_urls(p["markdown"], url_to_local)

        # Output
        if args.format == "json":
            envelope = {
                "ok": True,
                "text": merged_md,
                "pages": pages,
                "images": url_to_local,
                "error": None,
            }
            output_str = json.dumps(envelope, ensure_ascii=False, indent=2)
        else:
            output_str = merged_md

        if args.output:
            Path(args.output).write_text(output_str, encoding="utf-8")
            print(str(Path(args.output).resolve()), file=sys.stderr)
        else:
            print(output_str)

    except Exception as e:
        if args.format == "json":
            envelope = {"ok": False, "text": "", "pages": [], "images": {}, "error": {"message": str(e)}}
            print(json.dumps(envelope, ensure_ascii=False, indent=2))
        else:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
