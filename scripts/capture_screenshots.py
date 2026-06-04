"""Capture README screenshots of the running app.

Assumes the Flask dev server is already running on http://127.0.0.1:5000
(use `python -m css_system.web` in another terminal).

Outputs PNGs to docs/screenshots/.
"""

from __future__ import annotations

import sys
import os
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

BASE = "http://127.0.0.1:5000"
OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

# Read admin credentials from env so they stay in sync with the running app.
ADMIN_USER = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASSWORD", "change-me")

# (file stem, path, viewport, color scheme, wait for selector, optional pre-shot JS)
SHOTS: list[tuple] = [
    ("home-light",        "/",            (1280, 800), "light", "h1", None),
    ("home-dark",         "/",            (1280, 800), "dark",  "h1", None),
    ("buy-light",         "/sales/",      (1280, 800), "light", "form", None),
    ("buy-dark",          "/sales/",      (1280, 800), "dark",  "form", None),
    ("service-light",     "/service/",    (1280, 800), "light", "form", None),
    ("complaints-light",  "/complaints/", (1280, 800), "light", "form", None),
    ("ratings-light",     "/ratings/",    (1280, 1100), "light", "h1", None),
    ("ratings-dark",      "/ratings/",    (1280, 1100), "dark",  "h1", None),
    ("home-mobile",       "/",            (375, 812),  "light", "h1", None),
    ("ratings-mobile",    "/ratings/",    (375, 900),  "light", "h1", None),
]

def _persist_theme(page: Page, scheme: str) -> None:
    # The page reads localStorage on first paint to choose theme; set it before navigation.
    page.add_init_script(f"localStorage.setItem('theme', {scheme!r})")


def shoot(page: Page, stem: str, path: str, viewport: tuple[int, int], scheme: str, wait_for: str) -> None:
    page.set_viewport_size({"width": viewport[0], "height": viewport[1]})
    page.emulate_media(color_scheme=scheme)
    _persist_theme(page, scheme)
    page.goto(BASE + path, wait_until="domcontentloaded")
    # Wait for Tailwind to finish injecting computed styles + Alpine to settle.
    page.wait_for_selector(wait_for, state="visible")
    page.wait_for_timeout(1200)
    out = OUT / f"{stem}.png"
    page.screenshot(path=str(out), full_page=True)
    print(f"  {stem:24s} -> {out.name}  ({out.stat().st_size // 1024} KB)")


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()

        for stem, path, viewport, scheme, wait_for, _ in SHOTS:
            shoot(page, stem, path, viewport, scheme, wait_for)

        # Admin needs basic auth — separate context with http_credentials so Chromium
        # doesn't surface the native auth dialog.
        admin_context = browser.new_context(
            http_credentials={"username": ADMIN_USER, "password": ADMIN_PASS}
        )
        admin_page = admin_context.new_page()
        for stem, scheme, viewport in [
            ("admin-light", "light", (1280, 1100)),
            ("admin-dark",  "dark",  (1280, 1100)),
        ]:
            admin_page.add_init_script(f"localStorage.setItem('theme', {scheme!r})")
            admin_page.set_viewport_size({"width": viewport[0], "height": viewport[1]})
            admin_page.emulate_media(color_scheme=scheme)
            admin_page.goto(BASE + "/admin/", wait_until="domcontentloaded")
            admin_page.wait_for_selector("h1", state="visible")
            admin_page.wait_for_timeout(1200)
            out = OUT / f"{stem}.png"
            admin_page.screenshot(path=str(out), full_page=True)
            print(f"  {stem:24s} -> {out.name}  ({out.stat().st_size // 1024} KB)")

        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
