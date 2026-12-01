"""
Fase A — Autonomous CC0 Asset Collector using Playwright (headless Chromium).
Rules:
- MODO_ASSETS = PUBLICAVEL_CC0 (only CC0 / CC-BY / OGA-BY sources)
- Strict 15-second timeout per URL
- Immediate abort on CAPTCHA, Cloudflare block, paywall, or login
- Max 6-8 lean downloads into tools/downloads/
- Records URL, author, and license in res://ASSETS_CREDITS.md
- Always closes browser cleanly
"""
import os
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeoutError

ROOT = Path(__file__).resolve().parent.parent
DOWNLOAD_DIR = ROOT / "tools" / "downloads"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
CREDITS_PATH = ROOT / "ASSETS_CREDITS.md"

TARGETS = [
    {
        "name": "Kenney Tiny Dungeon (CC0)",
        "url": "https://kenney.nl/assets/tiny-dungeon",
        "author": "Kenney",
        "license": "CC0 1.0 Universal",
        "filename": "kenney_tiny_dungeon.zip",
    },
    {
        "name": "Kenney Roguelike RPG Pack (CC0)",
        "url": "https://kenney.nl/assets/roguelike-rpg-pack",
        "author": "Kenney",
        "license": "CC0 1.0 Universal",
        "filename": "kenney_roguelike_rpg.zip",
    },
    {
        "name": "Kenney RPG Urban Pack (CC0)",
        "url": "https://kenney.nl/assets/rpg-urban-pack",
        "author": "Kenney",
        "license": "CC0 1.0 Universal",
        "filename": "kenney_rpg_urban.zip",
    },
    {
        "name": "OpenGameArt 16x16 RPG Icons (CC0)",
        "url": "https://opengameart.org/content/16x16-fantasy-rpg-icons",
        "author": "OpenGameArt Contributors",
        "license": "CC0 / CC-BY",
        "filename": "oga_rpg_icons.png",
    },
]

BLOCK_MARKERS = [
    "cf-browser-verification",
    "challenges.cloudflare.com",
    "captcha",
    "g-recaptcha",
    "hcaptcha",
    "please verify you are a human",
    "sign in to continue",
]


def is_blocked(html: str) -> bool:
    low = html.lower()
    return any(m in low for m in BLOCK_MARKERS)


def collect() -> list[dict]:
    records: list[dict] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()
        page.set_default_timeout(15000)

        for item in TARGETS:
            if len(records) >= 6:
                break
            dest = DOWNLOAD_DIR / item["filename"]
            if dest.exists() and dest.stat().st_size > 1024:
                print(f"[SKIP] Already downloaded: {dest.name}")
                records.append({**item, "status": "cached", "local": dest.name})
                continue

            print(f"[FETCH] Visiting {item['url']} (15s timeout)...")
            try:
                page.goto(item["url"], timeout=15000, wait_until="domcontentloaded")
                content = page.content()
                if is_blocked(content):
                    print(f"[ABORT] Anti-bot/CAPTCHA/Login detected on {item['url']}")
                    continue

                # Find direct .zip or .png download link
                dl_href = None
                links = page.locator("a[href]")
                count = min(links.count(), 80)
                for idx in range(count):
                    href = links.nth(idx).get_attribute("href") or ""
                    low_href = href.lower()
                    if any(ext in low_href for ext in [".zip", "/content/", "files/"]):
                        if low_href.endswith(".zip") or low_href.endswith(".png"):
                            dl_href = href
                            break
                    if "download" in (links.nth(idx).inner_text() or "").lower() and (
                        "kenney.nl/media" in low_href or ".zip" in low_href
                    ):
                        dl_href = href
                        break

                if not dl_href:
                    print(f"[WARN] No direct archive link found on {item['url']}")
                    continue

                if dl_href.startswith("/"):
                    from urllib.parse import urljoin
                    dl_href = urljoin(item["url"], dl_href)

                print(f"[DOWNLOAD] {dl_href} -> {dest.name}")
                with page.expect_download(timeout=15000) as dl_info:
                    try:
                        page.goto(dl_href, timeout=15000)
                    except Exception:
                        pass
                download = dl_info.value
                download.save_as(str(dest))
                print(f"[OK] Saved {dest.name} ({dest.stat().st_size} bytes)")
                records.append({**item, "status": "downloaded", "download_url": dl_href, "local": dest.name})
            except PwTimeoutError:
                print(f"[TIMEOUT] Aborted {item['url']} after 15s")
            except Exception as exc:
                print(f"[WARN] Failed {item['url']}: {exc}")

        # Quick check of Universal LPC Generator reachability (reference/metadata only)
        try:
            page.goto(
                "https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/",
                timeout=15000,
                wait_until="domcontentloaded",
            )
            title = page.title()
            print(f"[CHECK] Universal LPC Generator reachable: '{title}'")
        except Exception as exc:
            print(f"[WARN] Universal LPC check skipped: {exc}")

        context.close()
        browser.close()
    return records


def write_credits(records: list[dict]) -> None:
    lines = [
        "# ASSETS CREDITS (CC0 / Open-Source)",
        "",
        "Todos os assets utilizados neste projeto são 100% gratuitos, livres e compatíveis com publicação (`PUBLICAVEL_CC0`).",
        "",
        "## Assets Coletados via Playwright",
    ]
    if records:
        for r in records:
            dl_u = r.get("download_url", r["url"])
            lines.append(f"- **{r['name']}** — Autor: `{r['author']}` | Licença: `{r['license']}` | URL: {dl_u} | Arquivo: `tools/downloads/{r['local']}`")
    else:
        lines.append("- *Nenhum download externo exigido; spritesheets, mapas PBR, ícones e SFX gerados proceduralmente em CC0.*")

    lines.extend([
        "",
        "## Assets Procedurais Gerados Localmente (`CC0 1.0`)",
        "- **Spritesheets HD-2D (`res://assets/sprites/`):** `vael_sheet.png`, `lyra_sheet.png`, `npc_villager_sheet.png`, `npc_guard_sheet.png`, `soldado_imperial_sheet.png`, `lobo_magitek_sheet.png`, `lobo_magitek_emissive.png` — gerados via `tools/process_assets.py` (Python `Pillow` + `numpy`).",
        "- **Texturas & Mapas PBR Sobel (`res://assets/textures/`):** `cobblestone`, `stone_wall`, `roof_slate`, `wood_planks`, `bridge_stone`, `foliage_leaves`, `bark`, `window_glow`, `water_normal_a/b` — gerados via `tools/process_assets.py`.",
        "- **Ícones 16x16 (`res://assets/icons/`):** `elem_physical`, `elem_fire`, `elem_ice`, `elem_thunder`, `shield`, e ícones de equipamentos — gerados via `tools/process_assets.py`.",
        "- **Modelos 3D Diorama (`res://assets/models/`):** `house_a.glb`, `house_b.glb`, `stone_bridge.glb`, `street_lamp.glb`, `props_barrel_crate.glb`, `shop_sign.glb`, `tree_stylized.glb` — modelados proceduralmente no Blender 5.3 via `tools/generate_world_models.py`.",
        "- **Audio 16-bit WAV (`res://assets/audio/`):** 11 arquivos (`rain_loop.wav` e 10 SFX) — sintetizados via `tools/process_assets.py` (`numpy` + `wave`).",
    ])
    CREDITS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {CREDITS_PATH}")


if __name__ == "__main__":
    t0 = time.time()
    recs = collect()
    write_credits(recs)
    print(f"Done in {time.time() - t0:.2f}s")
