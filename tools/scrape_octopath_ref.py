"""Playwright reference scraper for Octopath Traveler II wiki (Inventor + Bestiary).

Saves structured study/balancing references strictly isolated inside:
  references/octopath_ref/
    - inventor_items_and_skills.md
    - bestiary_reference.md
    - bestiary_reference.json
    - raw_cache.json
    - images/<slug>.png

Does NOT touch any Godot production folders. Ensures references/.gdignore exists.
"""
from __future__ import annotations

import argparse
import io
import json
import random
import re
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import BrowserContext, Page, Response, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "references"
GDIGNORE_PATH = REFS_DIR / ".gdignore"
OUT_DIR = REFS_DIR / "octopath_ref"
IMG_DIR = OUT_DIR / "images"
CACHE_PATH = OUT_DIR / "raw_cache.json"

INVENTOR_URL = "https://octopathtraveler.fandom.com/wiki/Inventor"
CAT_BOSSES_URL = "https://octopathtraveler.fandom.com/wiki/Category:Octopath_Traveler_II_Bosses"
CAT_ENEMIES_URL = "https://octopathtraveler.fandom.com/wiki/Category:Octopath_Traveler_II_Random_Enemies"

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
    "fandom-ads",
    "nocookie.net",
    "branch.io",
    "onetrust",
    "cookielaw",
)

CAPTCHA_MARKERS = (
    "verify you are human",
    "cf-challenge",
    "challenges.cloudflare.com",
    "g-recaptcha",
    "hcaptcha",
    "captcha",
    "just a moment...",
)

WEAKNESS_CANON = {
    "sword": "Sword",
    "polearm": "Polearm",
    "lance": "Polearm",
    "spear": "Polearm",
    "dagger": "Dagger",
    "knife": "Dagger",
    "axe": "Axe",
    "bow": "Bow",
    "staff": "Staff",
    "staves": "Staff",
    "fire": "Fire",
    "ice": "Ice",
    "lightning": "Lightning",
    "thunder": "Lightning",
    "wind": "Wind",
    "light": "Light",
    "dark": "Dark",
    "shadow": "Dark",
}


class CaptchaBlockedError(RuntimeError):
    """Raised immediately if an anti-bot or CAPTCHA gate is detected."""


def ensure_isolation() -> None:
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    if not GDIGNORE_PATH.exists():
        GDIGNORE_PATH.write_text("", encoding="utf-8")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    s = urllib.parse.unquote(text).strip().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s or "unknown"


def clean_text(text: str) -> str:
    s = re.sub(r"\[\d+\]", "", text or "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_cache() -> dict[str, Any]:
    if CACHE_PATH.exists():
        try:
            data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("categories", {})
                data.setdefault("pages", {})
                return data
        except Exception as exc:
            print(f"[WARN] Failed reading cache, starting fresh: {exc}", file=sys.stderr)
    return {"categories": {}, "pages": {}}


def save_cache(cache: dict[str, Any]) -> None:
    tmp = CACHE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(CACHE_PATH)


def polite_sleep(min_s: float = 0.6, max_s: float = 1.0) -> None:
    time.sleep(random.uniform(min_s, max_s))


def check_for_captcha(page: Page) -> None:
    title = (page.title() or "").lower()
    url = (page.url or "").lower()
    if any(m in title for m in ("just a moment", "attention required", "verify you are human")) or "challenge" in url:
        raise CaptchaBlockedError(f"Anti-bot/CAPTCHA gate detected on {page.url} (title={title!r})")
    has_gate = page.evaluate(
        """() => {
            const body = (document.body?.innerText || '').toLowerCase().slice(0, 2000);
            if (body.includes('verify you are human') || body.includes('checking your browser')) return true;
            if (document.querySelector('#cf-challenge-running, iframe[src*="captcha"], .g-recaptcha, .h-captcha')) return true;
            return false;
        }"""
    )
    if has_gate:
        raise CaptchaBlockedError(f"Anti-bot/CAPTCHA gate DOM marker found on {page.url}")


def goto_with_retry(page: Page, url: str, max_retries: int = 2) -> None:
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            check_for_captcha(page)
            page.wait_for_selector("#mw-content-text", timeout=15000)
            return
        except CaptchaBlockedError:
            raise
        except Exception as exc:
            last_err = exc
            if attempt < max_retries:
                backoff = 1.2 + attempt * 1.0
                print(f"[RETRY {attempt + 1}/{max_retries}] {url} -> {exc} (wait {backoff:.1f}s)")
                time.sleep(backoff)
    raise RuntimeError(f"Failed to load {url} after {max_retries + 1} attempts: {last_err}")


def setup_context(pw: Any) -> tuple[Any, BrowserContext, Page]:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent=DESKTOP_UA,
        viewport={"width": 1366, "height": 900},
        locale="en-US",
    )

    def handle_route(route: Any) -> None:
        req = route.request
        url_l = req.url.lower()
        if req.resource_type in ("font", "media", "websocket"):
            route.abort()
            return
        if any(h in url_l for h in BLOCKED_HOST_SUBSTRINGS):
            route.abort()
            return
        route.continue_()

    context.route("**/*", handle_route)
    page = context.new_page()
    return browser, context, page


