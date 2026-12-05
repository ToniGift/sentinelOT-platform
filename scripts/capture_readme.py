"""Capture the real static app for README screenshots using installed Edge/Chrome.

Requires requirements-dev.txt. Run from the repository root:
    python scripts/capture_readme.py
The browser needs internet access to load three.js and web fonts from their CDNs.
No model API is called and no .env file is read.
"""
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "images"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def capture():
    handler = functools.partial(QuietHandler, directory=str(ROOT / "site"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        with sync_playwright() as pw:
            browser = None
            for channel in ("msedge", "chrome"):
                try:
                    browser = pw.chromium.launch(channel=channel)
                    break
                except Exception:
                    continue
            if browser is None:
                raise RuntimeError("Install Microsoft Edge or Chrome to capture screenshots")
            try:
                OUTPUT.mkdir(parents=True, exist_ok=True)
                context = browser.new_context(viewport={"width": 1600, "height": 1100},
                                              device_scale_factor=1, reduced_motion="reduce",
                                              color_scheme="light")
                page = context.new_page()
                url = f"http://127.0.0.1:{server.server_port}/"

                def open_page():
                    page.goto(url, wait_until="domcontentloaded")
                    page.wait_for_function("() => window.__sentinelot && window.THREE")
                    page.wait_for_selector("#stage canvas", state="visible")
                    page.evaluate("() => document.fonts.ready")
                    page.click("#front")

                open_page()
                page.click('[data-atk="setpoint"]')
                page.wait_for_selector("#alarm.crit", timeout=20000)
                page.wait_for_function("() => document.querySelector('#ai-who').textContent.includes('pre-written')")
                page.screenshot(path=str(OUTPUT / "plant-demo.png"), animations="disabled")

                open_page()
                page.click("#tab-rec")
                page.click("#recs button >> nth=3")
                page.screenshot(path=str(OUTPUT / "recorded-alert-result.png"), animations="disabled")
                context.close()
                print("Saved docs/images/plant-demo.png and docs/images/recorded-alert-result.png")
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


if __name__ == "__main__":
    capture()
