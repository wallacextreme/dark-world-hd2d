#!/usr/bin/env python3
"""
Playwright Verification for tools/enemy_art_workbench/index.html (GATE 1 / GATE 5)
Serves project root over localhost HTTP, opens index.html in Chromium headless,
verifies zero console errors, navigates all 45 enemies, tests filters/zoom/animation
controls, checks zero broken images, and saves workbench screenshot(s).
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CATALOG_PATH = os.path.join(ROOT, "docs", "enemies", "enemy_master_catalog.json")
SHOT_OUT = os.path.join(ROOT, "tools", "qa_screenshots", "workbench_before_remaster.png")


def load_catalog_counts():
    with open(CATALOG_PATH, "r", encoding="utf-8-sig") as f:
        enemies = json.load(f).get("enemies", [])
    total = len(enemies)
    bosses = sum(1 for e in enemies if e.get("is_boss"))
    return total, bosses


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=ROOT)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "before"
    out_path = os.path.join(ROOT, "tools", "qa_screenshots", "workbench_after_remaster.png" if mode == "after" else "workbench_before_remaster.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}/tools/enemy_art_workbench/index.html"

    console_errors = []
    broken_checks = []
    visited = 0

    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": 1440, "height": 920})
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        page.goto(base_url, wait_until="networkidle", timeout=30000)
        page.wait_for_selector(".enemy-item", timeout=10000)
        page.wait_for_timeout(500)

        # Test filters
        for cat in ["CAMPAIGN", "COLOSSEUM", "FOSSO", "TORRE", "ALL"]:
            page.locator(f".cat-btn[data-cat='{cat}']").click()
            page.wait_for_timeout(120)
        expected_total, expected_bosses = load_catalog_counts()
        boss_btn = page.locator("#btnFilterBoss")
        boss_btn.click()
        page.wait_for_timeout(120)
        boss_count = page.locator(".enemy-item").count()
        assert boss_count == expected_bosses, f"Expected {expected_bosses} bosses in filter, got {boss_count}"
        boss_btn.click()
        page.wait_for_timeout(120)

        total_count = page.locator(".enemy-item").count()
        assert total_count == expected_total, f"Expected {expected_total} total enemies, got {total_count}"

        # Navigate all 45 enemies and check loaded images
        for idx in range(total_count):
            item = page.locator(".enemy-item").nth(idx)
            eid = item.get_attribute("data-enemy-id")
            item.click()
            page.wait_for_timeout(90)
            imgs_ok = page.evaluate("""() => {
                const ids = ['refImg', 'fullSheetImg', 'fullEmissiveImg', 'arenaShotImg'];
                const bad = [];
                for (const id of ids) {
                    const el = document.getElementById(id);
                    if (!el || !el.complete || el.naturalWidth === 0) bad.push(id);
                }
                return bad;
            }""")
            if imgs_ok:
                broken_checks.append((eid, imgs_ok))
            visited += 1

        # Select pilot lobo_magitek & test zoom + anim controls for screenshot
        page.locator(".enemy-item[data-enemy-id='lobo_magitek']").click()
        page.locator(".zoom-btn[data-zoom='3']").click()
        page.locator("#btnNextFrame").click()
        page.wait_for_timeout(300)
        page.screenshot(path=out_path)

        if mode == "after":
            # Also screenshot boss showcase
            for extra_id in ["colosso_magitek", "terro_boss_fosso_r15", "terro_boss_torre_r15"]:
                page.locator(f".enemy-item[data-enemy-id='{extra_id}']").click()
                page.wait_for_timeout(250)
                page.screenshot(path=os.path.join(ROOT, "tools", "qa_screenshots", f"workbench_after_{extra_id}.png"))

        b.close()
    httpd.shutdown()

    print(f"WORKBENCH VERIFY ({mode}): visited={visited}/{expected_total}, broken={len(broken_checks)}, console_errors={len(console_errors)}")
    if broken_checks:
        print("BROKEN:", broken_checks[:10])
        sys.exit(1)
    if console_errors:
        print("CONSOLE ERRORS:", console_errors[:10])
        sys.exit(1)


if __name__ == "__main__":
    main()