def inject_icon_labels_js() -> str:
    """JS executed in-page BEFORE text extraction: replaces icon <img> inside tables/infoboxes/lists with [Label]."""
    return r"""() => {
        const root = document.querySelector('#mw-content-text');
        if (!root) return;

        function cleanLabel(img) {
            const rawAlt = img.getAttribute('alt') || '';
            const rawTitle = img.getAttribute('title') || '';
            const aTitle = img.closest('a')?.getAttribute('title') || '';
            const imgName = img.getAttribute('data-image-name') || '';
            const src = img.getAttribute('data-src') || img.getAttribute('src') || '';
            const filePart = src.split('/').find(p => /\.(png|webp|jpg|jpeg|svg|gif)/i.test(p)) || '';
            let raw = rawAlt || rawTitle || imgName || aTitle || filePart || 'Icon';
            raw = decodeURIComponent(raw)
                .replace(/\.(png|webp|jpg|jpeg|svg|gif).*$/i, '')
                .replace(/[_-]+/g, ' ')
                .replace(/\b(OT2|OTII|OT1|OT|Icon|Weakness|Damage|Sprite)\b/gi, ' ')
                .replace(/\s+/g, ' ')
                .trim();
            if (!raw) raw = 'Icon';
            return '[' + raw + ']';
        }

        // Convert icons in infoboxes, tables, and lists (skip portrait thumbnails & large art >= 48px without icon hints)
        const imgs = Array.from(root.querySelectorAll('img'));
        for (const img of imgs) {
            if (img.classList.contains('pi-image-thumbnail') || img.closest('figure.pi-image')) continue;
            const inTarget = img.closest('aside.portable-infobox, table.wikitable, table.article-table, .mw-parser-output ul, .mw-parser-output ol, .mw-parser-output p');
            if (!inTarget) continue;

            const w = img.naturalWidth || parseInt(img.getAttribute('width') || '0', 10) || 0;
            const h = img.naturalHeight || parseInt(img.getAttribute('height') || '0', 10) || 0;
            const alt = (img.getAttribute('alt') || '') + ' ' + (img.getAttribute('data-image-name') || '') + ' ' + (img.getAttribute('src') || '');
            const looksLikeIcon = (w > 0 && w <= 48 && h > 0 && h <= 48) || /icon|weak|shield|sword|polearm|spear|lance|dagger|axe|bow|staff|fire|ice|lightning|thunder|wind|light|dark|leaf|leaves|xp|exp|jp|locked|blank/i.test(alt);
            if (!looksLikeIcon && img.closest('p')) continue;

            const span = document.createElement('span');
            span.textContent = ' ' + cleanLabel(img) + ' ';
            img.replaceWith(span);
        }
    }"""


def collect_category_members(page: Page, category_url: str, limit: int = 0) -> list[dict[str, str]]:
    members: list[dict[str, str]] = []
    seen_urls: set[str] = set()
    cur_url: str | None = category_url
    page_num = 1

    while cur_url:
        print(f"[CAT] Fetching page {page_num}: {cur_url}")
        goto_with_retry(page, cur_url)
        data = page.evaluate(
            """() => {
                const links = Array.from(document.querySelectorAll('.category-page__members a.category-page__member-link'));
                const items = [];
                for (const a of links) {
                    const href = a.getAttribute('href') || '';
                    const title = (a.textContent || '').trim();
                    if (!href || !title) continue;
                    if (/^\\/wiki\\/(Category|File|Template|Talk|Special|User|Help):/i.test(href)) continue;
                    items.push({ title, url: new URL(href, location.origin).href });
                }
                const nextEl = document.querySelector('a.category-page__pagination-next');
                const nextHref = nextEl ? new URL(nextEl.getAttribute('href'), location.origin).href : null;
                return { items, nextHref };
            }"""
        )
        for it in data["items"]:
            if it["url"] not in seen_urls:
                seen_urls.add(it["url"])
                members.append(it)
                if limit > 0 and len(members) >= limit:
                    return members
        cur_url = data["nextHref"]
        page_num += 1
        if cur_url:
            polite_sleep(0.6, 0.9)
    return members


