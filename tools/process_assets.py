"""
Sprint 2 Task 3 — Clean Octopath-Style Pixel-Art PBR Textures (Low Noise, Smooth Sobel)
plus 16x16 Icons & 11 16-bit WAV SFX.
NOTE: Does NOT overwrite real spritesheets or asset_manifest.json managed by fetch_real_sprites.py.
"""
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEXTURES_DIR = ROOT / "assets" / "textures"
ICONS_DIR = ROOT / "assets" / "icons"
AUDIO_DIR = ROOT / "assets" / "audio"

for d in (TEXTURES_DIR, ICONS_DIR, AUDIO_DIR):
    d.mkdir(parents=True, exist_ok=True)


def smooth_height(h: np.ndarray, passes: int = 1) -> np.ndarray:
    out = h.copy()
    for _ in range(passes):
        out = (
            out * 0.4
            + (
                np.roll(out, 1, axis=0)
                + np.roll(out, -1, axis=0)
                + np.roll(out, 1, axis=1)
                + np.roll(out, -1, axis=1)
            )
            * 0.15
        )
    return out


def compute_sobel_normal_and_roughness(
    height_map: np.ndarray, strength: float = 0.90, base_rough: float = 0.78
) -> tuple[Image.Image, Image.Image]:
    sm = smooth_height(height_map, passes=1)
    gx = (
        np.roll(sm, -1, axis=1) - np.roll(sm, 1, axis=1)
    ) * 2.0 + (
        np.roll(np.roll(sm, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, -1, axis=0), 1, axis=1)
        + np.roll(np.roll(sm, 1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), 1, axis=1)
    )
    gy = (
        np.roll(sm, -1, axis=0) - np.roll(sm, 1, axis=0)
    ) * 2.0 + (
        np.roll(np.roll(sm, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), -1, axis=1)
        + np.roll(np.roll(sm, -1, axis=0), 1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), 1, axis=1)
    )

    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(sm)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= norm
    ny /= norm
    nz /= norm

    rgb = np.stack([
        ((nx * 0.5 + 0.5) * 255.0).clip(0, 255),
        ((ny * 0.5 + 0.5) * 255.0).clip(0, 255),
        ((nz * 0.5 + 0.5) * 255.0).clip(0, 255),
    ], axis=-1).astype(np.uint8)

    rough = np.clip((base_rough - (sm - 0.5) * 0.16) * 255.0, 35, 240).astype(np.uint8)
    rough_rgb = np.stack([rough, rough, rough], axis=-1)
    return Image.fromarray(rgb, "RGB"), Image.fromarray(rough_rgb, "RGB")


