"""
Sprint 3 Etapa 3.4 — Illustrated World Map Generator (1920x1080)
Generates an original Octopath-inspired aged parchment cartographic map:
res://assets/ui/world_map_continent.png ("Continente de Aethelgard")
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
UI_ASSETS_DIR = ROOT / "assets" / "ui"
UI_ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def value_noise_2d(h: int, w: int, scale: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    gh, gw = max(2, h // scale + 2), max(2, w // scale + 2)
    grid = rng.uniform(0.0, 1.0, (gh, gw))
    yy = np.linspace(0, gh - 1.001, h)[:, None]
    xx = np.linspace(0, gw - 1.001, w)[None, :]
    y0 = np.floor(yy).astype(int)
    x0 = np.floor(xx).astype(int)
    fy = yy - y0
    fx = xx - x0
    fy = fy * fy * (3.0 - 2.0 * fy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    v00 = grid[y0, x0]
    v10 = grid[y0, x0 + 1]
    v01 = grid[y0 + 1, x0]
    v11 = grid[y0 + 1, x0 + 1]
    return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy


def generate_map() -> None:
    W, H = 1920, 1080
    # 1. Parchment noise + radial aged vignette
    n_coarse = value_noise_2d(H, W, 120, seed=11)
    n_mid = value_noise_2d(H, W, 42, seed=23)
    n_fine = value_noise_2d(H, W, 12, seed=37)
    fbm = n_coarse * 0.55 + n_mid * 0.30 + n_fine * 0.15

    # Continent landmask (centered slightly left-center to leave clean room for right info panel!)
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.38) / (W * 0.34)
    ny = (yy - H * 0.50) / (H * 0.42)
    dist = np.sqrt(nx * nx + ny * ny)
    # Peninsulas & bays via harmonic distortion
    ang = np.arctan2(ny, nx)
    coast_warp = 0.16 * np.sin(ang * 3.0 + 0.4) + 0.10 * np.cos(ang * 5.0 - 1.1) + (fbm - 0.5) * 0.36
    land_val = 0.88 - dist + coast_warp
    is_land = land_val > 0.0

    # Deep sea vs coastal shallow water vs parchment land
    sea_base = np.array([154, 146, 124], dtype=np.float32)  # aged sea parchment
    shallow_col = np.array([182, 170, 142], dtype=np.float32)
    land_base = np.array([218, 198, 158], dtype=np.float32)
    land_high = np.array([196, 172, 128], dtype=np.float32)

    img_arr = np.zeros((H, W, 3), dtype=np.float32)
    shallow_mask = (land_val > -0.10) & (~is_land)
    img_arr[:, :] = sea_base + (fbm[:, :, None] - 0.5) * 26.0
    img_arr[shallow_mask] = shallow_col + (fbm[shallow_mask, None] - 0.5) * 18.0
    img_arr[is_land] = (
        land_base * (1.0 - fbm[is_land, None] * 0.35)
        + land_high * (fbm[is_land, None] * 0.35)
    )

    # Inked coastline & double ripple rings
    pad_land = np.pad(is_land, 2, mode="constant", constant_values=False)
    edge1 = (
        (pad_land[:-4, 2:-2] != is_land)
        | (pad_land[4:, 2:-2] != is_land)
        | (pad_land[2:-2, :-4] != is_land)
        | (pad_land[2:-2, 4:] != is_land)
    )
    coast_ring = (land_val > -0.045) & (land_val < -0.025)
    img_arr[edge1] = np.array([58, 44, 30], dtype=np.float32)
    img_arr[coast_ring] = np.array([112, 96, 74], dtype=np.float32)

    # Subtle cartographic latitude/longitude grid lines over sea
    grid_y = (yy % 120 == 0) & (~is_land)
    grid_x = (xx % 120 == 0) & (~is_land)
    img_arr[grid_y | grid_x] *= 0.90

    # Aged parchment vignette around edges
    vx = (xx / W - 0.5) * 2.0
    vy = (yy / H - 0.5) * 2.0
    vig = np.clip(1.0 - (vx * vx * 0.42 + vy * vy * 0.45), 0.38, 1.0)
    img_arr *= vig[:, :, None]

    im = Image.fromarray(img_arr.clip(0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)

    # 2. Geographic Features (Mountains, Forests, River, Dotted Trails)
    ink = (64, 48, 34)
    ink_light = (108, 86, 62)

    # River winding from Glacial Peak (North-East) down past Valenfort to Ash Port
    river_pts = [(1060, 250), (960, 340), (880, 440), (770, 520), (660, 610), (510, 720), (410, 810)]
    d.line(river_pts, fill=(104, 134, 148), width=7)
    d.line(river_pts, fill=(76, 102, 116), width=2)

    # Mountain peaks helper
    def draw_mountain(cx: int, cy: int, w: int, h: int) -> None:
        d.polygon([(cx - w, cy), (cx, cy - h), (cx + w, cy)], fill=(176, 152, 118), outline=ink)
        d.polygon([(cx, cy - h), (cx + w, cy), (cx + w // 4, cy)], fill=(138, 118, 90))
        d.line([(cx - w // 3, cy - h // 2), (cx, cy - h), (cx + w // 3, cy - h // 2)], fill=(238, 232, 220), width=2)

    # Northern Glacial Peaks
    for mx, my, mw, mh in [(1030, 240, 42, 62), (1095, 250, 48, 74), (1160, 265, 38, 56), (970, 265, 34, 48)]:
        draw_mountain(mx, my, mw, mh)
    # Western Highlands
    for mx, my, mw, mh in [(380, 340, 36, 52), (435, 360, 42, 60), (490, 350, 34, 46)]:
        draw_mountain(mx, my, mw, mh)

    # Forest clusters around Outskirts Road & Central Valley
    def draw_tree_cluster(cx: int, cy: int) -> None:
        for ox, oy, r in [(-14, 4, 12), (12, 6, 12), (0, -8, 14)]:
            d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(92, 114, 72), outline=ink)

    for tx, ty in [(620, 430), (675, 415), (725, 455), (840, 525), (890, 500), (540, 565), (780, 625)]:
        draw_tree_cluster(tx, ty)

    # Ruin columns near Magitek Ruins (East-South)
    for rx, ry in [(1050, 660), (1076, 650), (1102, 664)]:
        d.rectangle([rx, ry - 26, rx + 10, ry], fill=(132, 122, 108), outline=ink)

    # Dotted travel routes connecting the 5 regions:
    # 1. Valenfort (640, 540)
    # 2. Outskirts Road (815, 470)
    # 3. Ash Port (405, 735)
    # 4. Magitek Ruins (1065, 675)
    # 5. Glacial Peak (1090, 275)
    def draw_dotted_path(p0: tuple, p1: tuple) -> None:
        dist_p = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(4, int(dist_p / 22))
        for i in range(1, steps):
            t = i / steps
            px = int(p0[0] + (p1[0] - p0[0]) * t)
            py = int(p0[1] + (p1[1] - p0[1]) * t)
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(142, 64, 42), outline=ink)

    draw_dotted_path((640, 540), (815, 470))
    draw_dotted_path((640, 540), (405, 735))
    draw_dotted_path((815, 470), (1065, 675))
    draw_dotted_path((815, 470), (1090, 275))

    # 3. Ornamental Double Cartographic Frame & Compass Rose
    d.rectangle([28, 28, W - 28, H - 28], outline=ink, width=4)
    d.rectangle([40, 40, W - 40, H - 40], outline=ink_light, width=2)

    # Compass Rose bottom-left
    cx, cy = 155, 915
    d.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], outline=ink, width=3)
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=ink_light, width=1)
    for ang_deg, length, col in [(0, 60, ink), (90, 60, ink), (180, 60, ink), (270, 74, (148, 44, 36)), (45, 42, ink_light), (135, 42, ink_light), (225, 42, ink_light), (315, 42, ink_light)]:
        rad = math.radians(ang_deg)
        d.line([(cx, cy), (cx + int(math.cos(rad) * length), cy + int(math.sin(rad) * length))], fill=col, width=3)

    # Map title banner top-left
    d.rectangle([72, 62, 680, 130], fill=(224, 206, 168), outline=ink, width=3)
    try:
        font_title = ImageFont.load_default(size=24)
    except Exception:
        font_title = ImageFont.load_default()
    d.text((96, 82), "CONTINENTE DE AETHELGARD  |  MAPA-MUNDI", fill=ink, font=font_title)

    out_path = UI_ASSETS_DIR / "world_map_continent.png"
    im.save(out_path)
    print(f"[OK] Generated {out_path} ({W}x{H})")


if __name__ == "__main__":
    generate_map()