def extract_page_raw_js() -> str:
    return r"""() => {
        const root = document.querySelector('#mw-content-text');
        if (!root) return { error: 'Missing #mw-content-text' };

        const h1 = document.querySelector('#firstHeading, h1.page-header__title');
        const title = (h1?.textContent || document.title || '').replace(/\s*\|\s*Octopath.*$/i, '').trim();

        // Main thumbnail URL (prefer .pi-image-thumbnail, else infobox img)
        let imageUrl = '';
        const thumbCandidates = [
            document.querySelector('aside.portable-infobox .pi-image-thumbnail'),
            document.querySelector('aside.portable-infobox figure.pi-image img'),
            document.querySelector('.infobox img'),
        ];
        for (const el of thumbCandidates) {
            if (!el) continue;
            const cand = el.getAttribute('data-src') || el.getAttribute('src') || '';
            if (cand && !cand.startsWith('data:image/')) {
                imageUrl = cand;
                break;
            }
        }

        // Infoboxes (capture tabs if multi-variant)
        const infoboxes = [];
        for (const aside of root.querySelectorAll('aside.portable-infobox, table.infobox')) {
            const box = { title: '', rows: [] };
            const hdr = aside.querySelector('.pi-title, caption');
            if (hdr) box.title = hdr.textContent.replace(/\s+/g, ' ').trim();

            if (aside.matches('aside.portable-infobox')) {
                const items = aside.querySelectorAll('.pi-item.pi-data');
                for (const row of items) {
                    const labelEl = row.querySelector('.pi-data-label');
                    const valEl = row.querySelector('.pi-data-value');
                    const tabPanel = row.closest('.wds-tab__content');
                    let tabName = '';
                    if (tabPanel && tabPanel.parentElement) {
                        const panels = Array.from(tabPanel.parentElement.querySelectorAll(':scope > .wds-tab__content'));
                        const idx = panels.indexOf(tabPanel);
                        const tabs = aside.querySelectorAll('.wds-tabs__tab-label');
                        if (idx >= 0 && tabs[idx]) tabName = tabs[idx].textContent.trim();
                    }
                    const label = (labelEl?.textContent || '').replace(/\s+/g, ' ').trim();
                    const value = (valEl?.textContent || '').replace(/\s+/g, ' ').trim();
                    if (label || value) box.rows.push({ tab: tabName, label, value });
                }
            } else {
                for (const tr of aside.querySelectorAll('tr')) {
                    const cells = Array.from(tr.querySelectorAll('th, td')).map(c => c.textContent.replace(/\s+/g, ' ').trim());
                    if (cells.length >= 2) box.rows.push({ tab: '', label: cells[0], value: cells.slice(1).join(' | ') });
                }
            }
            if (box.rows.length > 0 || box.title) infoboxes.push(box);
        }

        // Helper to find nearest preceding heading for any element in .mw-parser-output
        function nearestHeading(el) {
            let cur = el;
            while (cur && cur !== root) {
                let prev = cur.previousElementSibling;
                while (prev) {
                    if (/^H[1-5]$/.test(prev.tagName)) {
                        return prev.textContent.replace(/\[edit\]|\[\]/gi, '').replace(/\s+/g, ' ').trim();
                    }
                    const nestedH = prev.querySelector('h2, h3, h4');
                    if (nestedH) {
                        return nestedH.textContent.replace(/\[edit\]|\[\]/gi, '').replace(/\s+/g, ' ').trim();
                    }
                    prev = prev.previousElementSibling;
                }
                cur = cur.parentElement;
            }
            return '';
        }

        // All wikitables / article-tables
        const tables = [];
        for (const tbl of root.querySelectorAll('table.wikitable, table.article-table')) {
            if (tbl.closest('.navbox, .mbox')) continue;
            const heading = nearestHeading(tbl);
            const rows = [];
            for (const tr of tbl.querySelectorAll('tr')) {
                const cells = [];
                for (const td of tr.querySelectorAll(':scope > th, :scope > td')) {
                    const clone = td.cloneNode(true);
                    clone.querySelectorAll('br').forEach(br => br.replaceWith(' / '));
                    cells.push(clone.textContent.replace(/\s+/g, ' ').trim());
                }
                if (cells.some(c => c.length > 0)) rows.push(cells);
            }
            if (rows.length > 0) tables.push({ heading, rows });
        }

        // Structured sections (headings + paragraphs/lists for Skills/Abilities/Moveset/Notes)
        const sections = [];
        let curSec = { heading: 'Overview', items: [] };
        const parserOut = root.querySelector('.mw-parser-output') || root;
        for (const child of Array.from(parserOut.children)) {
            if (/^H[2-4]$/.test(child.tagName) || (child.classList?.contains('mw-heading'))) {
                const ht = child.textContent.replace(/\[edit\]|\[\]/gi, '').replace(/\s+/g, ' ').trim();
                if (ht) {
                    if (curSec.items.length > 0) sections.push(curSec);
                    curSec = { heading: ht, items: [] };
                }
                continue;
            }
            if (child.tagName === 'UL' || child.tagName === 'OL') {
                for (const li of child.querySelectorAll(':scope > li')) {
                    const txt = li.textContent.replace(/\s+/g, ' ').trim();
                    if (txt) curSec.items.push(txt);
                }
            } else if (child.tagName === 'P') {
                const txt = child.textContent.replace(/\s+/g, ' ').trim();
                if (txt) curSec.items.push(txt);
            }
        }
        if (curSec.items.length > 0) sections.push(curSec);

        return { title, imageUrl, infoboxes, tables, sections };
    }"""


