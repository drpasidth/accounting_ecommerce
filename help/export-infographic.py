#!/usr/bin/env python3
"""Export accounting infographic to PNG and PDF."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
HTML = HERE / "accounting-infographic.html"
OUT = HERE / "exports"
PNG = OUT / "Managerial-Accounting-infographic.png"
PDF = OUT / "Managerial-Accounting-infographic.pdf"


def main():
    if not HTML.exists():
        raise SystemExit(f"Not found: {HTML}")
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("pip install playwright && playwright install chromium")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 2100})
        page.goto(HTML.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(2000)
        page.locator("#poster").screenshot(path=str(PNG), type="png")
        page.emulate_media(media="print")
        page.pdf(path=str(PDF), width="11in", height="16in", print_background=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        browser.close()
    print(f"PNG: {PNG}")
    print(f"PDF: {PDF}")


if __name__ == "__main__":
    main()
