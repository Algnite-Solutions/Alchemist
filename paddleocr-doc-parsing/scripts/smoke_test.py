#!/usr/bin/env python3
"""End-to-end smoke test for paddleocr-doc-parsing skill.

Verifies env vars, API connectivity, and response structure using a real tiny PDF.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lib import call_api, get_config, load_file_as_base64


def main() -> None:
    checks_passed = 0
    checks_total = 0

    # 1. Env vars
    checks_total += 1
    try:
        api_url, token = get_config()
        print("[PASS] Env vars: API URL and token found")
        checks_passed += 1
    except SystemExit:
        print("[FAIL] Env vars: PADDLEOCR_API_URL / BAIDU_OCR_URL or token missing")

    # 2. Test PDF exists
    checks_total += 1
    test_pdf = Path(__file__).parent / "test_pdf.pdf"
    if test_pdf.exists():
        print(f"[PASS] Test PDF exists ({test_pdf.stat().st_size} bytes)")
        checks_passed += 1
    else:
        print(f"[FAIL] Test PDF not found at {test_pdf}")

    # 3. API call with real PDF
    checks_total += 1
    try:
        file_b64 = load_file_as_base64(test_pdf)
        result = call_api(api_url, token, file_b64, file_type=0, timeout=60)

        layout = result.get("result", {}).get("layoutParsingResults", [])
        if layout and layout[0].get("markdown", {}).get("text"):
            print(f"[PASS] API call: got {len(layout)} page(s) with content")
            checks_passed += 1
        else:
            print(f"[FAIL] API call: unexpected response structure: {list(result.keys())}")
    except Exception as e:
        print(f"[FAIL] API call: {e}")

    # Summary
    print(f"\n{checks_passed}/{checks_total} checks passed")
    sys.exit(0 if checks_passed == checks_total else 1)


if __name__ == "__main__":
    main()