def clean_fandom_image_url(url: str) -> list[str]:
    if not url:
        return []
    clean = re.sub(r"/scale-to-width-down/\d+", "", url)
    candidates = [clean]
    if clean != url:
        candidates.append(url)
    return candidates


def download_image_as_png(context: BrowserContext, image_url: str, slug: str) -> str:
    if not image_url:
        return ""
    out_file = IMG_DIR / f"{slug}.png"
    for cand in clean_fandom_image_url(image_url):
        try:
            resp: Response = context.request.get(cand, timeout=15000)
            if resp.ok:
                raw_bytes = resp.body()
                if not raw_bytes:
                    continue
                im = Image.open(io.BytesIO(raw_bytes))
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA")
                im.save(out_file, format="PNG")
                return f"images/{slug}.png"
        except Exception:
            continue
    return ""


def fetch_and_extract_page(page: Page, url: str) -> dict[str, Any]:
    goto_with_retry(page, url)
    page.evaluate(inject_icon_labels_js())
    raw = page.evaluate(extract_page_raw_js())
    raw["url"] = url
    return raw


def parse_int_or_text(val: str) -> int | str | None:
    s = clean_text(val)
    if not s or s in ("—", "-", "N/A", "?"):
        return None
    digits = re.sub(r"[^0-9]", "", s.split("/")[0].split("(")[0])
    if re.fullmatch(r"[\d,.\s]+", s.strip()):
        try:
            return int(re.sub(r"[^\d]", "", s))
        except ValueError:
            pass
    if digits and len(s) <= 12 and not any(c.isalpha() for c in s):
        try:
            return int(digits)
        except ValueError:
            pass
    return s


def extract_weaknesses_from_text(text: str) -> list[str]:
    found: list[str] = []
    # Prefer bracketed tags injected from icons: [Sword], [Fire], etc.
    for m in re.finditer(r"\[([^\]]+)\]", text or ""):
        token = m.group(1).strip()
        tok_l = token.lower()
        if tok_l in ("locked", "lock", "shield", "blank", "none", "icon"):
            if tok_l in ("locked", "lock") and "Locked" not in found:
                found.append("Locked")
            continue
        matched = None
        for k, canon in WEAKNESS_CANON.items():
            if k in tok_l:
                matched = canon
                break
        label = matched or token
        if label and label not in found:
            found.append(label)
    if not found and text:
        low = text.lower()
        for k, canon in WEAKNESS_CANON.items():
            if re.search(rf"\b{k}\b", low) and canon not in found:
                found.append(canon)
    return found


def split_list_field(text: str) -> list[str]:
    s = clean_text(text)
    if not s or s in ("—", "-", "None", "N/A"):
        return []
    parts = [p.strip(" •·,;") for p in re.split(r"\s*/\s*|\s*,\s*(?=[A-Z\[]|\d)", s) if p.strip()]
    return parts if parts else [s]


