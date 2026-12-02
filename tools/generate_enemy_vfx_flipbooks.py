"""Generate 14 Bespoke Pixel-Art 6-Frame VFX Flipbooks + Ground Telegraph Ring (CC0 1.0).

Writes crisp RGBA PNGs (NEAREST-friendly pixel art, zero anti-aliasing) to assets/vfx/:
  - telegraph_ring.png (64x64)
  - 14 x 576x96 (6 frames of 96x96) VFX flipbooks:
      fx_claw_rend, fx_heavy_slam, fx_arrow_volley, fx_magma_breath,
      fx_glacial_spikes, fx_volt_chain, fx_venom_spores, fx_abyss_tidal,
      fx_solar_nova, fx_aether_beam, fx_shadow_curse, fx_sand_vortex,
      fx_celestial_judgment, fx_corrupted_rift
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
VFX_DIR = ROOT / "assets" / "vfx"


def hex_c(hx: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def draw_telegraph_ring() -> None:
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = 32, 32
    d.ellipse([4, 4, 59, 59], outline=(255, 255, 255, 235), width=2)
    d.ellipse([11, 11, 52, 52], outline=(255, 255, 255, 165), width=1)
    for k in range(8):
        ang = (math.pi * 0.25) * k
        x0 = int(round(cx + math.cos(ang) * 20))
        y0 = int(round(cy + math.sin(ang) * 20))
        x1 = int(round(cx + math.cos(ang) * 27))
        y1 = int(round(cy + math.sin(ang) * 27))
        d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 220), width=2)
    im.save(VFX_DIR / "telegraph_ring.png", format="PNG")


def draw_frame_fx(kind: str, f: int) -> Image.Image:
    sz = 96
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = 48, 48
    t = f / 5.0
    fade = 255 if f <= 3 else (195 if f == 4 else 115)

    if kind == "fx_claw_rend":
        c_core = (255, 245, 230, fade)
        c_edge = hex_c("#ff3858", fade)
        prog = min(1.0, (f + 1) / 3.5)
        for off in (-14, 0, 14):
            x0, y0 = 16, 22 + off
            x1 = int(16 + 64 * prog)
            y1 = int(22 + off + 44 * prog)
            d.line([(x0, y0), (x1, y1)], fill=c_edge, width=5)
            d.line([(x0 + 1, y0 + 1), (x1 - 1, y1 - 1)], fill=c_core, width=2)

    elif kind == "fx_heavy_slam":
        c_outer = hex_c("#ff9c38", fade)
        c_core = (255, 244, 195, fade)
        rx = int(10 + f * 7)
        ry = max(4, int(rx * 0.42))
        d.ellipse([cx - rx, cy + 12 - ry, cx + rx, cy + 12 + ry], outline=c_outer, width=4)
        d.ellipse([cx - rx + 4, cy + 12 - ry + 2, cx + rx - 4, cy + 12 + ry - 2], outline=c_core, width=2)
        for k in range(8):
            ang = math.pi + (math.pi * k / 7.0)
            dist = 10 + f * 6
            px = int(cx + math.cos(ang) * dist)
            py = int(cy + 10 + math.sin(ang) * dist * 0.85)
            d.rectangle([px - 2, py - 2, px + 2, py + 2], fill=c_core if k % 2 == 0 else c_outer)

    elif kind == "fx_arrow_volley":
        c_shaft = hex_c("#d8f0ff", fade)
        c_tip = hex_c("#ffe46b", fade)
        for idx in range(5):
            ax = 18 + idx * 14 + (f * 5) % 18
            ay = 10 + f * 12 + (idx % 2) * 8
            if ay < 84:
                d.line([(ax, ay - 14), (ax - 8, ay + 6)], fill=c_shaft, width=2)
                d.polygon([(ax - 10, ay + 9), (ax - 5, ay + 4), (ax - 11, ay + 2)], fill=c_tip)

    elif kind == "fx_magma_breath":
        c_dark = hex_c("#d93216", fade)
        c_mid = hex_c("#ff7e22", fade)
        c_hot = hex_c("#ffe87a", fade)
        for k in range(6 + f * 2):
            ang = k * 1.1 + f * 0.6
            rad = 6 + (k * 5 + f * 5) % 34
            px = int(cx + math.cos(ang) * rad)
            py = int(cy + math.sin(ang) * rad * 0.8)
            r_orb = max(2, 10 - f - (k % 3))
            d.ellipse([px - r_orb, py - r_orb, px + r_orb, py + r_orb], fill=(c_hot if k % 3 == 0 else (c_mid if k % 2 == 0 else c_dark)))

    elif kind == "fx_glacial_spikes":
        c_ice = hex_c("#58d6ff", fade)
        c_hi = hex_c("#dcfaff", fade)
        heights = [int(14 + min(f, 3) * 14 * s) for s in (0.65, 1.0, 0.78)]
        xs = [26, 48, 70]
        for bx, bh in zip(xs, heights):
            w_b = 10
            d.polygon([(bx - w_b, 80), (bx, 80 - bh), (bx + w_b, 80)], fill=c_ice)
            d.polygon([(bx - 4, 78), (bx, 80 - bh + 4), (bx + 2, 78)], fill=c_hi)

    elif kind == "fx_volt_chain":
        c_volt = hex_c("#4be0ff", fade)
        c_core = (250, 255, 255, fade)
        pts = [(cx - 10 + (f * 3) % 7, 4), (cx + 12, 26), (cx - 14, 48), (cx + 10, 68), (cx - 4, 90)]
        d.line(pts, fill=c_volt, width=6)
        d.line(pts, fill=c_core, width=2)
        if f >= 2:
            d.ellipse([cx - 18, cy - 10, cx + 18, cy + 26], outline=c_volt, width=2)

    elif kind == "fx_venom_spores":
        c_purp = hex_c("#9838d4", fade)
        c_acid = hex_c("#8eff5c", fade)
        for k in range(10):
            ang = k * 0.63 + f * 0.35
            dist = 8 + f * 5 + (k % 3) * 5
            px = int(cx + math.cos(ang) * dist)
            py = int(cy + math.sin(ang) * dist * 0.85)
            r = max(3, 9 - f)
            d.ellipse([px - r, py - r, px + r, py + r], fill=(c_acid if k % 2 == 0 else c_purp))

    elif kind == "fx_abyss_tidal":
        c_deep = hex_c("#1c78b8", fade)
        c_foam = hex_c("#74ffe8", fade)
        for ring in range(3):
            rr = 10 + ring * 8 + f * 3
            d.arc([cx - rr, cy - rr // 2, cx + rr, cy + rr // 2], start=(f * 45 + ring * 60) % 360, end=(f * 45 + ring * 60 + 220) % 360, fill=(c_foam if ring == 0 else c_deep), width=4)
        for k in range(6):
            ang = k * 1.05 + f * 0.7
            px = int(cx + math.cos(ang) * (14 + f * 4))
            py = int(cy - f * 4 + math.sin(ang) * 10)
            d.rectangle([px - 2, py - 2, px + 2, py + 2], fill=c_foam)

    elif kind == "fx_solar_nova":
        c_gold = hex_c("#ffb828", fade)
        c_core = hex_c("#fff8cc", fade)
        r = 10 + f * 6
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c_gold, width=4)
        for k in range(8):
            ang = k * math.pi * 0.25 + f * 0.2
            x0, y0 = int(cx + math.cos(ang) * 8), int(cy + math.sin(ang) * 8)
            x1, y1 = int(cx + math.cos(ang) * (r + 8)), int(cy + math.sin(ang) * (r + 8))
            d.line([(x0, y0), (x1, y1)], fill=c_core, width=2)

    elif kind == "fx_aether_beam":
        c_beam = hex_c("#46e4ff", fade)
        c_core = (242, 254, 255, fade)
        bw = 14 if f in (1, 2, 3) else 6
        d.rectangle([6, cy - bw, 90, cy + bw], fill=c_beam)
        d.rectangle([6, cy - max(2, bw // 2), 90, cy + max(2, bw // 2)], fill=c_core)
        d.ellipse([cx + 12 - bw, cy - bw, cx + 12 + bw, cy + bw], fill=c_core)

    elif kind == "fx_shadow_curse":
        c_sh = hex_c("#6c24a8", fade)
        c_hi = hex_c("#e278ff", fade)
        r = 14 + f * 4
        d.ellipse([cx - r, cy + 6 - r // 2, cx + r, cy + 6 + r // 2], outline=c_hi, width=2)
        for sx in (cx - 16, cx, cx + 16):
            th = 16 + min(f, 3) * 14
            d.line([(sx, 80), (sx + (4 if f % 2 == 0 else -4), 80 - th)], fill=c_sh, width=5)
            d.line([(sx, 80), (sx + (4 if f % 2 == 0 else -4), 80 - th)], fill=c_hi, width=2)

    elif kind == "fx_sand_vortex":
        c_sand = hex_c("#d8a654", fade)
        c_hi = hex_c("#ffe8a6", fade)
        for k in range(5):
            yy = 78 - k * 12
            rw = 8 + k * 4 + (f % 2) * 3
            d.ellipse([cx - rw, yy - 4, cx + rw, yy + 4], outline=(c_hi if k % 2 == 0 else c_sand), width=3)

    elif kind == "fx_celestial_judgment":
        c_g = hex_c("#ffe066", fade)
        c_w = (255, 254, 240, fade)
        pw = 12 if f in (1, 2, 3) else 6
        for px in (24, 48, 72):
            d.rectangle([px - pw // 2, 4, px + pw // 2, 86], fill=c_g)
            d.rectangle([px - max(1, pw // 4), 4, px + max(1, pw // 4), 86], fill=c_w)

    elif kind == "fx_corrupted_rift":
        c_red = hex_c("#ff244e", fade)
        c_purp = hex_c("#a428e8", fade)
        c_core = (255, 224, 240, fade)
        pts = [(cx - 22, 18), (cx - 6, 40), (cx + 10, 56), (cx + 22, 82)]
        d.line(pts, fill=c_purp, width=9 if f in (1, 2, 3) else 5)
        d.line(pts, fill=c_red, width=5 if f in (1, 2, 3) else 3)
        d.line(pts, fill=c_core, width=2)
    return im


def main() -> int:
    VFX_DIR.mkdir(parents=True, exist_ok=True)
    draw_telegraph_ring()
    presets = [
        "fx_claw_rend",
        "fx_heavy_slam",
        "fx_arrow_volley",
        "fx_magma_breath",
        "fx_glacial_spikes",
        "fx_volt_chain",
        "fx_venom_spores",
        "fx_abyss_tidal",
        "fx_solar_nova",
        "fx_aether_beam",
        "fx_shadow_curse",
        "fx_sand_vortex",
        "fx_celestial_judgment",
        "fx_corrupted_rift",
    ]
    for kind in presets:
        strip = Image.new("RGBA", (96 * 6, 96), (0, 0, 0, 0))
        for f in range(6):
            strip.paste(draw_frame_fx(kind, f), (f * 96, 0))
        strip.save(VFX_DIR / f"{kind}.png", format="PNG")
    print(f"[OK] Generated telegraph_ring.png + {len(presets)} pixel-art VFX flipbooks in {VFX_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
