"""Playwright Visual Reference Acquisition Tool for Dark World 45-Enemy Organic Remaster.

Strictly isolated under `references/remaster_45_refs/` with `.gdignore` enforcement.
Uses Playwright Chromium headless to collect permissive study imagery (`>= 600px` preferred)
from Wikimedia Commons, OpenGameArt, and open press galleries alongside local HD-2D
lighting/silhouette studies in `references/enemy_visual_research/`.

NEVER bypasses CAPTCHA/Cloudflare/403 walls; logs blocked responses honestly.
Never copies third-party imagery into `assets/`; outputs study mood boards (`ref_board.png`)
and extracted palette metadata (`ref_palette.json`) used strictly to inform original 2D Concept Art.

Usage:
  python tools/fetch_enemy_visual_refs.py --batch 1
  python tools/fetch_enemy_visual_refs.py --enemy-id soldado_imperial
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "docs" / "ENEMY_REMASTER_45_QUEUE.json"
REFS_ROOT = ROOT / "references"
OUT_ROOT = REFS_ROOT / "remaster_45_refs"
CACHE_DIR = OUT_ROOT / "_cache"
VAULT_MANIFEST = REFS_ROOT / "enemy_visual_research" / "SOURCE_MANIFEST.json"
DOCS_CATALOG = ROOT / "docs" / "enemies" / "enemy_master_catalog.json"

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
MIN_DIM = 400
PREFER_DIM = 600
POLITE_DELAY_S = 0.85


def ensure_gdignore() -> None:
    REFS_ROOT.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for folder in (REFS_ROOT, ROOT / "docs"):
        gd = folder / ".gdignore"
        if not gd.exists():
            gd.write_text("# Ignore reference/documentation directory in Godot\n", encoding="utf-8")


def should_block_route(url: str, resource_type: str) -> bool:
    low = url.lower()
    if resource_type in ("media", "font", "websocket", "manifest"):
        return True
    if any(part in low for part in BLOCKED_DOMAIN_PARTS):
        return True
    return False


def is_clean_url(url: str) -> bool:
    low = url.lower()
    if any(ext in low for ext in (".svg", ".ico", ".gif", "logo", "icon", "badge", "button", "avatar", "spinner")):
        return False
    return low.startswith("http://") or low.startswith("https://")


def download_via_playwright_context(context: Any, url: str, dest: Path) -> Tuple[bool, str]:
    cache_key = hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
    cache_file = CACHE_DIR / f"{cache_key}.bin"
    if cache_file.exists() and cache_file.stat().st_size > 4096:
        dest.write_bytes(cache_file.read_bytes())
        return True, "cache_hit"

    try:
        time.sleep(POLITE_DELAY_S)
        resp = context.request.get(url, timeout=18000, headers={"User-Agent": DESKTOP_UA})
        if resp.status == 403 or resp.status == 429:
            return False, f"http_{resp.status}_blocked"
        if resp.status >= 400:
            return False, f"http_{resp.status}"
        data = resp.body()
        if len(data) < 4096:
            return False, "too_small"
        cache_file.write_bytes(data)
        dest.write_bytes(data)
        return True, f"http_{resp.status}"
    except Exception as exc:
        return False, f"error:{type(exc).__name__}"


def scrape_wikimedia_search(page: Any, context: Any, query: str) -> Tuple[List[str], str]:
    short_q = " ".join(query.split()[:2])
    api_url = (
        "https://commons.wikimedia.org/w/api.php?action=query&format=json"
        "&generator=search&gsrnamespace=6&gsrlimit=10"
        f"&gsrsearch={urllib.parse.quote_plus(short_q + ' filetype:bitmap')}"
        "&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=800"
    )
    try:
        time.sleep(POLITE_DELAY_S)
        resp = context.request.get(api_url, timeout=18000, headers={"User-Agent": DESKTOP_UA})
        if resp.status in (403, 429):
            return [], f"blocked_or_captcha(status={resp.status})"
        data = resp.json()
        pages = data.get("query", {}).get("pages", {})
        urls: List[str] = []
        for pinfo in pages.values():
            ii = (pinfo.get("imageinfo") or [{}])[0]
            mime = ii.get("mime", "")
            w = int(ii.get("width", 0) or 0)
            if mime in ("image/jpeg", "image/png", "image/webp") and w >= MIN_DIM:
                u = ii.get("thumburl") or ii.get("url") or ""
                if is_clean_url(u):
                    urls.append(u)
        return urls[:6], "ok"
    except Exception as exc:
        return [], f"err:{type(exc).__name__}"


def scrape_opengameart_search(page: Any, query: str) -> Tuple[List[str], str]:
    short_q = " ".join(query.split()[:2])
    q_enc = urllib.parse.quote_plus(short_q)
    search_url = f"https://opengameart.org/art-search-advanced?keys={q_enc}&sort_by=count&sort_order=DESC"
    try:
        time.sleep(POLITE_DELAY_S)
        resp = page.goto(search_url, wait_until="domcontentloaded", timeout=22000)
        status = resp.status if resp else 0
        body_low = page.content()[:8000].lower()
        if status in (403, 429) or any(m in body_low for m in CAPTCHA_MARKERS):
            return [], f"blocked_or_captcha(status={status})"
        page.wait_for_timeout(800)
        urls: List[str] = page.evaluate(
            """() => {
                const out = [];
                for (const img of document.querySelectorAll('img')) {
                    const src = img.currentSrc || img.src || '';
                    if (!src.includes('/sites/default/files/')) continue;
                    // Upgrade OpenGameArt preview styles to original full asset when possible
                    const hi = src.replace(/\\/styles\\/[^/]+\\/public\\//, '/');
                    out.push(hi);
                }
                return [...new Set(out)];
            }"""
        )
        return [u for u in urls if is_clean_url(u)][:6], "ok"
    except Exception as exc:
        return [], f"err:{type(exc).__name__}"


def load_local_vault_refs(enemy_id: str) -> List[Path]:
    paths: List[Path] = []
    if DOCS_CATALOG.exists():
        cat = json.loads(DOCS_CATALOG.read_text(encoding="utf-8-sig"))
        for e in cat.get("enemies", []):
            if e.get("id") == enemy_id:
                for p in e.get("referencia_local_paths", []):
                    fp = ROOT / p
                    if fp.exists():
                        paths.append(fp)
    # Also include universal Octopath II / FF Resonance study boards if present
    fallback_studies = [
        REFS_ROOT / "enemy_visual_research" / "lighting_studies" / "lighting_study_board.png",
        REFS_ROOT / "enemy_visual_research" / "material_studies" / "material_study_board.png",
        REFS_ROOT / "enemy_visual_research" / "silhouette_studies" / "silhouette_study_board.png",
    ]
    for fp in fallback_studies:
        if fp.exists() and fp not in paths:
            paths.append(fp)
    return paths


def extract_palette(image_paths: List[Path], emissive_str: str) -> Dict[str, Any]:
    samples: List[np.ndarray] = []
    for p in image_paths[:4]:
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((160, 160))
            arr = np.array(im, dtype=np.uint8).reshape(-1, 3)
            # Filter out nearly pure black/white pixels so dominant pigments stand out
            lum = arr.mean(axis=1)
            mask = (lum > 18) & (lum < 242)
            if np.any(mask):
                samples.append(arr[mask])
        except Exception:
            continue

    swatches_hex: List[str] = []
    if samples:
        merged = np.vstack(samples)
        sw = min(128, len(merged))
        sh = int(np.ceil(len(merged) / sw))
        pad = sw * sh - len(merged)
        if pad > 0:
            merged = np.vstack([merged, np.repeat(merged[:1], pad, axis=0)])
        q = Image.fromarray(merged.reshape(sh, sw, 3), mode="RGB").quantize(colors=8, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[: 8 * 3]
        for i in range(0, len(pal), 3):
            r, g, b = pal[i], pal[i + 1], pal[i + 2]
            swatches_hex.append(f"#{r:02x}{g:02x}{b:02x}")

    return {
        "emissive_phase1_godot": emissive_str,
        "dominant_study_hex": swatches_hex,
        "source_image_count": len(image_paths),
    }


def build_ref_board(enemy: Dict[str, Any], downloaded_paths: List[Path], local_paths: List[Path], palette_info: Dict[str, Any], out_path: Path) -> None:
    cols, rows = 3, 2
    tile_w, tile_h = 400, 270
    header_h = 68
    board = Image.new("RGB", (cols * tile_w, rows * tile_h + header_h), (18, 20, 28))
    draw = ImageDraw.Draw(board)
    title = f"STUDY BOARD: {enemy['nome']} ({enemy['id']}) | Batch {enemy['batch']} | Target {enemy['target_frame_size']}"
    draw.text((16, 12), title, fill=(242, 224, 172))
    draw.text((16, 36), enemy["visual_brief_pt"][:118], fill=(184, 196, 224))

    tiles: List[Tuple[str, Path]] = []
    for p in downloaded_paths:
        tiles.append(("WEB STUDY", p))
    for p in local_paths:
        if len(tiles) >= 6:
            break
        tiles.append(("HD-2D VAULT", p))

    for idx, (label, p) in enumerate(tiles[:6]):
        cx, cy = (idx % cols) * tile_w, header_h + (idx // cols) * tile_h
        try:
            im = Image.open(p).convert("RGB")
            w, h = im.size
            im_fit = im.copy()
            im_fit.thumbnail((tile_w - 16, tile_h - 36), Image.Resampling.LANCZOS)
            ox = cx + (tile_w - im_fit.width) // 2
            oy = cy + 26 + (tile_h - 32 - im_fit.height) // 2
            board.paste(im_fit, (ox, oy))
            draw.rectangle([cx + 4, cy + 4, cx + tile_w - 4, cy + tile_h - 4], outline=(62, 68, 92), width=1)
            draw.text((cx + 10, cy + 7), f"[{label}] {p.name[:28]} ({w}x{h})", fill=(165, 220, 255))
        except Exception:
            continue

    # Draw palette bar at bottom right
    swatches = palette_info.get("dominant_study_hex", [])
    sx = board.width - 16 - len(swatches) * 28
    for hx in swatches:
        draw.rectangle([sx, 14, sx + 24, 38], fill=hx, outline=(220, 220, 230))
        sx += 28

    board.save(out_path, "PNG")


def process_enemy(page: Any, context: Any, enemy: Dict[str, Any]) -> Dict[str, Any]:
    eid = enemy["id"]
    edir = OUT_ROOT / eid
    edir.mkdir(parents=True, exist_ok=True)

    keywords = enemy.get("reference_keywords", [])
    scrape_log: List[Dict[str, Any]] = []
    candidate_urls: List[str] = []

    for kw in keywords[:2]:
        urls_oga, st_oga = scrape_opengameart_search(page, kw)
        scrape_log.append({"source": "opengameart", "query": kw, "status": st_oga, "candidates": len(urls_oga)})
        candidate_urls.extend(urls_oga)

        urls_wm, st_wm = scrape_wikimedia_search(page, context, kw)
        scrape_log.append({"source": "wikimedia_commons", "query": kw, "status": st_wm, "candidates": len(urls_wm)})
        candidate_urls.extend(urls_wm)

    # Deduplicate keeping order
    seen_u = set()
    unique_urls = [u for u in candidate_urls if not (u in seen_u or seen_u.add(u))]

    downloaded: List[Path] = []
    for idx, url in enumerate(unique_urls):
        if len(downloaded) >= 3:
            break
        raw_path = edir / f"web_ref_{idx + 1}.img"
        ok, status = download_via_playwright_context(context, url, raw_path)
        scrape_log.append({"url": url, "download": status})
        if not ok:
            if raw_path.exists():
                raw_path.unlink()
            continue
        try:
            with Image.open(raw_path) as im:
                w, h = im.size
                if max(w, h) < MIN_DIM:
                    raw_path.unlink()
                    continue
                png_path = edir / f"web_ref_{len(downloaded) + 1}.png"
                im.convert("RGB").save(png_path, "PNG")
                downloaded.append(png_path)
            raw_path.unlink(missing_ok=True)
        except Exception:
            raw_path.unlink(missing_ok=True)

    local_paths = load_local_vault_refs(eid)
    all_study_imgs = downloaded + local_paths
    palette = extract_palette(all_study_imgs, enemy.get("emissive_phase1_color", ""))
    palette_path = edir / "ref_palette.json"
    palette_path.write_text(json.dumps(palette, indent=2, ensure_ascii=False), encoding="utf-8")

    board_path = edir / "ref_board.png"
    build_ref_board(enemy, downloaded, local_paths, palette, board_path)

    return {
        "id": eid,
        "batch": enemy["batch"],
        "web_refs_saved": [str(p.relative_to(ROOT)).replace("\\", "/") for p in downloaded],
        "local_refs_used": [str(p.relative_to(ROOT)).replace("\\", "/") for p in local_paths],
        "ref_board": str(board_path.relative_to(ROOT)).replace("\\", "/"),
        "ref_palette": str(palette_path.relative_to(ROOT)).replace("\\", "/"),
        "log": scrape_log,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, default=1, help="Batch number (1..9)")
    parser.add_argument("--enemy-id", type=str, default="", help="Single enemy id override")
    args = parser.parse_args()

    ensure_gdignore()
    qdoc = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    if args.enemy_id:
        targets = [e for e in qdoc["queue"] if e["id"] == args.enemy_id]
    else:
        targets = [e for e in qdoc["queue"] if int(e["batch"]) == args.batch]

    if not targets:
        print(f"[ERROR] No targets found for batch={args.batch} enemy={args.enemy_id}")
        return 1

    manifest_path = OUT_ROOT / "FETCH_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"entries": {}}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=DESKTOP_UA,
            viewport={"width": 1280, "height": 860},
            locale="en-US",
        )
        page = context.new_page()
        page.route(
            "**/*",
            lambda route: route.abort() if should_block_route(route.request.url, route.request.resource_type) else route.continue_(),
        )

        for enemy in targets:
            print(f"[FETCH] Batch {enemy['batch']} -> {enemy['id']} ({enemy['nome']})...")
            entry = process_enemy(page, context, enemy)
            manifest["entries"][enemy["id"]] = entry
            print(
                f"  -> web={len(entry['web_refs_saved'])}, local={len(entry['local_refs_used'])}, "
                f"board={entry['ref_board']}"
            )

        browser.close()

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DONE] Saved manifest to {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