def normalize_bestiary_entry(raw: dict[str, Any], kind: str, image_rel_path: str) -> dict[str, Any]:
    name = clean_text(raw.get("title", "")) or "Unknown"
    slug = slugify(name)
    url = raw.get("url", "")

    locations: list[str] = []
    weaknesses: list[str] = []
    drops: list[str] = []
    steal: list[str] = []
    collect: list[str] = []
    hp: int | str | None = None
    shields: int | str | None = None
    danger_level: int | str | None = None
    exp: int | str | None = None
    jp: int | str | None = None
    gold: int | str | None = None
    extra_variants: list[dict[str, str]] = []

    # 1. Parse Infoboxes
    for box in raw.get("infoboxes", []):
        for row in box.get("rows", []):
            lbl = clean_text(row.get("label", "")).lower()
            val = clean_text(row.get("value", ""))
            tab = clean_text(row.get("tab", ""))
            if not val:
                continue
            if "location" in lbl or "area" in lbl or "region" in lbl:
                for loc in split_list_field(val):
                    if loc not in locations:
                        locations.append(loc)
            elif lbl in ("hp", "health") or "hit point" in lbl:
                parsed = parse_int_or_text(val)
                if hp is None:
                    hp = parsed
                elif tab:
                    extra_variants.append({"tab": tab, "field": "HP", "value": val})
            elif "shield" in lbl:
                parsed = parse_int_or_text(val)
                if shields is None:
                    shields = parsed
                elif tab:
                    extra_variants.append({"tab": tab, "field": "Shields", "value": val})
            elif "danger" in lbl or lbl == "level" or lbl == "lv":
                if danger_level is None:
                    danger_level = parse_int_or_text(val)
            elif "weak" in lbl:
                for w in extract_weaknesses_from_text(val):
                    if w not in weaknesses:
                        weaknesses.append(w)
            elif lbl in ("exp", "xp", "experience"):
                if exp is None:
                    exp = parse_int_or_text(val)
            elif lbl == "jp" or "job point" in lbl:
                if jp is None:
                    jp = parse_int_or_text(val)
            elif "leaf" in lbl or "leaves" in lbl or "gold" in lbl:
                if gold is None:
                    gold = parse_int_or_text(val)
            elif "drop" in lbl:
                for d in split_list_field(val):
                    if d not in drops:
                        drops.append(d)
            elif "steal" in lbl:
                for st in split_list_field(val):
                    if st not in steal:
                        steal.append(st)
            elif "collect" in lbl:
                for cl in split_list_field(val):
                    if cl not in collect:
                        collect.append(cl)

    # 2. Parse Wikitables for stats/weaknesses/drops AND skills/moveset
    skills: list[dict[str, str]] = []
    seen_skills: set[str] = set()

    for tbl in raw.get("tables", []):
        heading_l = clean_text(tbl.get("heading", "")).lower()
        rows = tbl.get("rows", [])
        if not rows:
            continue
        headers = [clean_text(h).lower() for h in rows[0]]
        is_skill_table = (
            any(k in heading_l for k in ("skill", "abilit", "attack", "moveset", "pattern", "behavior"))
            or any(h in ("skill", "ability", "attack", "effect", "description", "move") for h in headers)
        )
        if is_skill_table:
            name_col = 0
            desc_col = 1 if len(headers) > 1 else 0
            for idx, h in enumerate(headers):
                if any(k in h for k in ("skill", "ability", "attack", "move", "name")):
                    name_col = idx
                elif any(k in h for k in ("effect", "desc", "detail", "note", "target")):
                    desc_col = idx
            start_idx = 1 if any(k in " ".join(headers) for k in ("skill", "ability", "attack", "effect", "description", "name")) else 0
            for r in rows[start_idx:]:
                if len(r) == 1:
                    continue
                sname = clean_text(r[name_col]) if name_col < len(r) else ""
                if not sname or sname.lower() in ("skill", "ability", "attack", "name", "none"):
                    continue
                if desc_col != name_col and desc_col < len(r):
                    sdesc = clean_text(r[desc_col])
                    extra_cols = [clean_text(r[ci]) for ci in range(len(r)) if ci not in (name_col, desc_col) and clean_text(r[ci])]
                    if extra_cols:
                        sdesc = f"{sdesc} ({' | '.join(extra_cols)})".strip()
                else:
                    sdesc = " | ".join(clean_text(c) for ci, c in enumerate(r) if ci != name_col and clean_text(c))
                key = sname.lower()
                if key not in seen_skills:
                    seen_skills.add(key)
                    skills.append({"name": sname, "description": sdesc or "—"})
            continue

        # Otherwise scan stat/data tables (multi-column OT2 enemy tables: Name | HP | Shield | Weaknesses | EXP | JP | Leaves | Drop...)
        if len(rows) >= 2:
            for r in rows[1:]:
                for ci, cell in enumerate(r):
                    if ci >= len(headers):
                        continue
                    hl = headers[ci]
                    val = clean_text(cell)
                    if not val:
                        continue
                    if ("weak" in hl) and val:
                        for w in extract_weaknesses_from_text(val):
                            if w not in weaknesses:
                                weaknesses.append(w)
                    elif (hl == "hp" or "hit point" in hl) and hp is None:
                        hp = parse_int_or_text(val)
                    elif "shield" in hl and shields is None:
                        shields = parse_int_or_text(val)
                    elif ("danger" in hl or hl in ("lv", "level")) and danger_level is None:
                        danger_level = parse_int_or_text(val)
                    elif hl in ("exp", "xp") and exp is None:
                        exp = parse_int_or_text(val)
                    elif hl == "jp" and jp is None:
                        jp = parse_int_or_text(val)
                    elif ("leaf" in hl or "leaves" in hl or "gold" in hl) and gold is None:
                        gold = parse_int_or_text(val)
                    elif "drop" in hl:
                        for d in split_list_field(val):
                            if d not in drops:
                                drops.append(d)
                    elif "steal" in hl:
                        for st in split_list_field(val):
                            if st not in steal:
                                steal.append(st)
                    elif "collect" in hl:
                        for cl in split_list_field(val):
                            if cl not in collect:
                                collect.append(cl)
                    elif ("location" in hl or "area" in hl) and not locations:
                        locations.extend(split_list_field(val))

    # 3. Also scan section bullet lists under Skills / Abilities / Moveset / Attacks
    for sec in raw.get("sections", []):
        hl = clean_text(sec.get("heading", "")).lower()
        if any(k in hl for k in ("skill", "abilit", "attack", "moveset", "battle", "strategy")):
            for item in sec.get("items", []):
                txt = clean_text(item)
                if not txt or len(txt) > 350:
                    continue
                if ":" in txt:
                    sname, sdesc = txt.split(":", 1)
                elif " - " in txt:
                    sname, sdesc = txt.split(" - ", 1)
                elif " — " in txt:
                    sname, sdesc = txt.split(" — ", 1)
                else:
                    continue
                sname = clean_text(sname)
                sdesc = clean_text(sdesc)
                if sname and len(sname) <= 64 and sname.lower() not in seen_skills:
                    seen_skills.add(sname.lower())
                    skills.append({"name": sname, "description": sdesc or "—"})

    return {
        "name": name,
        "slug": slug,
        "kind": kind,
        "url": url,
        "image_path": image_rel_path,
        "locations": locations,
        "hp": hp,
        "shields": shields,
        "danger_level": danger_level,
        "weaknesses": weaknesses,
        "exp": exp,
        "jp": jp,
        "gold": gold,
        "drops": drops,
        "steal": steal,
        "collect": collect,
        "skills": skills,
        "extra_variants": extra_variants,
    }


