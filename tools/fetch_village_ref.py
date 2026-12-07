"""Playwright Village Exterior Reference Fetcher for Dark World HD-2D.

Strictly isolated under `references/village_exterior_refs/` with `references/.gdignore` active.
Uses Playwright Chromium headless to inspect provided URLs honestly (without bypassing any
HTTP 403 or CAPTCHA gates), saves screenshots & high-resolution frames, and indexes the 4
user-uploaded reference collages + local Octopath Traveler II town study screenshots.

Usage:
  python tools/fetch_village_ref.py
"""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REFS_ROOT = ROOT / "references"
OUT_DIR = REFS_ROOT / "village_exterior_refs"
LINK_REF_DIR = OUT_DIR / "link_ref"
UPLOADED_DIR = OUT_DIR / "uploaded_refs"

USER_UPLOADED_COLLAGES = [
    r"C:\Users\Usu\.gemini\antigravity\brain\16e4f56d-e583-43c7-bb3f-52d029e14f84\.user_uploaded\media_1796649540190_565cc5d2.jpg",
    r"C:\Users\Usu\.gemini\antigravity\brain\16e4f56d-e583-43c7-bb3f-52d029e14f84\.user_uploaded\media_1796649552910_f65b4c42.jpg",
    r"C:\Users\Usu\.gemini\antigravity\brain\16e4f56d-e583-43c7-bb3f-52d029e14f84\.user_uploaded\media_1796649565472_147153bd.jpg",
    r"C:\Users\Usu\.gemini\antigravity\brain\16e4f56d-e583-43c7-bb3f-52d029e14f84\.user_uploaded\media_1796649574550_2885e976.jpg",
]

TARGET_URLS = [
    ("ps_store_ot2", "https://store.playstation.com/pt-br/product/UP0082-PPSA18286_00-0167606542620897"),
    ("share_link_ref", "https://share.google/vjlv9gthfIc2oqVgE"),
]

DESKTOP_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
BLOCKED_DOMAIN_PARTS = (
    "doubleclick.net",
    "googletagmanager.com",
    "google-analytics.com",
    "facebook.net",
    "adservice.",
    "scorecardresearch.com",
    "quantserve.com",
)
CAPTCHA_MARKERS = (
    "cf-turnstile",
    "g-recaptcha",
    "hcaptcha",
    "verify you are human",
    "access denied",
    "just a moment...",
)


def ensure_isolation() -> None:
    REFS_ROOT.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINK_REF_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADED_DIR.mkdir(parents=True, exist_ok=True)
    gd = REFS_ROOT / ".gdignore"
    if not gd.exists():
        gd.write_text("# Ignore reference files in Godot\n", encoding="utf-8")


def should_block_route(url: str, resource_type: str) -> bool:
    low = url.lower()
    if resource_type in ("media", "font", "websocket", "manifest"):
        return True
    return any(part in low for part in BLOCKED_DOMAIN_PARTS)


def fetch_url(page: Any, context: Any, slug: str, url: str) -> Dict[str, Any]:
    entry: Dict[str, Any] = {"slug": slug, "requested_url": url, "final_url": "", "status": 0, "blocked": False, "images": [], "screenshot": ""}
    try:
        time.sleep(0.9)
        resp = page.goto(url, wait_until="domcontentloaded", timeout=25000)
        status = resp.status if resp else 0
        entry["status"] = status
        entry["final_url"] = page.url
        body_low = page.content()[:10000].lower()
        if status in (403, 429) or any(m in body_low for m in CAPTCHA_MARKERS):
            entry["blocked"] = True
            entry["note"] = f"Blocked or anti-bot challenge (status={status}); skipped without bypass."
            return entry

        page.wait_for_timeout(1400)
        shot_p = LINK_REF_DIR / f"{slug}_page.png"
        page.screenshot(path=str(shot_p), full_page=False)
        entry["screenshot"] = str(shot_p.relative_to(ROOT)).replace("\\", "/")

        urls: List[str] = page.evaluate(
            """() => {
                const out = [];
                for (const img of document.querySelectorAll('img')) {
                    const s = img.currentSrc || img.src || '';
                    if (s.startsWith('http') && !s.includes('.svg') && !s.includes('logo')) out.push(s);
                }
                return [...new Set(out)];
            }"""
        )
        saved_imgs: List[str] = []
        for idx, iurl in enumerate(urls[:12]):
            if len(saved_imgs) >= 4:
                break
            try:
                time.sleep(0.5)
                r = context.request.get(iurl, timeout=15000, headers={"User-Agent": DESKTOP_UA})
                if r.status == 200:
                    data = r.body()
                    if len(data) < 8192:
                        continue
                    tmp = LINK_REF_DIR / f"{slug}_dl_{idx}.tmp"
                    tmp.write_bytes(data)
                    with Image.open(tmp) as im:
                        if max(im.size) >= 480:
                            out_img = LINK_REF_DIR / f"{slug}_ref_{len(saved_imgs) + 1}.png"
                            im.convert("RGB").save(out_img, "PNG")
                            saved_imgs.append(str(out_img.relative_to(ROOT)).replace("\\", "/"))
                    tmp.unlink(missing_ok=True)
            except Exception:
                continue
        entry["images"] = saved_imgs
        return entry
    except Exception as exc:
        entry["note"] = f"Fetch error: {type(exc).__name__}"
        return entry


def main() -> int:
    ensure_isolation()
    manifest: Dict[str, Any] = {
        "gdignore_active": (REFS_ROOT / ".gdignore").is_file(),
        "uploaded_collages": [],
        "local_ot2_studies": [],
        "web_fetches": [],
    }

    for idx, src_str in enumerate(USER_UPLOADED_COLLAGES, 1):
        src = Path(src_str)
        if src.is_file():
            dst = UPLOADED_DIR / f"ref_collage_{idx}{src.suffix.lower()}"
            shutil.copy2(src, dst)
            manifest["uploaded_collages"].append(str(dst.relative_to(ROOT)).replace("\\", "/"))

    ot2_dir = REFS_ROOT / "enemy_visual_research" / "octopath_traveler_ii"
    if ot2_dir.is_dir():
        for p in sorted(ot2_dir.glob("*.png"))[:8]:
            manifest["local_ot2_studies"].append(str(p.relative_to(ROOT)).replace("\\", "/"))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=DESKTOP_UA, viewport={"width": 1280, "height": 800}, locale="pt-BR")
        page = context.new_page()
        page.route("**/*", lambda route: route.abort() if should_block_route(route.request.url, route.request.resource_type) else route.continue_())
        for slug, url in TARGET_URLS:
            print(f"[FETCH] {slug}: {url}", flush=True)
            res = fetch_url(page, context, slug, url)
            manifest["web_fetches"].append(res)
            print(f"  status={res.get('status')} blocked={res.get('blocked')} imgs={len(res.get('images', []))}", flush=True)
        browser.close()

    man_path = OUT_DIR / "FETCH_MANIFEST.json"
    man_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[DONE] Saved manifest -> {man_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
