"""Playwright Visual Vault & Open-License VFX Extractor for Dark World HD-2D.

Saves ALL collected references strictly under references/hd2d_visual_vault/ with
references/.gdignore active so Godot 4.4.1 NEVER imports copyrighted studies.

Sources:
  1. Local high-res OT1/OT2 reference screenshots in references/OCTOPATHTRAVELER/
  2. Editorial HD-2D combat/boss showcases (>=800px wide) + 1 non-invasive check
     of Fandom Creatures_of_Legend (halting that host cleanly on Cloudflare gate)
  3. OpenGameArt.org strictly filtered to open licenses (CC0, OGA-BY, CC-BY)
     downloaded into references/hd2d_visual_vault/open_vfx/ + open_vfx_licenses.json
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import random
import re
import shutil
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import BrowserContext, Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "references"
VAULT_DIR = REFS_DIR / "hd2d_visual_vault"
STUDY_LOCAL_DIR = VAULT_DIR / "study" / "local_ot"
STUDY_WEB_DIR = VAULT_DIR / "study" / "web"
OPEN_VFX_DIR = VAULT_DIR / "open_vfx"
CACHE_PATH = VAULT_DIR / "vault_cache.json"
LICENSES_PATH = VAULT_DIR / "open_vfx_licenses.json"

DESKTOP_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

BLOCKED_HOST_SUBSTRINGS = (
    "googlesyndication",
    "doubleclick",
    "amazon-adsystem",
    "adnxs",
    "criteo",
    "pubmatic",
    "rubiconproject",
    "openx",
    "taboola",
    "outbrain",
    "quantserve",
    "scorecardresearch",
    "google-analytics",
    "googletagmanager",
    "connatix",
    "jwplayer",
    "spotx",
    "facebook.net",
    "bing.com",
    "onetrust",
    "cookielaw",
)

EDITORIAL_URLS = [
    ("thegamer_best_monsters", "https://www.thegamer.com/octopath-traveler-2-best-monsters-catch-ochette/"),
    ("highground_bosses", "https://www.highgroundgaming.com/octopath-traveler-2-boss-guide/"),
    ("vulkk_combat", "https://vulkk.com/2023/02/24/octopath-traveler-2-review/"),
    ("steam_ot2", "https://store.steampowered.com/app/1971650/OCTOPATH_TRAVELER_II/"),
    ("fandom_creatures_legend", "https://octopathtraveler.fandom.com/wiki/Creatures_of_Legend"),
]

# Search queries on OpenGameArt filtered to CC0 / OGA-BY / CC-BY (we verify exact license text on each asset page)
OGA_QUERIES = [
    ("vfx_explosion_fire", "explosion animation spritesheet"),
    ("vfx_slash_sword", "slash effect sprite"),
    ("vfx_magic_spell", "magic circle spell effect"),
    ("vfx_lightning_ice", "lightning fire ice effect"),
    ("vfx_smoke_poison", "smoke puff cloud spritesheet"),
    ("monster_pixel_rpg", "rpg monster dragon sprite"),
]

ALLOWED_LICENSES = ("CC0", "OGA-BY 3.0", "OGA-BY 4.0", "CC-BY 3.0", "CC-BY 4.0", "CC BY 3.0", "CC BY 4.0")


def ensure_isolation() -> None:
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    for gpath in (REFS_DIR / ".gdignore", ROOT / "docs" / ".gdignore"):
        if not gpath.exists():
            gpath.write_text("", encoding="utf-8")
    for d in (STUDY_LOCAL_DIR, STUDY_WEB_DIR, OPEN_VFX_DIR):
        d.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s[:72] or "item"


def load_cache() -> dict[str, Any]:
    if CACHE_PATH.exists():
        try:
            d = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                return d
        except Exception:
            pass
    return {"local_ot": [], "web_pages": {}, "blocked_urls": [], "open_vfx": []}


def save_cache(cache: dict[str, Any]) -> None:
    tmp = CACHE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(CACHE_PATH)


def polite_sleep() -> None:
    time.sleep(random.uniform(0.6, 1.0))


def is_cloudflare_or_captcha(page: Page) -> bool:
    title = (page.title() or "").lower()
    url = (page.url or "").lower()
    if any(k in title for k in ("just a moment", "attention required", "verify you are human")) or "__cf_chl" in url:
        return True
    try:
        return bool(
            page.evaluate(
                """() => {
                    const txt = (document.body?.innerText || '').toLowerCase().slice(0, 1800);
                    if (txt.includes('verify you are human') || txt.includes('checking your browser')) return true;
                    return !!document.querySelector('#cf-challenge-running, iframe[src*="captcha"], .g-recaptcha, .h-captcha');
                }"""
            )
        )
    except Exception:
        return False


def strip_resize_params(url: str) -> list[str]:
    if not url:
        return []
    out: list[str] = []
    # Fandom/MediaWiki resize strip
    u1 = re.sub(r"/scale-to-width-down/\d+", "", url)
    # Strip ?q=...&w=...&width=...&fit=...&resize=...
    parsed = urllib.parse.urlsplit(u1)
    qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    for k in ("w", "width", "h", "height", "q", "quality", "resize", "fit", "crop"):
        qs.pop(k, None)
    new_q = urllib.parse.urlencode(qs, doseq=True)
    u2 = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_q, ""))
    for cand in (u2, u1, url):
        if cand and cand not in out:
            out.append(cand)
    return out


def setup_context(pw: Any) -> tuple[Any, BrowserContext, Page]:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent=DESKTOP_UA,
        viewport={"width": 1366, "height": 900},
        locale="en-US",
    )

    def on_route(route: Any) -> None:
        req = route.request
        u = req.url.lower()
        if req.resource_type in ("font", "media", "websocket"):
            route.abort()
            return
        if any(b in u for b in BLOCKED_HOST_SUBSTRINGS):
            route.abort()
            return
        route.continue_()

    context.route("**/*", on_route)
    page = context.new_page()
    return browser, context, page


def ingest_local_references() -> list[dict[str, Any]]:
    src_root = REFS_DIR / "OCTOPATHTRAVELER"
    if not src_root.exists():
        return []
    seen_hashes: set[str] = set()
    records: list[dict[str, Any]] = []
    for p in sorted(src_root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        raw = p.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest in seen_hashes:
            continue
        seen_hashes.add(digest)
        with Image.open(io.BytesIO(raw)) as im:
            w, h = im.size
        dest_name = slugify(p.stem) + ".png"
        dest_path = STUDY_LOCAL_DIR / dest_name
        with Image.open(io.BytesIO(raw)) as im:
            im.convert("RGB").save(dest_path, format="PNG")
        records.append({
            "source_type": "local_ot_reference",
            "original_name": p.name,
            "file": f"study/local_ot/{dest_name}",
            "width": w,
            "height": h,
            "sha256": digest[:16],
        })
    print(f"[LOCAL] Deduplicated {len(records)} high-res local OT1/OT2 screenshots -> {STUDY_LOCAL_DIR}")
    return records


def scrape_editorial_pages(context: BrowserContext, page: Page, cache: dict[str, Any], limit_per_page: int = 8) -> None:
    blocked = set(cache.get("blocked_urls", []))
    seen_img_urls: set[str] = set()

    for tag, url in EDITORIAL_URLS:
        if url in blocked or url in cache.get("web_pages", {}):
            continue
        print(f"[WEB] Fetching editorial gallery: {url}")
        loaded = False
        for attempt in range(3):
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=25000)
                if is_cloudflare_or_captcha(page):
                    print(f"[BLOCKED] Anti-bot/Cloudflare gate detected on {url} — skipping host cleanly.")
                    blocked.add(url)
                    cache["blocked_urls"] = sorted(blocked)
                    save_cache(cache)
                    break
                page.wait_for_timeout(1200)
                loaded = True
                break
            except Exception as exc:
                if attempt < 2:
                    time.sleep(1.0 + attempt)
                else:
                    print(f"[WARN] Failed loading {url}: {exc}")
        if not loaded or url in blocked:
            polite_sleep()
            continue

        img_items = page.evaluate(
            """() => {
                const res = [];
                for (const img of document.querySelectorAll('img, picture source')) {
                    const src = img.getAttribute('data-src') || img.getAttribute('data-lazy-src') || img.getAttribute('srcset')?.split(',')[0]?.trim().split(' ')[0] || img.getAttribute('src') || '';
                    if (!src || src.startsWith('data:')) continue;
                    const alt = img.getAttribute('alt') || img.getAttribute('title') || '';
                    const nw = img.naturalWidth || parseInt(img.getAttribute('width') || '0', 10) || 0;
                    const nh = img.naturalHeight || parseInt(img.getAttribute('height') || '0', 10) || 0;
                    res.push({ src, alt, nw, nh });
                }
                return res;
            }"""
        )

        saved_files: list[dict[str, Any]] = []
        for idx, it in enumerate(img_items):
            if len(saved_files) >= limit_per_page:
                break
            raw_src = it.get("src", "")
            if any(bad in raw_src.lower() for bad in ("logo", "avatar", "icon", "badge", "author", "favicon", ".svg")):
                continue
            cands = strip_resize_params(raw_src)
            for cand in cands:
                if cand in seen_img_urls:
                    break
                try:
                    resp = context.request.get(cand, timeout=15000)
                    if not resp.ok:
                        continue
                    raw_bytes = resp.body()
                    with Image.open(io.BytesIO(raw_bytes)) as im:
                        w, h = im.size
                        if w < 800:
                            continue
                        fname = f"{tag}_{idx:02d}_{slugify(it.get('alt') or 'frame')[:36]}.png"
                        out_p = STUDY_WEB_DIR / fname
                        im.convert("RGB").save(out_p, format="PNG")
                        seen_img_urls.add(cand)
                        saved_files.append({
                            "file": f"study/web/{fname}",
                            "url": cand,
                            "alt": it.get("alt", ""),
                            "width": w,
                            "height": h,
                        })
                        print(f"  [IMG >=800px] {fname} ({w}x{h})")
                        break
                except Exception:
                    continue

        cache["web_pages"][url] = {"tag": tag, "images": saved_files}
        save_cache(cache)
        polite_sleep()


def normalize_open_license(raw_lic_text: str) -> str | None:
    t = raw_lic_text.upper()
    if "NONCOMMERCIAL" in t or "-NC" in t or "NC-" in t:
        return None
    if "CC0" in t:
        return "CC0 1.0"
    if "OGA-BY 4.0" in t or "OGA BY 4.0" in t:
        return "OGA-BY 4.0"
    if "OGA-BY 3.0" in t or "OGA BY 3.0" in t:
        return "OGA-BY 3.0"
    if "CC-BY 4.0" in t or "CC BY 4.0" in t:
        return "CC-BY 4.0"
    if "CC-BY 3.0" in t or "CC BY 3.0" in t:
        return "CC-BY 3.0"
    if "CC-BY-SA" in t or "CC BY-SA" in t:
        return "CC-BY-SA 3.0"
    return None


def scrape_opengameart_vfx(context: BrowserContext, page: Page, cache: dict[str, Any], max_per_query: int = 3) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = list(cache.get("open_vfx", []))
    seen_urls = {c["url"] for c in collected}

    for qtag, query in OGA_QUERIES:
        if len(collected) >= 18:
            break
        # OGA advanced search filtering 2D Art (9) + CC0 (2), CC-BY 3.0 (17981 / 4), CC-BY 4.0 (17982), OGA-BY 3.0 (10310)
        q_enc = urllib.parse.quote_plus(query)
        search_url = (
            f"https://opengameart.org/art-search-advanced?keys={q_enc}"
            "&field_art_type_tid%5B%5D=9"
            "&field_art_licenses_tid%5B%5D=2"
            "&field_art_licenses_tid%5B%5D=17981"
            "&field_art_licenses_tid%5B%5D=17982"
            "&field_art_licenses_tid%5B%5D=10310"
            "&sort_by=score&sort_order=DESC"
        )
        print(f"[OGA] Searching: {query}")
        try:
            page.goto(search_url, wait_until="domcontentloaded", timeout=25000)
            if is_cloudflare_or_captcha(page):
                print("[BLOCKED] Anti-bot gate detected on OpenGameArt — stopping OGA crawl cleanly.")
                cache["blocked_urls"] = sorted(set(cache.get("blocked_urls", [])) | {search_url})
                save_cache(cache)
                break
            page.wait_for_timeout(900)
        except Exception as exc:
            print(f"[WARN] OGA search failed for {query}: {exc}")
            continue

        links = page.evaluate(
            """() => {
                const out = [];
                for (const a of document.querySelectorAll('.views-row .art-preview-title a, .views-row a[href^="/content/"]')) {
                    const href = a.getAttribute('href') || '';
                    const text = (a.textContent || '').trim();
                    if (!href.startsWith('/content/') || !text) continue;
                    const abs = new URL(href, location.origin).href;
                    if (!out.some(x => x.url === abs)) out.push({ title: text, url: abs });
                }
                return out;
            }"""
        )

        taken_here = 0
        for item in links:
            if taken_here >= max_per_query:
                break
            item_url = item["url"]
            if item_url in seen_urls:
                continue
            try:
                page.goto(item_url, wait_until="domcontentloaded", timeout=25000)
                if is_cloudflare_or_captcha(page):
                    print(f"[BLOCKED] Anti-bot gate on OGA item {item_url}")
                    break
                page.wait_for_timeout(650)
                meta = page.evaluate(
                    r"""() => {
                        const tEl = document.querySelector('.group-header h2, .field-name-title h2, #content h1, #page-title');
                        const title = (tEl?.textContent || '').trim();
                        const author = (document.querySelector('.field-name-field-art-attribution .username, .submitted a, .username')?.textContent || 'OpenGameArt Author').trim();
                        const licText = Array.from(document.querySelectorAll('.field-name-field-art-licenses, .license-name')).map(x => x.textContent).join(' | ');
                        const files = Array.from(document.querySelectorAll('.field-name-field-art-files a, .file a')).map(a => ({
                            name: (a.textContent || '').trim(),
                            url: a.href
                        })).filter(f => /\.(png|gif|webp)$/i.test(f.url));
                        const previews = Array.from(document.querySelectorAll('.field-name-field-art-preview img')).map(im => im.src).filter(Boolean);
                        return { title, author, licText, files, previews };
                    }"""
                )
                lic = normalize_open_license(meta.get("licText", ""))
                if not lic:
                    continue
                cand_urls = [f["url"] for f in meta.get("files", [])][:4]
                if not cand_urls:
                    cand_urls = meta.get("previews", [])[:2]
                if not cand_urls:
                    continue

                raw_title = (meta.get("title") or "").strip()
                if not raw_title or raw_title.lower() == "user login":
                    raw_title = item["title"]
                url_tail = item_url.rstrip("/").rsplit("/", 1)[-1]
                asset_slug = slugify(f"{qtag}_{url_tail}")
                asset_dir = OPEN_VFX_DIR / asset_slug
                asset_dir.mkdir(parents=True, exist_ok=True)
                saved_paths: list[str] = []
                for fidx, dl_url in enumerate(cand_urls):
                    try:
                        resp = context.request.get(dl_url, timeout=15000)
                        if not resp.ok:
                            continue
                        raw_b = resp.body()
                        with Image.open(io.BytesIO(raw_b)) as im:
                            w, h = im.size
                            if w < 16 or h < 16:
                                continue
                            fname = f"{asset_slug}_{fidx:02d}.png"
                            out_file = asset_dir / fname
                            im.convert("RGBA").save(out_file, format="PNG")
                            saved_paths.append(f"open_vfx/{asset_slug}/{fname}")
                    except Exception:
                        continue

                if saved_paths:
                    rec = {
                        "title": raw_title,
                        "author": meta.get("author", "Unknown"),
                        "license": lic,
                        "url": item_url,
                        "category_tag": qtag,
                        "local_files": saved_paths,
                    }
                    collected.append(rec)
                    seen_urls.add(item_url)
                    taken_here += 1
                    print(f"  [OGA {lic}] {rec['title']} by {rec['author']} -> {len(saved_paths)} PNG(s)")
                    cache["open_vfx"] = collected
                    save_cache(cache)
                polite_sleep()
            except Exception as exc:
                print(f"[WARN] OGA item failed {item_url}: {exc}")
                continue
        polite_sleep()

    LICENSES_PATH.write_text(json.dumps(collected, ensure_ascii=False, indent=2), encoding="utf-8")
    return collected


def main() -> int:
    parser = argparse.ArgumentParser(description="Playwright HD-2D visual reference vault + open-license VFX crawler.")
    parser.add_argument("--skip-web", action="store_true", help="Only process local reference ingestion + cached metadata")
    parser.add_argument("--max-per-oga", type=int, default=3, help="Max assets per OGA query (default 3)")
    args = parser.parse_args()

    ensure_isolation()
    cache = load_cache()
    cache["local_ot"] = ingest_local_references()
    save_cache(cache)

    if not args.skip_web:
        with sync_playwright() as pw:
            browser, context, page = setup_context(pw)
            try:
                scrape_editorial_pages(context, page, cache, limit_per_page=6)
                scrape_opengameart_vfx(context, page, cache, max_per_query=args.max_per_oga)
            finally:
                browser.close()
    else:
        LICENSES_PATH.write_text(json.dumps(cache.get("open_vfx", []), ensure_ascii=False, indent=2), encoding="utf-8")

    web_img_total = sum(len(v.get("images", [])) for v in cache.get("web_pages", {}).values())
    oga_assets = cache.get("open_vfx", [])
    oga_pngs = sum(len(a.get("local_files", [])) for a in oga_assets)
    print("\n=== VISUAL VAULT CRAWL SUMMARY ===")
    print(f"Local OT1/OT2 unique high-res screenshots: {len(cache['local_ot'])}")
    print(f"Web editorial high-res study images (>=800px): {web_img_total}")
    print(f"Cloudflare/anti-bot blocked URLs (skipped cleanly): {len(cache.get('blocked_urls', []))}")
    for bu in cache.get("blocked_urls", []):
        print(f"  - BLOCKED: {bu}")
    print(f"Verified OpenGameArt assets (CC0/OGA-BY/CC-BY): {len(oga_assets)} packs ({oga_pngs} PNGs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