def render_markdown_table(rows: list[list[str]]) -> list[str]:
    if not rows:
        return []
    width = max(len(r) for r in rows)
    norm_rows = [r + [""] * (width - len(r)) for r in rows]
    esc = lambda s: clean_text(s).replace("|", "\\|") or "—"
    lines = [
        "| " + " | ".join(esc(c) for c in norm_rows[0]) + " |",
        "| " + " | ".join("---" for _ in range(width)) + " |",
    ]
    for r in norm_rows[1:]:
        lines.append("| " + " | ".join(esc(c) for c in r) + " |")
    return lines


def parse_inventor_stats(raw_inv: dict[str, Any]) -> tuple[int, int]:
    """Count extracted inventions & support skills rows for reporting."""
    inv_count = 0
    sup_count = 0
    for tbl in raw_inv.get("tables", []):
        hl = clean_text(tbl.get("heading", "")).lower()
        rows = tbl.get("rows", [])
        if len(rows) <= 1:
            continue
        hdr = " ".join(clean_text(c).lower() for c in rows[0])
        if "support" in hl or "support" in hdr:
            sup_count += len(rows) - 1
        elif any(k in hl or k in hdr for k in ("invention", "invent", "part", "material", "skill", "item")):
            inv_count += len(rows) - 1
    return inv_count, sup_count


def write_inventor_markdown(raw_inv: dict[str, Any]) -> tuple[int, int]:
    lines: list[str] = [
        "# Referência — Inventor (Octopath Traveler II)",
        "",
        f"**Fonte:** {raw_inv.get('url', INVENTOR_URL)}",
        "",
        "> Material extraído exclusivamente como referência de design para sistemas de invenção/ofício, materiais, recargas e habilidades passivas.",
        "",
    ]

    for sec in raw_inv.get("sections", []):
        heading = clean_text(sec.get("heading", ""))
        items = [clean_text(x) for x in sec.get("items", []) if clean_text(x)]
        if not items or heading.lower() in ("references", "navigation", "gallery", "trivia"):
            continue
        lines.append(f"## {heading}")
        lines.append("")
        for it in items:
            lines.append(f"- {it}")
        lines.append("")

    lines.append("## Tabelas Extraídas (Invenções, Materiais & Support Skills)")
    lines.append("")
    for idx, tbl in enumerate(raw_inv.get("tables", []), start=1):
        heading = clean_text(tbl.get("heading", "")) or f"Tabela {idx}"
        rows = tbl.get("rows", [])
        if not rows:
            continue
        lines.append(f"### {heading}")
        lines.append("")
        lines.extend(render_markdown_table(rows))
        lines.append("")

    out_path = OUT_DIR / "inventor_items_and_skills.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return parse_inventor_stats(raw_inv)


def fmt_val(v: Any) -> str:
    if v is None or v == "" or v == []:
        return "—"
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return str(v)


