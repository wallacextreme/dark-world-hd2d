"""Automated CC0 / OGA-BY / CC-BY Pixel Art Asset Hunter via Playwright.

Strictly isolated inside:
  references/cc0_asset_hunt/
    - .gdignore
    - hunt_cache.json
    - previews/<slug>_preview.png
    - downloads/<category>/<slug>/...
    - sheets/

Never modifies Godot production folders (scenes/, scripts/, autoload/, resources/, assets/).
Never bypasses anti-bot/CAPTCHA/Cloudflare gates.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import re
import sys
import time
import urllib.parse
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageSequence
from playwright.sync_api import BrowserContext, Page, Response, sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "references"
OUT_DIR = REFS_DIR / "cc0_asset_hunt"
PREVIEWS_DIR = OUT_DIR / "previews"
DOWNLOADS_DIR = OUT_DIR / "downloads"
SHEETS_DIR = OUT_DIR / "sheets"
CACHE_PATH = OUT_DIR / "hunt_cache.json"

MAX_FILE_BYTES = 25 * 1024 * 1024  # 25 MB direct download cap
MAX_EXTRACT_BYTES = 80 * 1024 * 1024  # 80 MB extracted cap
MAX_EXTRACT_FILES = 500

DESKTOP_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

BLOCKED_HOST_SUBSTRINGS = (
    "googlesyndication",
    "doubleclick",
    "google-analytics",
    "googletagmanager",
    "facebook.net",
    "criteo",
    "taboola",
    "outbrain",
    "quantserve",
    "scorecardresearch",
    "hotjar",
    "amazon-adsystem",
    "adnxs",
    "onetrust",
    "cookielaw",
    "pubmatic",
    "rubiconproject",
)

ANTIBOT_MARKERS = (
    "just a moment",
    "cf-challenge",
    "__cf_chl_rt_tk",
    "challenges.cloudflare.com",
    "verify you are human",
    "g-recaptcha",
    "hcaptcha",
)

OGA_BASE_TEMPLATE = (
    "https://opengameart.org/art-search-advanced"
    "?keys={query}"
    "&field_art_type_tid%5B%5D=9"
    "&field_art_licenses_tid%5B%5D=4"
    "&field_art_licenses_tid%5B%5D=10310"
    "&field_art_licenses_tid%5B%5D=31772"
    "&field_art_licenses_tid%5B%5D=17981"
    "&field_art_licenses_tid%5B%5D=2"
    "&sort_by=score&sort_order=DESC"
)

OGA_MONSTER_QUERIES = [
    "RPG boss",
    "monster sheet",
    "battler",
    "dragon sprite",
    "demon sprite",
    "golem sprite",
    "slime sprite",
    "fantasy enemy",
]

OGA_VFX_QUERIES = [
    "pixel fx",
    "spell effect",
    "explosion pixel",
    "slash effect",
    "lightning pixel",
    "magic effect",
    "fireball pixel",
]

ITCH_URLS = [
    ("https://itch.io/game-assets/free/tag-cc0/tag-pixel-art", "monsters_bosses"),
    ("https://itch.io/game-assets/free/tag-cc0/tag-characters", "monsters_bosses"),
    ("https://itch.io/game-assets/free/tag-boss-battle/tag-pixel-art", "monsters_bosses"),
    ("https://itch.io/game-assets/free/tag-spells/tag-vfx", "vfx_spells"),
    ("https://itch.io/game-assets/free/tag-magic/tag-pixel-art", "vfx_spells"),
]

KENNEY_CURATED = [
    ("particle-pack", "vfx_spells"),
    ("smoke-particles", "vfx_spells"),
    ("splat-pack", "vfx_spells"),
    ("pixel-shmup", "vfx_spells"),
    ("tiny-dungeon", "monsters_bosses"),
    ("tiny-battle", "monsters_bosses"),
    ("roguelike-characters", "monsters_bosses"),
    ("roguelike-rpg-pack", "monsters_bosses"),
    ("micro-roguelike", "monsters_bosses"),
    ("1-bit-pack", "monsters_bosses"),
    ("rpg-urban-kit", "monsters_bosses"),
    ("fantasy-ui-borders", "vfx_spells"),
]

LICENSE_PRIORITY = [
    "CC0",
    "OGA-BY 4.0",
    "OGA-BY 3.0",
    "CC-BY 4.0",
    "CC-BY 3.0",
]


def ensure_isolation() -> None:
    """Create all isolated directories and empty .gdignore markers."""
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    refs_gd = REFS_DIR / ".gdignore"
    if not refs_gd.exists():
        refs_gd.write_text("", encoding="utf-8")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hunt_gd = OUT_DIR / ".gdignore"
    if not hunt_gd.exists():
        hunt_gd.write_text("", encoding="utf-8")

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    (DOWNLOADS_DIR / "monsters_bosses").mkdir(parents=True, exist_ok=True)
    (DOWNLOADS_DIR / "vfx_spells").mkdir(parents=True, exist_ok=True)
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str, max_len: int = 64) -> str:
    s = urllib.parse.unquote(str(text)).strip().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        s = "asset"
    return s[:max_len].strip("_")


def clean_url(url: str) -> str:
    """Strip tracking UTM query parameters for canonical URLs."""
    if not url:
        return ""
    parsed = urllib.parse.urlsplit(url.strip())
    if not parsed.query:
        return url.strip()
    qs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    filtered = [(k, v) for k, v in qs if not k.lower().startswith("utm_")]
    new_query = urllib.parse.urlencode(filtered)
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, ""))


def polite_sleep(min_s: float = 0.8, max_s: float = 1.2) -> None:
    time.sleep(random.uniform(min_s, max_s))


def load_cache(refresh: bool = False) -> dict[str, Any]:
    if not refresh and CACHE_PATH.exists():
        try:
            data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "packs" in data:
                data.setdefault("blocked_sources", [])
                data.setdefault("rejected_early", [])
                return data
        except Exception:
            pass
    return {
        "updated_at": "",
        "packs": {},
        "blocked_sources": [],
        "rejected_early": [],
    }


def save_cache(cache: dict[str, Any]) -> None:
    cache["updated_at"] = datetime.now(timezone.utc).isoformat()
    CACHE_PATH.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")


def detect_antibot(resp: Response | None, page: Page) -> str | None:
    status = resp.status if resp else 0
    url_l = (page.url or "").lower()
    try:
        title_l = (page.title() or "").lower()
    except Exception:
        title_l = ""
    try:
        html_sample = (page.content() or "")[:4000].lower()
    except Exception:
        html_sample = ""

    combined = f"{url_l} {title_l} {html_sample}"
    for marker in ANTIBOT_MARKERS:
        if marker in combined:
            if status in (403, 429, 503) or "cf-challenge" in combined or "__cf_chl_rt_tk" in combined or "just a moment" in title_l:
                return f"cloudflare_or_antibot_gate (status={status}, marker={marker})"
    if status in (403, 429, 503):
        return f"http_blocked_status_{status}"
    return None


def goto_with_retry(page: Page, url: str, max_retries: int = 2, timeout_ms: int = 25000) -> tuple[Response | None, str | None]:
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            resp = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            antibot = detect_antibot(resp, page)
            if antibot:
                return resp, antibot
            return resp, None
        except Exception as exc:
            last_err = exc
            if attempt < max_retries:
                time.sleep(1.2 * (attempt + 1))
    return None, f"navigation_error: {last_err}"


def evaluate_license(raw_licenses: list[str], description: str = "") -> dict[str, Any]:
    """Strictly verify CC0 / OGA-BY / CC-BY and reject NC / ND / All Rights Reserved."""
    desc_l = (description or "").lower()
    raw_joined = " | ".join(raw_licenses).lower()

    # Check explicit prohibitive clauses in description or license labels
    nc_patterns = (
        r"\bnon-?commercial\b",
        r"\bcc[\s-]*by[\s-]*nc\b",
        r"\ball rights reserved\b",
        r"\bno derivatives\b",
        r"\bcc[\s-]*by[\s-]*nd\b",
        r"\bpersonal use only\b",
        r"\bnot for commercial\b",
    )
    # Only flag NC/ND if it appears as an actual restriction (not "not non-commercial")
    for pat in nc_patterns:
        if re.search(pat, raw_joined):
            return {
                "approved": False,
                "normalized": None,
                "raw": raw_licenses,
                "reason": f"restrictive_license_label ({pat})",
            }
        # Scan description carefully
        m = re.search(pat, desc_l)
        if m:
            snippet = desc_l[max(0, m.start() - 35): min(len(desc_l), m.end() + 25)]
            if (
                "no non-commercial" not in snippet
                and "not non-commercial" not in snippet
                and "commercial or non-commercial" not in snippet
                and "commercial and non-commercial" not in snippet
            ):
                return {
                    "approved": False,
                    "normalized": None,
                    "raw": raw_licenses,
                    "reason": f"restrictive_description_clause ({snippet.strip()})",
                }

    normalized_set: list[str] = []
    for item in raw_licenses:
        t = item.strip().upper()
        if not t:
            continue
        if "CC0" in t or "PUBLIC DOMAIN" in t or "ZERO/1.0" in t:
            normalized_set.append("CC0")
        elif "OGA-BY" in t and "4.0" in t:
            normalized_set.append("OGA-BY 4.0")
        elif "OGA-BY" in t:
            normalized_set.append("OGA-BY 3.0")
        elif "CC-BY-SA" in t or "BY-SA" in t:
            normalized_set.append("CC-BY-SA")
        elif "CC-BY" in t and "4.0" in t and "NC" not in t and "ND" not in t:
            normalized_set.append("CC-BY 4.0")
        elif ("CC-BY" in t or "BY 3.0" in t) and "NC" not in t and "ND" not in t:
            normalized_set.append("CC-BY 3.0")
        elif "GPL" in t:
            normalized_set.append("GPL")

    for prio in LICENSE_PRIORITY:
        if prio in normalized_set:
            return {
                "approved": True,
                "normalized": prio,
                "all_normalized": sorted(set(normalized_set)),
                "raw": raw_licenses,
                "reason": "verified_open_commercial_license",
            }

    if any(x in normalized_set for x in ("CC-BY-SA", "GPL")):
        return {
            "approved": False,
            "normalized": None,
            "all_normalized": sorted(set(normalized_set)),
            "raw": raw_licenses,
            "reason": f"copyleft_only ({', '.join(sorted(set(normalized_set)))})",
        }

    return {
        "approved": False,
        "normalized": None,
        "all_normalized": sorted(set(normalized_set)),
        "raw": raw_licenses,
        "reason": "missing_or_ambiguous_license",
    }


def save_preview_as_png(ctx: BrowserContext, url: str, dest_path: Path) -> bool:
    """Download preview image via Playwright request context and normalize to PNG."""
    if not url:
        return False
    try:
        resp = ctx.request.get(url, timeout=20000)
        if not resp.ok:
            return False
        data = resp.body()
        if not data or len(data) > MAX_FILE_BYTES:
            return False
        with Image.open(io.BytesIO(data)) as im:
            if getattr(im, "is_animated", False):
                frames = list(ImageSequence.Iterator(im))
                chosen = frames[min(len(frames) // 2, len(frames) - 1)] if frames else im
                out_im = chosen.convert("RGBA")
            else:
                out_im = im.convert("RGBA")
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            out_im.save(dest_path, format="PNG")
        return True
    except Exception:
        return False


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> tuple[list[str], list[str]]:
    """Extract ZIP with strict zip-slip protection, size/count caps, and LICENSE scanning."""
    extracted_files: list[str] = []
    license_notes: list[str] = []
    dest_resolved = dest_dir.resolve()
    total_size = 0
    count = 0

    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = info.filename.replace("\\", "/")
            if name.startswith("__MACOSX/") or name.endswith(".DS_Store"):
                continue
            if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
                raise RuntimeError(f"Zip-slip blocked (absolute path): {name}")
            target = (dest_dir / name).resolve()
            if not str(target).startswith(str(dest_resolved) + os.sep) and target != dest_resolved:
                raise RuntimeError(f"Zip-slip blocked (path escape): {name}")

            count += 1
            if count > MAX_EXTRACT_FILES:
                break
            total_size += info.file_size
            if total_size > MAX_EXTRACT_BYTES:
                break

            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, open(target, "wb") as dst:
                dst.write(src.read())
            rel = str(target.relative_to(ROOT)).replace("\\", "/")
            extracted_files.append(rel)

            base_lower = target.name.lower()
            if any(k in base_lower for k in ("license", "readme", "credit")) and target.suffix.lower() in (".txt", ".md", ""):
                try:
                    txt = target.read_text(encoding="utf-8", errors="ignore")[:1000]
                    license_notes.append(f"{target.name}: {txt.strip()[:240]}")
                except Exception:
                    pass

    return extracted_files, license_notes


def check_extracted_license_notes(notes: list[str]) -> str | None:
    joined = " ".join(notes).lower()
    for bad in ("non-commercial", "noncommercial", "all rights reserved", "cc-by-nc", "by-nc"):
        if bad in joined and "not non-commercial" not in joined:
            return bad
    return None


def download_file_via_request(ctx: BrowserContext, url: str, dest_path: Path) -> tuple[bool, str]:
    try:
        resp = ctx.request.get(url, timeout=30000)
        if not resp.ok:
            return False, f"http_{resp.status}"
        cl = resp.headers.get("content-length")
        if cl and int(cl) > MAX_FILE_BYTES:
            return False, f"exceeds_25mb ({cl} bytes)"
        data = resp.body()
        if len(data) > MAX_FILE_BYTES:
            return False, f"exceeds_25mb ({len(data)} bytes)"
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_bytes(data)
        return True, "ok"
    except Exception as exc:
        return False, str(exc)


def record_blocked(cache: dict[str, Any], url: str, source: str, reason: str) -> None:
    existing = {b["url"] for b in cache["blocked_sources"]}
    if url not in existing:
        cache["blocked_sources"].append(
            {
                "url": url,
                "source": source,
                "reason": reason,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )


def record_early_rejection(cache: dict[str, Any], item: dict[str, Any], reason: str) -> None:
    existing = {r["url"] for r in cache["rejected_early"]}
    if item["url"] not in existing:
        cache["rejected_early"].append(
            {
                "title": item.get("title", ""),
                "url": item["url"],
                "source": item.get("source", ""),
                "category": item.get("category", ""),
                "raw_licenses": item.get("raw_licenses", []),
                "reason": reason,
            }
        )


def is_offtopic_oga(title: str, tags: list[str], desc: str, category: str) -> str | None:
    """Filter out obvious non-monster/non-VFX noise (e.g., pure GUI, music, pure background)."""
    tl = title.lower()
    tag_s = " ".join(tags).lower()
    if any(w in tl for w in ("parallax", "background", "music", "soundtrack", "font", "portrait pack", "ui pack", "gui ", "tileset only")):
        if not any(k in tl for k in ("monster", "boss", "enemy", "dragon", "demon", "golem", "slime", "fx", "vfx", "spell", "explosion", "slash", "magic", "particle", "fireball")):
            return "offtopic_non_creature_non_vfx"
    if category == "vfx_spells" and "background" in tag_s and not any(k in tl + " " + tag_s for k in ("fx", "vfx", "effect", "spell", "magic", "explosion", "fire", "lightning", "slash", "particle", "aura", "laser", "beam")):
        return "offtopic_background"
    return None


def scrape_opengameart(
    ctx: BrowserContext,
    page: Page,
    cache: dict[str, Any],
    category_filter: str,
    max_per_query: int,
    limit: int,
    no_download: bool,
) -> int:
    """Scrape OpenGameArt.org 2D Art with CC0/OGA-BY/CC-BY filters."""
    query_plan: list[tuple[str, str]] = []
    if category_filter in ("all", "monsters_bosses"):
        query_plan.extend((q, "monsters_bosses") for q in OGA_MONSTER_QUERIES)
    if category_filter in ("all", "vfx_spells"):
        query_plan.extend((q, "vfx_spells") for q in OGA_VFX_QUERIES)

    candidates: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for query, cat in query_plan:
        search_url = OGA_BASE_TEMPLATE.format(query=urllib.parse.quote_plus(query))
        print(f"[OGA] Searching ({cat}): {query!r}")
        _, err = goto_with_retry(page, search_url)
        if err:
            print(f"  [WARN] Search failed: {err}")
            if "antibot" in err:
                record_blocked(cache, search_url, "opengameart", err)
                save_cache(cache)
                break
            continue

        rows = page.eval_on_selector_all(
            ".view-art .views-row",
            """els => els.map(e => ({
                title: e.querySelector('.art-preview-title a')?.textContent?.trim() || '',
                href: e.querySelector('.art-preview-title a')?.href || '',
                thumb: e.querySelector('img')?.src || ''
            }))""",
        )
        added_this_q = 0
        for row in rows:
            href = clean_url(row.get("href", ""))
            if not href or href in seen_urls:
                continue
            seen_urls.add(href)
            candidates.append(
                {
                    "title": row.get("title", ""),
                    "url": href,
                    "thumb": row.get("thumb", ""),
                    "category": cat,
                    "query": query,
                }
            )
            added_this_q += 1
            if added_this_q >= max_per_query:
                break
        polite_sleep()
        if limit > 0 and len(candidates) >= limit * 2:
            break

    processed = 0
    for cand in candidates:
        if limit > 0 and processed >= limit:
            break
        url = cand["url"]
        if url in cache["packs"] and not no_download:
            pack = cache["packs"][url]
            if pack.get("preview_local") and (Path(ROOT / pack["preview_local"]).exists()):
                processed += 1
                continue

        print(f"[OGA] Inspecting: {cand['title']} -> {url}")
        _, err = goto_with_retry(page, url)
        if err:
            print(f"  [WARN] Detail failed: {err}")
            if "antibot" in err:
                record_blocked(cache, url, "opengameart", err)
                save_cache(cache)
                break
            continue

        detail = page.evaluate(
            """() => ({
                title: document.querySelector('h2[property="dc:title"], #page-title, .field-name-title')?.textContent?.trim() || '',
                author: document.querySelector('.field-name-author .username, .username')?.textContent?.trim() || 'Unknown',
                licenses: Array.from(document.querySelectorAll('.field-name-field-art-licenses .license-name')).map(x => x.textContent.trim()),
                files: Array.from(document.querySelectorAll('.field-name-field-art-files a')).map(a => ({name: a.textContent.trim(), href: a.href})),
                previews: Array.from(document.querySelectorAll('.field-name-field-art-preview a[href], .field-name-field-art-preview img')).map(el => el.href || el.src),
                tags: Array.from(document.querySelectorAll('.field-name-field-art-tags a')).map(a => a.textContent.trim()),
                desc: document.querySelector('.field-name-body')?.innerText?.trim() || ''
            })"""
        )

        title = detail["title"] or cand["title"]
        raw_licenses = list(dict.fromkeys([x for x in detail.get("licenses", []) if x]))
        lic_eval = evaluate_license(raw_licenses, detail.get("desc", ""))
        if not lic_eval["approved"]:
            print(f"  [REJECT-LIC] {title}: {lic_eval['reason']}")
            record_early_rejection(
                cache,
                {"title": title, "url": url, "source": "opengameart", "category": cand["category"], "raw_licenses": raw_licenses},
                lic_eval["reason"],
            )
            save_cache(cache)
            polite_sleep()
            continue

        offtopic_reason = is_offtopic_oga(title, detail.get("tags", []), detail.get("desc", ""), cand["category"])
        if offtopic_reason:
            print(f"  [SKIP-TOPIC] {title}: {offtopic_reason}")
            record_early_rejection(
                cache,
                {"title": title, "url": url, "source": "opengameart", "category": cand["category"], "raw_licenses": raw_licenses},
                offtopic_reason,
            )
            save_cache(cache)
            polite_sleep()
            continue

        slug = slugify(f"oga_{title}")
        preview_candidates = [p for p in detail.get("previews", []) if p and re.search(r"\.(png|gif|jpg|jpeg|webp)(\?|$)", p, re.I)]
        if cand.get("thumb"):
            preview_candidates.append(cand["thumb"])
        # Prefer full-res non-thumbnail preview
        preview_candidates.sort(key=lambda u: ("styles/thumbnail" in u or "styles/medium" in u, ".gif" in u.lower()))

        preview_rel = ""
        preview_dest = PREVIEWS_DIR / f"{slug}_preview.png"
        for p_url in preview_candidates[:3]:
            if save_preview_as_png(ctx, p_url, preview_dest):
                preview_rel = str(preview_dest.relative_to(ROOT)).replace("\\", "/")
                break

        downloaded_files: list[str] = []
        extracted_files: list[str] = []
        license_notes: list[str] = []
        download_errors: list[str] = []

        if not no_download:
            pack_dir = DOWNLOADS_DIR / cand["category"] / slug
            for f_obj in detail.get("files", []):
                f_url = f_obj.get("href", "")
                f_name = Path(urllib.parse.urlsplit(f_url).path).name or slugify(f_obj.get("name", "file"))
                ext = Path(f_name).suffix.lower()
                if ext not in (".png", ".zip"):
                    continue
                dest_file = pack_dir / f_name
                if not dest_file.exists():
                    ok, msg = download_file_via_request(ctx, f_url, dest_file)
                    if not ok:
                        download_errors.append(f"{f_name}: {msg}")
                        continue
                downloaded_files.append(str(dest_file.relative_to(ROOT)).replace("\\", "/"))
                if ext == ".zip":
                    try:
                        ext_list, notes = safe_extract_zip(dest_file, pack_dir)
                        extracted_files.extend(ext_list)
                        license_notes.extend(notes)
                    except Exception as zerr:
                        download_errors.append(f"zip_extract_error({f_name}): {zerr}")

        # Post-extraction license check inside LICENSE/README files
        bad_note = check_extracted_license_notes(license_notes)
        if bad_note:
            print(f"  [REJECT-TXT] {title}: found {bad_note!r} inside extracted docs")
            record_early_rejection(
                cache,
                {"title": title, "url": url, "source": "opengameart", "category": cand["category"], "raw_licenses": raw_licenses},
                f"restrictive_extracted_doc ({bad_note})",
            )
            save_cache(cache)
            polite_sleep()
            continue

        cache["packs"][url] = {
            "id": slug,
            "source": "OpenGameArt",
            "category": cand["category"],
            "query": cand["query"],
            "title": title,
            "author": detail.get("author", "Unknown"),
            "url": url,
            "license": lic_eval["normalized"],
            "raw_licenses": raw_licenses,
            "tags": detail.get("tags", []),
            "description": detail.get("desc", "")[:800],
            "files": detail.get("files", []),
            "download_mode": "direct" if (downloaded_files or extracted_files) else "manual",
            "preview_local": preview_rel,
            "downloaded_files": downloaded_files,
            "extracted_files": extracted_files,
            "license_notes": license_notes,
            "download_errors": download_errors,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        save_cache(cache)
        processed += 1
        polite_sleep()

    return processed


def scrape_itch(
    ctx: BrowserContext,
    page: Page,
    cache: dict[str, Any],
    category_filter: str,
    limit: int,
) -> int:
    """Attempt itch.io CC0 tag listings; abort cleanly if Cloudflare Turnstile appears."""
    processed = 0
    for url, cat in ITCH_URLS:
        if category_filter != "all" and cat != category_filter:
            continue
        if limit > 0 and processed >= limit:
            break
        print(f"[itch.io] Checking: {url}")
        _, err = goto_with_retry(page, url, max_retries=0)
        if err:
            print(f"  [BLOCKED] {url} -> {err} (stopping direct itch.io crawl without bypass)")
            record_blocked(cache, url, "itch.io", err)
            save_cache(cache)
            break

        cards = page.eval_on_selector_all(
            ".game_cell",
            """els => els.slice(0, 10).map(e => ({
                title: e.querySelector('.game_title a.title')?.textContent?.trim() || '',
                href: e.querySelector('.game_title a.title')?.href || '',
                author: e.querySelector('.game_author a')?.textContent?.trim() || '',
                thumb: e.querySelector('.game_thumb img')?.src || ''
            }))""",
        )
        for c in cards:
            if limit > 0 and processed >= limit:
                break
            c_url = clean_url(c.get("href", ""))
            if not c_url or c_url in cache["packs"]:
                continue
            _, derr = goto_with_retry(page, c_url, max_retries=0)
            if derr:
                record_blocked(cache, c_url, "itch.io", derr)
                save_cache(cache)
                return processed
            detail = page.evaluate(
                """() => ({
                    desc: document.querySelector('.formatted_description')?.innerText || '',
                    meta: document.querySelector('.game_info_panel_widget')?.innerText || '',
                    imgs: Array.from(document.querySelectorAll('.screenshot_list img, .header img')).map(i => i.src)
                })"""
            )
            lic_eval = evaluate_license([], f"{detail.get('meta', '')}\n{detail.get('desc', '')}")
            if not lic_eval["approved"]:
                record_early_rejection(
                    cache,
                    {"title": c["title"], "url": c_url, "source": "itch.io", "category": cat, "raw_licenses": []},
                    lic_eval["reason"],
                )
                save_cache(cache)
                continue
            slug = slugify(f"itch_{c['title']}")
            p_dest = PREVIEWS_DIR / f"{slug}_preview.png"
            p_rel = ""
            for img_url in detail.get("imgs", []) + ([c["thumb"]] if c.get("thumb") else []):
                if save_preview_as_png(ctx, img_url, p_dest):
                    p_rel = str(p_dest.relative_to(ROOT)).replace("\\", "/")
                    break
            cache["packs"][c_url] = {
                "id": slug,
                "source": "itch.io",
                "category": cat,
                "query": url,
                "title": c["title"],
                "author": c.get("author", "Unknown"),
                "url": c_url,
                "license": lic_eval["normalized"],
                "raw_licenses": [lic_eval["normalized"]],
                "tags": ["itch.io", "cc0"],
                "description": detail.get("desc", "")[:800],
                "files": [],
                "download_mode": "manual",
                "preview_local": p_rel,
                "downloaded_files": [],
                "extracted_files": [],
                "license_notes": [],
                "download_errors": [],
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            }
            save_cache(cache)
            processed += 1
            polite_sleep()
    return processed


def scrape_kenney(
    ctx: BrowserContext,
    page: Page,
    cache: dict[str, Any],
    category_filter: str,
    limit: int,
    no_download: bool,
) -> int:
    """Scrape 100% CC0 packs from Kenney.nl with Playwright download triggers."""
    targets: list[tuple[str, str]] = []
    for k_slug, cat in KENNEY_CURATED:
        if category_filter != "all" and cat != category_filter:
            continue
        targets.append((f"https://kenney.nl/assets/{k_slug}", cat))

    # Also scan Kenney tag:pixel to catch any extra RPG/effect packs
    for list_url in ("https://kenney.nl/assets/tag:pixel",):
        _, err = goto_with_retry(page, list_url)
        if not err:
            found = page.eval_on_selector_all(
                "div.asset a[href*='/assets/']",
                """els => els.map(a => a.href).filter(h => !h.includes('category:') && !h.includes('tag:') && !h.includes('series:'))""",
            )
            existing_urls = {u for u, _ in targets}
            for h in found:
                hu = clean_url(h)
                if hu in existing_urls:
                    continue
                hl = hu.lower()
                if any(w in hl for w in ("particle", "smoke", "splat", "effect", "magic", "rpg", "dungeon", "roguelike", "monster", "battle", "character")):
                    cat = "vfx_spells" if any(w in hl for w in ("particle", "smoke", "splat", "effect", "magic")) else "monsters_bosses"
                    if category_filter in ("all", cat):
                        targets.append((hu, cat))
                        existing_urls.add(hu)
        polite_sleep()

    processed = 0
    for url, cat in targets:
        if limit > 0 and processed >= limit:
            break
        if url in cache["packs"] and not no_download:
            pack = cache["packs"][url]
            if pack.get("extracted_files") or pack.get("downloaded_files"):
                processed += 1
                continue

        print(f"[Kenney] Inspecting: {url}")
        _, err = goto_with_retry(page, url)
        if err:
            print(f"  [WARN] Kenney failed: {err}")
            continue

        detail = page.evaluate(
            """() => ({
                title: document.querySelector('h1')?.textContent?.trim() || '',
                body: document.body.innerText || '',
                imgs: Array.from(document.querySelectorAll('img')).map(i => i.src).filter(s => s.includes('/media/pages/assets/'))
            })"""
        )
        title = detail["title"] or url.rsplit("/", 1)[-1]
        if "cc0" not in detail.get("body", "").lower():
            record_early_rejection(
                cache,
                {"title": title, "url": url, "source": "Kenney.nl", "category": cat, "raw_licenses": []},
                "missing_cc0_confirmation",
            )
            save_cache(cache)
            continue

        slug = slugify(f"kenney_{title}")
        preview_dest = PREVIEWS_DIR / f"{slug}_preview.png"
        preview_rel = ""
        imgs = sorted(detail.get("imgs", []), key=lambda s: ("preview" not in s.lower(), "sample" not in s.lower()))
        for img_url in imgs[:3]:
            if save_preview_as_png(ctx, img_url, preview_dest):
                preview_rel = str(preview_dest.relative_to(ROOT)).replace("\\", "/")
                break

        downloaded_files: list[str] = []
        extracted_files: list[str] = []
        license_notes: list[str] = []
        download_errors: list[str] = []

        if not no_download:
            pack_dir = DOWNLOADS_DIR / cat / slug
            pack_dir.mkdir(parents=True, exist_ok=True)
            zip_dest = pack_dir / f"{slug}.zip"
            if not zip_dest.exists():
                try:
                    dl_trigger = page.locator("a[href='#inline-download']").first
                    if dl_trigger.count() > 0:
                        dl_trigger.click()
                    donate_btn = page.locator("#donate-text").first
                    donate_btn.wait_for(state="visible", timeout=8000)
                    with page.expect_download(timeout=45000) as dl_info:
                        donate_btn.click()
                    dl = dl_info.value
                    dl.save_as(str(zip_dest))
                except Exception as dl_err:
                    download_errors.append(f"kenney_download_error: {dl_err}")

            if zip_dest.exists():
                if zip_dest.stat().st_size > MAX_FILE_BYTES:
                    download_errors.append(f"exceeds_25mb ({zip_dest.stat().st_size} bytes)")
                    zip_dest.unlink(missing_ok=True)
                else:
                    downloaded_files.append(str(zip_dest.relative_to(ROOT)).replace("\\", "/"))
                    try:
                        ext_list, notes = safe_extract_zip(zip_dest, pack_dir)
                        extracted_files.extend(ext_list)
                        license_notes.extend(notes)
                    except Exception as zerr:
                        download_errors.append(f"zip_extract_error: {zerr}")

        cache["packs"][url] = {
            "id": slug,
            "source": "Kenney.nl",
            "category": cat,
            "query": "kenney_cc0",
            "title": title,
            "author": "Kenney",
            "url": url,
            "license": "CC0",
            "raw_licenses": ["CC0 1.0 Universal (Kenney)"],
            "tags": ["cc0", "kenney", cat],
            "description": detail.get("body", "")[:600],
            "files": [{"name": f"{slug}.zip", "href": url}],
            "download_mode": "direct" if extracted_files else "manual",
            "preview_local": preview_rel,
            "downloaded_files": downloaded_files,
            "extracted_files": extracted_files,
            "license_notes": license_notes,
            "download_errors": download_errors,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        save_cache(cache)
        processed += 1
        polite_sleep()

    return processed


def scrape_assethoard(
    ctx: BrowserContext,
    page: Page,
    cache: dict[str, Any],
    category_filter: str,
    limit: int,
) -> int:
    """Scrape verified CC0/CC-BY pixel-art cards from AssetHoard (including itch.io CC0 links)."""
    urls = [
        "https://assethoard.com/free-game-assets/pixel-art",
        "https://assethoard.com/free-game-assets/cc0",
    ]
    processed = 0
    seen_ext: set[str] = set(cache["packs"].keys())

    for list_url in urls:
        if limit > 0 and processed >= limit:
            break
        print(f"[AssetHoard] Scanning: {list_url}")
        _, err = goto_with_retry(page, list_url)
        if err:
            print(f"  [WARN] AssetHoard failed: {err}")
            continue

        cards = page.eval_on_selector_all(
            "article.asset-card",
            """els => els.map(c => {
                const lines = (c.innerText || '').split(/\\n+/).map(s => s.trim()).filter(Boolean);
                const links = Array.from(c.querySelectorAll('a')).map(a => ({t: a.textContent.trim(), h: a.href}));
                const licLink = links.find(l => l.h.includes('creativecommons.org'));
                const extLink = links.find(l => !l.h.includes('creativecommons.org'));
                return {
                    lines,
                    licText: licLink ? licLink.t : '',
                    licUrl: licLink ? licLink.h : '',
                    extUrl: extLink ? extLink.h : '',
                    img: c.querySelector('img')?.src || ''
                };
            })""",
        )

        for card in cards:
            if limit > 0 and processed >= limit:
                break
            ext_url = clean_url(card.get("extUrl", ""))
            if not ext_url or ext_url in seen_ext:
                continue
            lines = card.get("lines", [])
            title = lines[1] if len(lines) > 1 else (lines[0] if lines else "")
            if not title:
                continue

            text_blob = " ".join(lines).lower()
            if "pixel-art" not in text_blob and "pixel" not in text_blob:
                continue

            is_vfx = any(k in text_blob for k in ("vfx", "fx", "spell", "magic", "explosion", "slash", "particle", "smoke", "fire", "effect", "bullet", "shmup"))
            is_monster = any(k in text_blob for k in ("monster", "boss", "enemy", "enemies", "dragon", "demon", "skeleton", "slime", "dungeon", "character", "knight", "rpg", "sprite", "battler", "creature", "roguelike"))
            if not is_vfx and not is_monster:
                continue

            cat = "vfx_spells" if (is_vfx and not ("dungeon" in text_blob or "monster" in text_blob or "character" in text_blob)) else "monsters_bosses"
            if category_filter != "all" and cat != category_filter:
                continue

            lic_eval = evaluate_license([card.get("licText", ""), card.get("licUrl", "")], text_blob)
            if not lic_eval["approved"]:
                record_early_rejection(
                    cache,
                    {"title": title, "url": ext_url, "source": "AssetHoard", "category": cat, "raw_licenses": [card.get("licText", "")]},
                    lic_eval["reason"],
                )
                save_cache(cache)
                continue

            author = "Unknown"
            for ln in lines:
                if ln.lower().startswith("by "):
                    author = ln[3:].strip()
                    break

            slug = slugify(f"ah_{title}")
            p_dest = PREVIEWS_DIR / f"{slug}_preview.png"
            p_rel = ""
            if card.get("img") and save_preview_as_png(ctx, card["img"], p_dest):
                p_rel = str(p_dest.relative_to(ROOT)).replace("\\", "/")

            cache["packs"][ext_url] = {
                "id": slug,
                "source": f"AssetHoard ({lines[0] if lines else 'external'})",
                "category": cat,
                "query": list_url,
                "title": title,
                "author": author,
                "url": ext_url,
                "license": lic_eval["normalized"],
                "raw_licenses": [card.get("licText", "")],
                "tags": [ln for ln in lines if len(ln) < 28][:8],
                "description": " | ".join(lines[:6]),
                "files": [],
                "download_mode": "manual",
                "preview_local": p_rel,
                "downloaded_files": [],
                "extracted_files": [],
                "license_notes": [],
                "download_errors": [],
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            }
            seen_ext.add(ext_url)
            save_cache(cache)
            processed += 1
        polite_sleep()

    return processed


def main() -> int:
    parser = argparse.ArgumentParser(description="Hunt CC0/OGA-BY/CC-BY pixel art monsters & VFX via Playwright.")
    parser.add_argument("--limit", type=int, default=0, help="Limit candidates per source (0 = full run).")
    parser.add_argument("--category", choices=["all", "monsters_bosses", "vfx_spells"], default="all")
    parser.add_argument("--max-per-query", type=int, default=6, help="Max results collected per OGA search query.")
    parser.add_argument("--refresh-cache", action="store_true", help="Ignore existing hunt_cache.json.")
    parser.add_argument("--no-download", action="store_true", help="Skip direct zip/png downloads.")
    args = parser.parse_args()

    ensure_isolation()
    cache = load_cache(refresh=args.refresh_cache)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=DESKTOP_UA, accept_downloads=True, viewport={"width": 1366, "height": 900})

        def route_handler(route: Any) -> None:
            u = route.request.url.lower()
            if any(b in u for b in BLOCKED_HOST_SUBSTRINGS):
                route.abort()
            else:
                route.continue_()

        ctx.route("**/*", route_handler)
        page = ctx.new_page()

        oga_n = scrape_opengameart(ctx, page, cache, args.category, args.max_per_query, args.limit, args.no_download)
        itch_n = scrape_itch(ctx, page, cache, args.category, args.limit)
        kenney_n = scrape_kenney(ctx, page, cache, args.category, args.limit, args.no_download)
        ah_n = scrape_assethoard(ctx, page, cache, args.category, args.limit)

        browser.close()

    save_cache(cache)
    total = len(cache["packs"])
    monsters = sum(1 for v in cache["packs"].values() if v.get("category") == "monsters_bosses")
    vfx = sum(1 for v in cache["packs"].values() if v.get("category") == "vfx_spells")
    print("\n=== HUNT SUMMARY ===")
    print(f"Processed this run -> OGA: {oga_n}, itch.io: {itch_n}, Kenney: {kenney_n}, AssetHoard: {ah_n}")
    print(f"Total cached approved-license packs: {total} (monsters_bosses={monsters}, vfx_spells={vfx})")
    print(f"Blocked anti-bot URLs: {len(cache['blocked_sources'])}")
    print(f"Early rejected packs: {len(cache['rejected_early'])}")
    print(f"Cache saved to: {CACHE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