def make_clean_pixel_texture(name: str, seed: int, size: int = 128) -> None:
    rng = np.random.default_rng(seed)
    gs = size // 2  # 64x64 pixel-art grid upscaled 2x Nearest
    soft_noise = smooth_height(rng.uniform(-1.0, 1.0, (gs, gs)), passes=2)
    h = np.full((gs, gs), 0.55, dtype=np.float32)
    albedo = np.zeros((gs, gs, 3), dtype=np.float32)

    if name in ("cobblestone", "bridge_stone"):
        # Clean rounded warm-slate paving stones with soft charcoal-brown mortar (zero static!)
        base = np.array([84, 86, 98], dtype=np.float32) if name == "cobblestone" else np.array([98, 96, 102], dtype=np.float32)
        mortar_col = np.array([44, 42, 48], dtype=np.float32)
        rows, cols = 4, 4  # Larger, readable 16x16 paving blocks
        cell_h, cell_w = gs // rows, gs // cols
        for y in range(gs):
            r = y // cell_h
            offset = (cell_w // 2) if (r % 2 == 1) else 0
            for x in range(gs):
                c = ((x + offset) % gs) // cell_w
                lx = (x + offset) % cell_w
                ly = y % cell_h
                corner = (lx in (0, cell_w - 1) and ly in (0, cell_h - 1)) or (lx == 1 and ly == 1)
                mortar = (lx == 0 or ly == 0 or corner)
                if mortar:
                    h[y, x] = 0.25
                    albedo[y, x] = mortar_col
                else:
                    stone_tint = ((r * 17 + c * 31 + seed) % 7 - 3) * 2.2
                    bevel = 1.07 if (ly == 1 or lx == 1) else (0.93 if (ly == cell_h - 1 or lx == cell_w - 1) else 1.0)
                    h[y, x] = 0.72 + soft_noise[y, x] * 0.04
                    albedo[y, x] = (base + stone_tint + soft_noise[y, x] * 3.5) * bevel

    elif name == "stone_wall":
        # Warm dressed medieval stone blocks with gentle shading
        base = np.array([106, 99, 96], dtype=np.float32)
        mortar_col = np.array([56, 51, 50], dtype=np.float32)
        cell_h, cell_w = 16, 32
        for y in range(gs):
            r = y // cell_h
            off = (cell_w // 2) if (r % 2 == 1) else 0
            for x in range(gs):
                c = ((x + off) % gs) // cell_w
                lx = (x + off) % cell_w
                ly = y % cell_h
                if lx == 0 or ly == 0:
                    h[y, x] = 0.28
                    albedo[y, x] = mortar_col
                else:
                    tint = ((r * 11 + c * 23) % 7 - 3) * 2.5
                    bevel = 1.06 if ly == 1 else (0.94 if ly == cell_h - 1 else 1.0)
                    h[y, x] = 0.68 + soft_noise[y, x] * 0.05
                    albedo[y, x] = (base + tint + soft_noise[y, x] * 3.5) * bevel

    elif name == "plaster_wall":
        # Warm muted parchment plaster for half-timbered 2nd story
        base = np.array([164, 152, 134], dtype=np.float32)
        for y in range(gs):
            grad = 0.94 + 0.08 * math.sin(y / gs * math.pi)
            for x in range(gs):
                h[y, x] = 0.56 + soft_noise[y, x] * 0.04
                albedo[y, x] = base * grad + soft_noise[y, x] * 4.5

    elif name == "roof_slate":
        # Scalloped overlapping blue-slate shingles
        base = np.array([56, 68, 96], dtype=np.float32)
        for y in range(gs):
            r = y // 8
            off = 4 if (r % 2 == 1) else 0
            for x in range(gs):
                c = ((x + off) % gs) // 8
                lx = (x + off) % 8
                ly = y % 8
                if ly == 7:
                    h[y, x] = 0.30
                    albedo[y, x] = base * 0.68
                elif lx == 0:
                    h[y, x] = 0.42
                    albedo[y, x] = base * 0.80
                else:
                    tint = ((r * 7 + c * 13) % 5 - 2) * 3.0
                    hi = 1.08 if ly == 0 else 1.0
                    h[y, x] = 0.65 + (7 - ly) * 0.02
                    albedo[y, x] = (base + tint + soft_noise[y, x] * 3.0) * hi

    elif name == "wood_planks":
        # Rich dark oak planks & beams
        base = np.array([86, 60, 42], dtype=np.float32)
        for y in range(gs):
            plank = y // 16
            ly = y % 16
            for x in range(gs):
                grain = math.sin((x * 0.22 + plank * 3.1) + math.sin(y * 0.3) * 0.5) * 3.2
                if ly == 0:
                    h[y, x] = 0.30
                    albedo[y, x] = base * 0.65
                else:
                    h[y, x] = 0.60 + soft_noise[y, x] * 0.03
                    albedo[y, x] = base + grain + soft_noise[y, x] * 2.5

    elif name == "bark":
        base = np.array([76, 56, 44], dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                ridge = math.sin(x * 0.42 + math.sin(y * 0.16) * 0.8)
                h[y, x] = 0.55 + ridge * 0.14
                albedo[y, x] = base + ridge * 7.0 + soft_noise[y, x] * 3.0

    elif name == "foliage_leaves":
        base = np.array([46, 86, 62], dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                cluster = math.sin(x * 0.35) * math.cos(y * 0.35)
                h[y, x] = 0.58 + cluster * 0.14
                albedo[y, x] = base + np.array([cluster * 8, cluster * 14, cluster * 6]) + soft_noise[y, x] * 3.5

    elif name == "interior_wood":
        base = np.array([104, 74, 48], dtype=np.float32)
        for y in range(gs):
            ly = y % 8
            for x in range(gs):
                grain = math.sin(x * 0.18 + (y // 8) * 2.1) * 3.0
                if ly == 0:
                    h[y, x] = 0.32
                    albedo[y, x] = base * 0.72
                else:
                    h[y, x] = 0.60 + soft_noise[y, x] * 0.02
                    albedo[y, x] = base + grain + soft_noise[y, x] * 2.0

    elif name == "rug_fabric":
        base = np.array([128, 42, 46], dtype=np.float32)
        gold = np.array([204, 168, 86], dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                border = (x < 4 or x >= gs - 4 or y < 4 or y >= gs - 4)
                inner = (x in (7, gs - 8) or y in (7, gs - 8))
                h[y, x] = 0.54
                if border or inner:
                    albedo[y, x] = gold
                else:
                    albedo[y, x] = base + ((x + y) % 2) * 4.0 + soft_noise[y, x] * 2.5

    elif name == "dirt_road":
        base = np.array([76, 66, 56], dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                track = math.sin(y * 0.18 + x * 0.05) * 4.0
                h[y, x] = 0.52 + soft_noise[y, x] * 0.06
                albedo[y, x] = base + track + soft_noise[y, x] * 4.5

    elif name == "brick_wall":
        # Warm medieval terracotta/ochre library bricks with dark warm mortar
        base = np.array([124, 68, 52], dtype=np.float32)
        mortar_col = np.array([52, 42, 38], dtype=np.float32)
        cell_h, cell_w = 8, 16
        for y in range(gs):
            r = y // cell_h
            off = (cell_w // 2) if (r % 2 == 1) else 0
            for x in range(gs):
                c = ((x + off) % gs) // cell_w
                lx = (x + off) % cell_w
                ly = y % cell_h
                if lx == 0 or ly == 0:
                    h[y, x] = 0.26
                    albedo[y, x] = mortar_col
                else:
                    tint = ((r * 13 + c * 29 + seed) % 7 - 3) * 3.0
                    bevel = 1.06 if (ly == 1 or lx == 1) else (0.93 if ly == cell_h - 1 else 1.0)
                    h[y, x] = 0.70 + soft_noise[y, x] * 0.04
                    albedo[y, x] = (base + tint + soft_noise[y, x] * 3.5) * bevel

    elif name == "ruins_stone":
        base = np.array([70, 82, 102], dtype=np.float32)
        mortar_col = np.array([34, 40, 52], dtype=np.float32)
        cell_h, cell_w = 16, 32
        for y in range(gs):
            r = y // cell_h
            off = (cell_w // 2) if (r % 2 == 1) else 0
            for x in range(gs):
                c = ((x + off) % gs) // cell_w
                lx = (x + off) % cell_w
                ly = y % cell_h
                fissure = (lx == 14 and 3 <= ly <= 11) or (ly == 7 and 14 <= lx <= 21)
                if lx == 0 or ly == 0 or fissure:
                    h[y, x] = 0.25
                    albedo[y, x] = mortar_col
                else:
                    tint = ((r * 19 + c * 13 + seed) % 7 - 3) * 2.5
                    bevel = 1.07 if (ly == 1 or lx == 1) else (0.92 if ly == cell_h - 1 else 1.0)
                    h[y, x] = 0.72 + soft_noise[y, x] * 0.04
                    albedo[y, x] = (base + tint + soft_noise[y, x] * 3.0) * bevel

    elif name == "magitek_bronze":
        base = np.array([138, 100, 62], dtype=np.float32)
        seam_col = np.array([62, 46, 36], dtype=np.float32)
        patina_col = np.array([76, 128, 114], dtype=np.float32)
        for y in range(gs):
            ly = y % 32
            for x in range(gs):
                lx = x % 32
                rivet = (lx in (3, 28) and ly in (3, 28))
                if lx == 0 or ly == 0:
                    h[y, x] = 0.30
                    albedo[y, x] = seam_col
                elif rivet:
                    h[y, x] = 0.85
                    albedo[y, x] = base * 1.24
                elif (lx == 1 or ly == 1) and ((x + y) % 5 == 0):
                    h[y, x] = 0.62
                    albedo[y, x] = patina_col
                else:
                    bevel = 1.08 if (lx == 1 or ly == 1) else (0.92 if (lx == 31 or ly == 31) else 1.0)
                    h[y, x] = 0.65 + soft_noise[y, x] * 0.03
                    albedo[y, x] = (base + soft_noise[y, x] * 3.5) * bevel

    elif name == "ruins_floor_tile":
        base = np.array([60, 70, 88], dtype=np.float32)
        inlay = np.array([106, 90, 64], dtype=np.float32)
        grout = np.array([28, 32, 44], dtype=np.float32)
        for y in range(gs):
            ly = y % 16
            for x in range(gs):
                lx = x % 16
                if lx == 0 or ly == 0:
                    h[y, x] = 0.24
                    albedo[y, x] = grout
                elif (lx in (2, 13) and 2 <= ly <= 13) or (ly in (2, 13) and 2 <= lx <= 13):
                    h[y, x] = 0.68
                    albedo[y, x] = inlay
                else:
                    bevel = 1.05 if (lx == 1 or ly == 1) else 1.0
                    h[y, x] = 0.62 + soft_noise[y, x] * 0.03
                    albedo[y, x] = (base + soft_noise[y, x] * 3.0) * bevel

    elif name == "conduit_glow":
        bronze = np.array([76, 58, 44], dtype=np.float32)
        cyan = np.array([72, 232, 255], dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                dx = abs(x - gs * 0.5)
                if dx < 6:
                    h[y, x] = 0.78
                    albedo[y, x] = cyan * (1.0 - dx * 0.04)
                else:
                    h[y, x] = 0.45 + soft_noise[y, x] * 0.04
                    albedo[y, x] = bronze + soft_noise[y, x] * 3.0

    albedo_img = Image.fromarray(albedo.clip(0, 255).astype(np.uint8), "RGB").resize((size, size), Image.Resampling.NEAREST)
    h_up = np.repeat(np.repeat(h, 2, axis=0), 2, axis=1)
    base_rough = 0.66 if name == "cobblestone" else 0.82
    norm_img, rough_img = compute_sobel_normal_and_roughness(h_up, strength=0.90, base_rough=base_rough)

    albedo_img.save(TEXTURES_DIR / f"{name}.png")
    norm_img.save(TEXTURES_DIR / f"{name}_normal.png")
    rough_img.save(TEXTURES_DIR / f"{name}_roughness.png")


def make_special_textures() -> None:
    # Warm amber window glow (no pure white blowout; smooth amber gradient)
    win = Image.new("RGB", (64, 64), (218, 132, 46))
    d = ImageDraw.Draw(win)
    d.rectangle([4, 4, 59, 59], fill=(248, 168, 64))
    d.rectangle([12, 12, 51, 51], fill=(255, 192, 92))
    # Dark oak frame edges
    d.rectangle([0, 0, 63, 2], fill=(42, 30, 22))
    d.rectangle([0, 61, 63, 63], fill=(42, 30, 22))
    d.rectangle([0, 0, 2, 63], fill=(42, 30, 22))
    d.rectangle([61, 0, 63, 63], fill=(42, 30, 22))
    win.resize((128, 128), Image.Resampling.NEAREST).save(TEXTURES_DIR / "window_glow.png")

    # Tileable water normal maps (128x128)
    for idx, freq_x, freq_y, phase in [("a", 3.0, 5.0, 0.0), ("b", 4.0, 3.0, 1.3)]:
        yy, xx = np.mgrid[0:128, 0:128]
        u = xx / 128.0 * 2.0 * math.pi
        v = yy / 128.0 * 2.0 * math.pi
        w = (
            0.5 * np.sin(u * freq_x + v * 2.0 + phase)
            + 0.35 * np.cos(v * freq_y - u * 2.0)
            + 0.15 * np.sin(u * 7.0 + v * 6.0)
        )
        nimg, _ = compute_sobel_normal_and_roughness(w * 0.5 + 0.5, strength=2.2, base_rough=0.1)
        nimg.save(TEXTURES_DIR / f"water_normal_{idx}.png")


def build_extra_icons() -> None:
    def save_icon(fname: str, draw_fn) -> None:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        draw_fn(d)
        # Add clean 1px dark pixel outline
        arr = np.array(im, dtype=np.uint8)
        alpha = arr[:, :, 3] > 0
        padded = np.pad(alpha, 1, mode="constant", constant_values=False)
        neigh = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
        out = arr.copy()
        out[neigh & (~alpha)] = (16, 14, 24, 255)
        Image.fromarray(out, "RGBA").save(ICONS_DIR / fname)

    save_icon("icon_spear.png", lambda d: (
        d.line([(2, 13), (11, 4)], fill=(140, 100, 62, 255), width=2),
        d.polygon([(10, 5), (14, 1), (12, 6)], fill=(255, 224, 72, 255)),
    ))
    save_icon("icon_greatsword.png", lambda d: (
        d.line([(3, 12), (13, 2)], fill=(195, 214, 236, 255), width=3),
        d.line([(2, 9), (6, 13)], fill=(196, 164, 88, 255), width=2),
    ))
    save_icon("icon_cuirass.png", lambda d: (
        d.polygon([(3, 3), (12, 3), (14, 6), (12, 8), (12, 13), (3, 13), (3, 8), (1, 6)], fill=(142, 46, 56, 255)),
        d.rectangle([6, 5, 9, 11], fill=(214, 180, 92, 255)),
    ))
    save_icon("icon_mist_cloak.png", lambda d: (
        d.polygon([(6, 2), (10, 2), (13, 13), (2, 13)], fill=(96, 138, 178, 255)),
        d.rectangle([6, 2, 10, 4], fill=(216, 226, 242, 255)),
    ))
    save_icon("icon_ember_amulet.png", lambda d: (
        d.ellipse([4, 4, 12, 12], outline=(218, 168, 72, 255), width=2),
        d.ellipse([6, 6, 10, 10], fill=(248, 86, 36, 255)),
    ))
    save_icon("icon_guardian_brooch.png", lambda d: (
        d.polygon([(4, 3), (11, 3), (13, 8), (8, 13), (2, 8)], fill=(218, 182, 84, 255)),
        d.rectangle([6, 6, 9, 9], fill=(92, 212, 238, 255)),
    ))
    save_icon("icon_eclipse_blade.png", lambda d: (
        d.line([(2, 13), (13, 2)], fill=(250, 96, 52, 255), width=3),
        d.line([(3, 12), (12, 3)], fill=(255, 224, 110, 255), width=1),
        d.line([(2, 9), (6, 13)], fill=(230, 178, 72, 255), width=2),
    ))
    save_icon("icon_colossus_core.png", lambda d: (
        d.polygon([(8, 2), (13, 6), (13, 10), (8, 13), (2, 10), (2, 6)], fill=(212, 166, 70, 255)),
        d.polygon([(8, 4), (11, 8), (8, 11), (4, 8)], fill=(86, 236, 255, 255)),
        d.rectangle([7, 7, 8, 8], fill=(255, 255, 255, 255)),
    ))
    save_icon("icon_shadow_daggers.png", lambda d: (
        d.line([(2, 12), (9, 3)], fill=(176, 186, 212, 255), width=2),
        d.line([(6, 13), (13, 5)], fill=(138, 124, 186, 255), width=2),
        d.rectangle([2, 11, 4, 13], fill=(92, 66, 128, 255)),
        d.rectangle([6, 12, 8, 14], fill=(92, 66, 128, 255)),
    ))
    save_icon("icon_ranger_tunic.png", lambda d: (
        d.polygon([(4, 2), (11, 2), (13, 6), (11, 13), (4, 13), (2, 6)], fill=(58, 72, 66, 255)),
        d.rectangle([6, 4, 9, 12], fill=(96, 118, 98, 255)),
        d.rectangle([4, 9, 11, 10], fill=(132, 92, 54, 255)),
    ))
    save_icon("icon_solar_mace.png", lambda d: (
        d.line([(3, 13), (10, 6)], fill=(138, 96, 52, 255), width=2),
        d.ellipse([7, 2, 14, 9], fill=(244, 198, 74, 255)),
        d.rectangle([9, 4, 12, 7], fill=(255, 240, 176, 255)),
    ))
    save_icon("icon_solar_vestments.png", lambda d: (
        d.polygon([(4, 2), (11, 2), (13, 13), (2, 13)], fill=(228, 218, 194, 255)),
        d.rectangle([6, 3, 9, 12], fill=(230, 178, 68, 255)),
        d.rectangle([4, 2, 11, 4], fill=(242, 198, 86, 255)),
    ))
    save_icon("icon_scholar_amulet.png", lambda d: (
        d.polygon([(8, 2), (13, 6), (8, 13), (3, 6)], fill=(214, 172, 74, 255)),
        d.ellipse([6, 5, 10, 9], fill=(94, 198, 248, 255)),
        d.rectangle([7, 6, 8, 7], fill=(235, 250, 255, 255)),
    ))
    print("[OK] Generated Sprint 3 + Sprint 4 + Sprint 8 16x16 item icons.")


def _write_wav(filename: str, samples: np.ndarray, sr: int = 22050) -> None:
    clipped = np.clip(samples, -0.95, 0.95)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(AUDIO_DIR / filename), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_sprint4_sfx() -> None:
    sr = 22050
    rng = np.random.default_rng(404)

    # 1. lever_pull.wav (mechanical clunk + rising latch click)
    t1 = np.linspace(0.0, 0.34, int(sr * 0.34), endpoint=False)
    env1 = np.exp(-t1 * 10.0)
    click = np.where(t1 > 0.14, np.sin(2.0 * math.pi * (420.0 + (t1 - 0.14) * 1400.0) * t1) * np.exp(-(t1 - 0.14) * 18.0), 0.0)
    clunk = np.sin(2.0 * math.pi * (140.0 - t1 * 180.0) * t1) * env1 * 0.55 + rng.normal(0.0, 0.15, len(t1)) * np.exp(-t1 * 24.0)
    _write_wav("lever_pull.wav", (clunk + click * 0.6) * 0.85, sr)

    # 2. puzzle_error.wav (dissonant descending buzz)
    t2 = np.linspace(0.0, 0.45, int(sr * 0.45), endpoint=False)
    f_a = 210.0 - t2 * 180.0
    f_b = 223.0 - t2 * 195.0
    buzz = (np.sign(np.sin(2.0 * math.pi * f_a * t2)) + np.sign(np.sin(2.0 * math.pi * f_b * t2))) * 0.30
    _write_wav("puzzle_error.wav", buzz * np.exp(-t2 * 4.5), sr)

    # 3. door_unseal.wav (deep stone rumble + harmonic chime)
    t3 = np.linspace(0.0, 1.15, int(sr * 1.15), endpoint=False)
    rumble = (np.sin(2.0 * math.pi * 58.0 * t3) * 0.45 + rng.normal(0.0, 0.25, len(t3))) * np.sin(math.pi * t3 / 1.15)
    chime = np.where(t3 > 0.35, (np.sin(2.0 * math.pi * 528.0 * t3) + 0.5 * np.sin(2.0 * math.pi * 792.0 * t3)) * np.exp(-(t3 - 0.35) * 3.8) * 0.55, 0.0)
    _write_wav("door_unseal.wav", rumble * 0.6 + chime, sr)

    # 4. boss_roar.wav (metallic horn growl + sub-bass sweep)
    t4 = np.linspace(0.0, 1.05, int(sr * 1.05), endpoint=False)
    f_growl = 95.0 + 40.0 * np.sin(t4 * 12.0) - t4 * 32.0
    roar = (np.tanh(np.sin(2.0 * math.pi * f_growl * t4) * 2.5) * 0.55 + np.sin(2.0 * math.pi * 190.0 * t4) * 0.25 + rng.normal(0.0, 0.14, len(t4)))
    env4 = np.minimum(1.0, t4 * 12.0) * np.exp(-np.maximum(0.0, t4 - 0.25) * 3.2)
    _write_wav("boss_roar.wav", roar * env4 * 0.9, sr)

    # 5. boss_charge.wav (rising reactor whine with tremolo)
    t5 = np.linspace(0.0, 0.95, int(sr * 0.95), endpoint=False)
    phase = 2.0 * math.pi * (180.0 * t5 + 320.0 * t5 * t5)
    trem = 0.65 + 0.35 * np.sin(2.0 * math.pi * 16.0 * t5)
    _write_wav("boss_charge.wav", np.sin(phase) * trem * np.minimum(1.0, t5 * 4.0) * 0.75, sr)

    # 6. boss_ultimate.wav (massive plasma blast + shockwave)
    t6 = np.linspace(0.0, 1.25, int(sr * 1.25), endpoint=False)
    blast = np.sin(2.0 * math.pi * (120.0 * np.exp(-t6 * 2.2) + 42.0) * t6) * 0.65 + rng.normal(0.0, 0.45, len(t6)) * np.exp(-t6 * 2.8)
    _write_wav("boss_ultimate.wav", np.tanh(blast * 1.6) * np.exp(-t6 * 1.9) * 0.9, sr)

    # 7. crystal_heal.wav (ascending crystalline bell arpeggio)
    t7 = np.linspace(0.0, 0.85, int(sr * 0.85), endpoint=False)
    heal = np.zeros_like(t7)
    for idx_n, freq in enumerate([523.25, 659.25, 783.99, 1046.50]):
        start = idx_n * 0.09
        note = np.where(t7 >= start, (np.sin(2.0 * math.pi * freq * (t7 - start)) + 0.4 * np.sin(4.0 * math.pi * freq * (t7 - start))) * np.exp(-(t7 - start) * 6.0), 0.0)
        heal += note * 0.35
    _write_wav("crystal_heal.wav", heal, sr)
    print("[OK] Generated 7 Sprint 4 16-bit WAV SFX.")


def build_sprint5_sfx() -> None:
    sr = 22050
    rng = np.random.default_rng(505)

    # 1. level_up.wav (bright ascending 16-bit fanfare arpeggio)
    t_lv = np.linspace(0.0, 1.05, int(sr * 1.05), endpoint=False)
    lv = np.zeros_like(t_lv)
    for st, freq, dur in [(0.0, 523.25, 0.14), (0.11, 659.25, 0.14), (0.22, 783.99, 0.16), (0.34, 1046.50, 0.65)]:
        note = np.where((t_lv >= st) & (t_lv <= st + dur), np.sin(2.0 * math.pi * freq * (t_lv - st)) * np.exp(-(t_lv - st) * 5.0), 0.0)
        harm = np.where((t_lv >= st) & (t_lv <= st + dur), np.sin(4.0 * math.pi * freq * (t_lv - st)) * np.exp(-(t_lv - st) * 8.0) * 0.35, 0.0)
        lv += (note + harm) * 0.45
    _write_wav("level_up.wav", lv, sr)

    # 2. magic_ice.wav (crystalline chime shatter)
    t_ic = np.linspace(0.0, 0.65, int(sr * 0.65), endpoint=False)
    ice = (
        np.sin(2.0 * math.pi * 1480.0 * t_ic) * 0.35
        + np.sin(2.0 * math.pi * 2217.0 * t_ic) * 0.30
        + rng.normal(0.0, 0.25, len(t_ic)) * np.exp(-t_ic * 14.0)
    ) * np.exp(-t_ic * 6.5)
    _write_wav("magic_ice.wav", ice, sr)

    # 3. magic_buff.wav (warm golden harmonic shield chime)
    t_bf = np.linspace(0.0, 0.70, int(sr * 0.70), endpoint=False)
    bf = (
        np.sin(2.0 * math.pi * 440.0 * t_bf)
        + 0.7 * np.sin(2.0 * math.pi * 554.37 * t_bf)
        + 0.5 * np.sin(2.0 * math.pi * 659.25 * t_bf)
    ) * 0.32 * np.exp(-t_bf * 4.2) * np.minimum(1.0, t_bf * 16.0)
    _write_wav("magic_buff.wav", bf, sr)

    # 4. magic_meteor.wav (whistle descent + deep explosion boom)
    t_mt = np.linspace(0.0, 1.15, int(sr * 1.15), endpoint=False)
    whistle = np.where(t_mt < 0.38, np.sin(2.0 * math.pi * (850.0 - t_mt * 1400.0) * t_mt) * 0.45, 0.0)
    boom = np.where(t_mt >= 0.35, (np.sin(2.0 * math.pi * (92.0 * np.exp(-(t_mt - 0.35) * 3.0) + 34.0) * (t_mt - 0.35)) * 0.65 + rng.normal(0.0, 0.45, len(t_mt))) * np.exp(-(t_mt - 0.35) * 3.4), 0.0)
    _write_wav("magic_meteor.wav", whistle + np.tanh(boom * 1.4) * 0.8, sr)
    print("[OK] Generated 4 Sprint 5 16-bit WAV SFX.")


def build_sprint8_sfx() -> None:
    sr = 22050
    # 1. ui_talk.wav (soft crisp 16-bit dialogue typewriter blip)
    t_tk = np.linspace(0.0, 0.048, int(sr * 0.048), endpoint=False)
    talk = (np.sin(2.0 * math.pi * 620.0 * t_tk) * 0.45 + np.sin(2.0 * math.pi * 1240.0 * t_tk) * 0.16) * np.exp(-t_tk * 58.0) * np.minimum(1.0, t_tk * 220.0)
    _write_wav("ui_talk.wav", talk * 0.55, sr)

    # 2. quest_complete.wav (bright celebratory 4-note chord fanfare)
    t_qc = np.linspace(0.0, 0.90, int(sr * 0.90), endpoint=False)
    qc = np.zeros_like(t_qc)
    for st, freq in [(0.0, 587.33), (0.09, 739.99), (0.18, 880.0), (0.28, 1174.66)]:
        qc += np.where(t_qc >= st, np.sin(2.0 * math.pi * freq * (t_qc - st)) * np.exp(-(t_qc - st) * 5.2) * 0.32, 0.0)
    _write_wav("quest_complete.wav", qc, sr)
    print("[OK] Generated Sprint 8 SFX (ui_talk.wav, quest_complete.wav).")


def build_textures() -> None:
    sets = [
        "cobblestone", "stone_wall", "plaster_wall", "roof_slate",
        "wood_planks", "bridge_stone", "foliage_leaves", "bark",
        "interior_wood", "rug_fabric", "dirt_road", "brick_wall",
        "ruins_stone", "magitek_bronze", "ruins_floor_tile", "conduit_glow",
    ]
    for idx, name in enumerate(sets):
        make_clean_pixel_texture(name, seed=201 + idx * 17, size=128)
    make_special_textures()
    build_extra_icons()
    build_sprint4_sfx()
    build_sprint5_sfx()
    build_sprint8_sfx()
    print(f"[OK] Generated {len(sets)} clean Octopath-style PBR texture sets + window_glow + water normals.")


if __name__ == "__main__":
    build_textures()