def write_bestiary_outputs(entries: list[dict[str, Any]]) -> None:
    bosses = sorted([e for e in entries if e["kind"] == "Boss"], key=lambda x: x["name"].lower())
    enemies = sorted([e for e in entries if e["kind"] == "Random Enemy"], key=lambda x: x["name"].lower())

    json_path = OUT_DIR / "bestiary_reference.json"
    json_path.write_text(
        json.dumps(
            {
                "source_wiki": "https://octopathtraveler.fandom.com/wiki/",
                "counts": {
                    "total": len(entries),
                    "bosses": len(bosses),
                    "random_enemies": len(enemies),
                },
                "entries": bosses + enemies,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    lines: list[str] = [
        "# Bestiário de Referência — Octopath Traveler II",
        "",
        f"- **Chefes:** {len(bosses)}",
        f"- **Inimigos Comuns:** {len(enemies)}",
        f"- **Total:** {len(entries)}",
        "",
        "## Índice Geral",
        "",
        "### Chefes",
    ]
    for b in bosses:
        lines.append(f"- [{b['name']}](#{b['slug']}) — HP: `{fmt_val(b['hp'])}` | Escudos: `{fmt_val(b['shields'])}` | Fraquezas: `{fmt_val(b['weaknesses'])}`")
    lines.extend(["", "### Inimigos Comuns"])
    for r in enemies:
        lines.append(f"- [{r['name']}](#{r['slug']}) — HP: `{fmt_val(r['hp'])}` | Escudos: `{fmt_val(r['shields'])}` | Fraquezas: `{fmt_val(r['weaknesses'])}`")
    lines.append("")

    def append_section(sec_title: str, group: list[dict[str, Any]]) -> None:
        lines.extend(["---", "", f"## {sec_title}", ""])
        for e in group:
            lines.append(f"<a id=\"{e['slug']}\"></a>")
            lines.append(f"### {e['name']} ({e['kind']})")
            lines.append("")
            lines.append(f"**Fonte:** {e['url']}")
            lines.append("")
            if e["image_path"]:
                lines.append(f"![{e['name']}]({e['image_path']})")
                lines.append("")
            lines.extend([
                "| Atributo | Valor |",
                "| --- | --- |",
                f"| Região / Localização | {fmt_val(e['locations']).replace('|', '/')} |",
                f"| Nível / Danger Level | {fmt_val(e['danger_level'])} |",
                f"| HP | {fmt_val(e['hp'])} |",
                f"| Escudos (Shield Points) | {fmt_val(e['shields'])} |",
                f"| Fraquezas | {fmt_val(e['weaknesses'])} |",
                f"| EXP / JP | {fmt_val(e['exp'])} / {fmt_val(e['jp'])} |",
                f"| Leaves (Ouro) | {fmt_val(e['gold'])} |",
                f"| Drops | {fmt_val(e['drops']).replace('|', '/')} |",
                f"| Steal / Collect | {fmt_val(e['steal'])} / {fmt_val(e['collect'])} |",
                "",
            ])
            if e["skills"]:
                lines.append("**Ataques & Habilidades:**")
                lines.append("")
                for sk in e["skills"]:
                    lines.append(f"- **{sk['name']}**: {sk['description']}")
                lines.append("")

    append_section("Chefes (Bosses)", bosses)
    append_section("Inimigos Comuns (Random Enemies)", enemies)

    md_path = OUT_DIR / "bestiary_reference.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrape Octopath Traveler II reference data via Playwright.")
    parser.add_argument("--limit", type=int, default=0, help="Limit entries per category (e.g. --limit 5 for quick test)")
    parser.add_argument("--refresh", action="store_true", help="Ignore existing cache and re-fetch pages")
    parser.add_argument("--rebuild-only", action="store_true", help="Rebuild MD/JSON directly from raw_cache.json")
    args = parser.parse_args()

    ensure_isolation()
    cache = load_cache()
    failures: list[str] = []

    if not args.rebuild_only:
        with sync_playwright() as pw:
            browser, context, page = setup_context(pw)
            try:
                # 1. Inventor
                if args.refresh or INVENTOR_URL not in cache["pages"]:
                    print(f"[INVENTOR] Fetching: {INVENTOR_URL}")
                    try:
                        cache["pages"][INVENTOR_URL] = fetch_and_extract_page(page, INVENTOR_URL)
                        save_cache(cache)
                        polite_sleep()
                    except CaptchaBlockedError as exc:
                        print(f"[BLOCKED] {exc}", file=sys.stderr)
                        return 2
                    except Exception as exc:
                        failures.append(f"Inventor: {exc}")

                # 2. Categories -> member URLs
                cat_specs = [
                    ("Boss", CAT_BOSSES_URL),
                    ("Random Enemy", CAT_ENEMIES_URL),
                ]
                targets: list[tuple[str, str, str]] = []
                for kind, cat_url in cat_specs:
                    if not args.refresh and cat_url in cache["categories"] and (args.limit == 0 or len(cache["categories"][cat_url]) >= args.limit):
                        members = cache["categories"][cat_url]
                    else:
                        members = collect_category_members(page, cat_url, limit=0)
                        cache["categories"][cat_url] = members
                        save_cache(cache)
                    if not members:
                        print(f"[WARN] Category returned 0 links: {cat_url}", file=sys.stderr)
                    selected = members[: args.limit] if args.limit > 0 else members
                    for m in selected:
                        targets.append((kind, m["title"], m["url"]))

                # 3. Fetch every member page + download image
                print(f"[BESTIARY] Processing {len(targets)} entries (limit={args.limit})...")
                for idx, (kind, m_title, url) in enumerate(targets, start=1):
                    need_fetch = args.refresh or (url not in cache["pages"])
                    if need_fetch:
                        try:
                            print(f"[{idx}/{len(targets)}] ({kind}) {m_title}")
                            raw = fetch_and_extract_page(page, url)
                            raw["kind"] = kind
                            slug = slugify(raw.get("title") or m_title)
                            img_rel = download_image_as_png(context, raw.get("imageUrl", ""), slug)
                            raw["local_image"] = img_rel
                            cache["pages"][url] = raw
                            if idx % 10 == 0:
                                save_cache(cache)
                            polite_sleep()
                        except CaptchaBlockedError as exc:
                            save_cache(cache)
                            print(f"[BLOCKED] {exc}", file=sys.stderr)
                            return 2
                        except Exception as exc:
                            failures.append(f"{m_title} ({url}): {exc}")
                            print(f"[FAIL] {m_title}: {exc}", file=sys.stderr)
                    else:
                        raw = cache["pages"][url]
                        raw["kind"] = kind
                        slug = slugify(raw.get("title") or m_title)
                        local_png = IMG_DIR / f"{slug}.png"
                        if not local_png.exists() and raw.get("imageUrl"):
                            raw["local_image"] = download_image_as_png(context, raw["imageUrl"], slug)
                            cache["pages"][url] = raw
                save_cache(cache)
            finally:
                browser.close()

    # Build Inventor Markdown
    inv_raw = cache["pages"].get(INVENTOR_URL, {})
    inv_items_cnt, inv_sup_cnt = (0, 0)
    if inv_raw:
        inv_items_cnt, inv_sup_cnt = write_inventor_markdown(inv_raw)

    # Build Bestiary entries matching active categories (respecting --limit if passed)
    bestiary_entries: list[dict[str, Any]] = []
    seen_bestiary_urls: set[str] = set()
    for kind, cat_url in (("Boss", CAT_BOSSES_URL), ("Random Enemy", CAT_ENEMIES_URL)):
        members = cache["categories"].get(cat_url, [])
        selected = members[: args.limit] if args.limit > 0 else members
        for m in selected:
            url = m["url"]
            if url in seen_bestiary_urls:
                continue
            raw = cache["pages"].get(url)
            if not raw:
                continue
            seen_bestiary_urls.add(url)
            slug = slugify(raw.get("title") or m["title"])
            local_rel = raw.get("local_image", "")
            if local_rel and not (OUT_DIR / local_rel).exists():
                local_rel = ""
            bestiary_entries.append(normalize_bestiary_entry(raw, kind, local_rel))

    write_bestiary_outputs(bestiary_entries)

    boss_cnt = sum(1 for e in bestiary_entries if e["kind"] == "Boss")
    enemy_cnt = sum(1 for e in bestiary_entries if e["kind"] == "Random Enemy")
    img_cnt = len(list(IMG_DIR.glob("*.png")))
    missing_weak = [e["name"] for e in bestiary_entries if not e["weaknesses"]]
    missing_img = [e["name"] for e in bestiary_entries if not e["image_path"]]

    print("\n=== EXTRACTION SUMMARY ===")
    print(f"Inventor: ~{inv_items_cnt} table rows (inventions/items/materials), {inv_sup_cnt} support skills")
    print(f"Bestiary: {boss_cnt} Bosses + {enemy_cnt} Random Enemies = {len(bestiary_entries)} total")
    print(f"Images saved in references/octopath_ref/images/: {img_cnt}")
    print(f"Entries without parsed weaknesses: {len(missing_weak)}" + (f" -> {missing_weak[:10]}" if missing_weak else ""))
    print(f"Entries without downloaded images: {len(missing_img)}" + (f" -> {missing_img[:10]}" if missing_img else ""))
    print(f"Fetch/Parse failures: {len(failures)}")
    for fl in failures:
        print(f"  - {fl}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
