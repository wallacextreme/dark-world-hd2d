"""
Sprint 4 Etapa 4.1 — Giant Boss Pixel-Art Spritesheet (512x512 = 4x4 x 128x128 px)
Generates:
- res://assets/sprites/colosso_magitek_sheet.png
- res://assets/sprites/colosso_magitek_emissive.png
- tools/qa_screenshots/sprint4_boss_sprite_preview.png
Row 0: idle | Row 1: attack | Row 2: charge | Row 3: hit
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SPRITES_DIR = ROOT / "assets" / "sprites"
QA_DIR = ROOT / "tools" / "qa_screenshots"
SPRITES_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

FRAME_W = 128
FRAME_H = 128

# Hue-shifted ramps (cool deep indigo shadows -> warm bronze/slate/gold highlights)
RAMP_IRON = [
    (28, 32, 48), (44, 50, 68), (66, 74, 94), (94, 106, 126), (132, 146, 166), (178, 192, 210)
]
RAMP_BRONZE = [
    (52, 34, 28), (82, 52, 36), (118, 76, 46), (158, 108, 60), (198, 148, 82), (234, 194, 118)
]
RAMP_STONE = [
    (36, 42, 56), (56, 66, 82), (80, 92, 108), (108, 122, 136), (140, 154, 166)
]
RAMP_GOLD = [
    (96, 66, 26), (148, 106, 38), (198, 152, 56), (236, 196, 86), (255, 232, 146)
]
OUTLINE_COL = (12, 14, 20, 255)


def sample_ramp(ramp: list[tuple[int, int, int]], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(0.9999, t))
    scaled = t * (len(ramp) - 1)
    idx = int(scaled)
    frac = scaled - idx
    if frac < 0.35:
        return ramp[idx]
    if frac > 0.65 and idx + 1 < len(ramp):
        return ramp[idx + 1]
    c0, c1 = ramp[idx], ramp[min(idx + 1, len(ramp) - 1)]
    return (int((c0[0] + c1[0]) * 0.5), int((c0[1] + c1[1]) * 0.5), int((c0[2] + c1[2]) * 0.5))


class PixelCanvas:
    def __init__(self, w: int = FRAME_W, h: int = FRAME_H):
        self.w = w
        self.h = h
        self.col = np.zeros((h, w, 4), dtype=np.uint8)
        self.em = np.zeros((h, w, 4), dtype=np.uint8)

    def put(self, x: int, y: int, rgb: tuple[int, int, int], a: int = 255) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.col[y, x] = (rgb[0], rgb[1], rgb[2], a)

    def put_em(self, x: int, y: int, rgb: tuple[int, int, int], a: int = 255) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.col[y, x] = (rgb[0], rgb[1], rgb[2], a)
            self.em[y, x] = (rgb[0], rgb[1], rgb[2], a)

    def shaded_box(
        self,
        x0: float, y0: float, x1: float, y1: float,
        ramp: list[tuple[int, int, int]],
        rivets: bool = False,
        bevel: float = 0.22,
    ) -> None:
        ix0, iy0 = max(0, int(round(x0))), max(0, int(round(y0)))
        ix1, iy1 = min(self.w - 1, int(round(x1))), min(self.h - 1, int(round(y1)))
        bw = max(1.0, float(ix1 - ix0))
        bh = max(1.0, float(iy1 - iy0))
        for y in range(iy0, iy1 + 1):
            ny = (y - iy0) / bh
            for x in range(ix0, ix1 + 1):
                nx = (x - ix0) / bw
                light = 0.62 * (1.0 - nx * 0.55) + 0.38 * (1.0 - ny * 0.65)
                if nx < 0.10 or ny < 0.10:
                    light += bevel
                elif nx > 0.88 or ny > 0.88:
                    light -= bevel
                if (x + y) % 2 == 0:
                    light += 0.03
                self.put(x, y, sample_ramp(ramp, light))
        if rivets and ix1 - ix0 >= 6 and iy1 - iy0 >= 6:
            for rx in (ix0 + 2, ix1 - 2):
                for ry in (iy0 + 2, iy1 - 2):
                    self.put(rx, ry, ramp[0])
                    self.put(rx, max(0, ry - 1), ramp[-1])

    def shaded_ellipse(
        self,
        cx: float, cy: float, rx: float, ry: float,
        ramp: list[tuple[int, int, int]],
        emissive: bool = False,
    ) -> None:
        ix0, iy0 = max(0, int(cx - rx - 1)), max(0, int(cy - ry - 1))
        ix1, iy1 = min(self.w - 1, int(cx + rx + 1)), min(self.h - 1, int(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            dy = (y - cy) / max(ry, 0.5)
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    light = 0.52 + (-dx * 0.32 - dy * 0.34 + nz * 0.36) * 0.65
                    c = sample_ramp(ramp, light)
                    if emissive:
                        self.put_em(x, y, c)
                    else:
                        self.put(x, y, c)

    def shaded_poly(
        self,
        pts: list[tuple[float, float]],
        ramp: list[tuple[int, int, int]],
    ) -> None:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        min_x, max_x = max(0, int(min(xs))), min(self.w - 1, int(max(xs)) + 1)
        min_y, max_y = max(0, int(min(ys))), min(self.h - 1, int(max(ys)) + 1)
        mask_img = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask_img).polygon([(int(round(px)), int(round(py))) for px, py in pts], fill=255)
        m = np.array(mask_img)
        bw = max(1.0, float(max_x - min_x))
        bh = max(1.0, float(max_y - min_y))
        for y in range(min_y, max_y + 1):
            ny = (y - min_y) / bh
            for x in range(min_x, max_x + 1):
                if m[y, x] > 128:
                    nx = (x - min_x) / bw
                    light = 0.72 - nx * 0.35 - ny * 0.36 + (0.04 if (x + y) % 2 == 0 else -0.02)
                    self.put(x, y, sample_ramp(ramp, light))

    def thick_cable(self, x0: float, y0: float, x1: float, y1: float, radius: float, ramp: list[tuple[int, int, int]]) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 4
        for i in range(steps + 1):
            t = i / max(steps, 1)
            mx = x0 + (x1 - x0) * t
            my = y0 + (y1 - y0) * t + math.sin(t * math.pi) * 4.0
            rib = RAMP_IRON if ((i // 3) % 2 == 0) else ramp
            self.shaded_ellipse(mx, my, radius, radius, rib)

    def draw_gear(self, cx: float, cy: float, r_outer: float, r_inner: float, teeth: int, angle: float, ramp: list[tuple[int, int, int]]) -> None:
        self.shaded_ellipse(cx, cy, r_inner, r_inner, ramp)
        for i in range(teeth):
            a = angle + i * (2.0 * math.pi / teeth)
            tx = cx + math.cos(a) * r_outer
            ty = cy + math.sin(a) * r_outer
            self.shaded_ellipse(tx, ty, 3.2, 3.2, ramp)
        self.shaded_ellipse(cx, cy, r_inner * 0.42, r_inner * 0.42, RAMP_IRON)

    def finalize_outline(self) -> tuple[Image.Image, Image.Image]:
        alpha = self.col[:, :, 3] > 128
        padded = np.pad(alpha, 1, mode="constant", constant_values=False)
        neigh = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
        out = self.col.copy()
        out[neigh & (~alpha)] = OUTLINE_COL
        return Image.fromarray(out, "RGBA"), Image.fromarray(self.em, "RGBA")


def draw_colossus_frame(row: int, col_idx: int) -> tuple[Image.Image, Image.Image]:
    c = PixelCanvas(FRAME_W, FRAME_H)

    # Frame kinematics (Boss stands left, faces RIGHT toward party!)
    bob = [0.0, -2.0, 0.0, 1.5][col_idx] if row == 0 else 0.0
    gear_ang = col_idx * 0.42
    lean_x = 0.0
    cannon_dx, cannon_dy = 0.0, 0.0
    gauntlet_dx, gauntlet_dy = 0.0, 0.0
    chest_split = 0.0
    core_flare = 0.0
    muzzle_flash = False
    hit_sparks = False

    if row == 1:  # attack
        if col_idx == 0:
            lean_x, cannon_dx, cannon_dy, gauntlet_dx = -4.0, -5.0, -3.0, -3.0
        elif col_idx == 1:
            lean_x, cannon_dx, cannon_dy, gauntlet_dx = 6.0, 12.0, -4.0, 7.0
            muzzle_flash = True
        elif col_idx == 2:
            lean_x, cannon_dx, cannon_dy, gauntlet_dx = 8.0, 14.0, -2.0, 5.0
            muzzle_flash = True
        else:
            lean_x, cannon_dx, cannon_dy = 2.0, 3.0, 0.0
    elif row == 2:  # charge
        bob = -1.5 if (col_idx % 2 == 1) else 0.0
        chest_split = 2.0 + col_idx * 1.4
        core_flare = 1.0 + col_idx * 0.4
        cannon_dx, cannon_dy = 4.0, -8.0 - col_idx * 1.5
        gauntlet_dx, gauntlet_dy = -2.0, -6.0
    elif row == 3:  # hit
        lean_x = -6.0 if col_idx < 3 else -2.0
        bob = 2.0 if col_idx in (1, 2) else 0.0
        cannon_dx, cannon_dy = -5.0, 3.0
        gauntlet_dx, gauntlet_dy = -6.0, 2.0
        hit_sparks = col_idx in (0, 1, 2)

    cx = 60.0 + lean_x
    cy = 58.0 + bob

    # 1. Back rotating Magitek gears & twin exhaust stacks behind shoulders
    c.draw_gear(cx - 24, cy - 22, 13.0, 9.5, 8, gear_ang, RAMP_BRONZE)
    c.draw_gear(cx + 18, cy - 24, 12.0, 8.5, 8, -gear_ang * 1.2, RAMP_GOLD)
    for ex_x in (cx - 17, cx + 13):
        c.shaded_box(ex_x - 3, cy - 38, ex_x + 3, cy - 20, RAMP_IRON, rivets=False)
        c.shaded_box(ex_x - 4, cy - 41, ex_x + 4, cy - 37, RAMP_BRONZE)

    # 2. Rear Arm (Heavy Hydraulic Piston Gauntlet on Boss's left/far side -> right edge behind chest)
    gx, gy = cx + 22 + gauntlet_dx, cy + 4 + gauntlet_dy
    c.shaded_box(gx - 5, gy - 14, gx + 5, gy + 8, RAMP_IRON, rivets=True)
    c.shaded_ellipse(gx + 3, gy + 12, 10.5, 11.5, RAMP_BRONZE)
    c.shaded_box(gx - 3, gy + 18, gx + 12, gy + 26, RAMP_IRON, rivets=True)
    # Glowing knuckles
    for kx in (gx + 1, gx + 6, gx + 10):
        c.shaded_ellipse(kx, gy + 24, 2.0, 2.0, [(210, 248, 255), (255, 255, 255)], emissive=True)

    # 3. Mechanical Legs & Heavy Clawed Sabatons (feet anchored at y = 118..121)
    for side, lx_off in [(-1, -15), (1, 13)]:
        lx = cx + lx_off + (lean_x * 0.35 if side == 1 else 0.0)
        # Upper thigh armor
        c.shaded_box(lx - 8, cy + 20, lx + 8, cy + 37, RAMP_STONE, rivets=True)
        # Brass knee joint
        c.shaded_ellipse(lx + 1, cy + 38, 7.5, 6.0, RAMP_BRONZE)
        # Shin greave
        c.shaded_poly([
            (lx - 9, cy + 40), (lx + 10, cy + 40),
            (lx + 12, 113), (lx - 10, 113)
        ], RAMP_IRON)
        # Ankle gold trim
        c.shaded_box(lx - 8, 109, lx + 10, 114, RAMP_GOLD)
        # Wide anchored sabaton foot + front toe claw
        c.shaded_poly([
            (lx - 12, 113), (lx + 15, 113),
            (lx + 18, 121), (lx - 13, 121)
        ], RAMP_BRONZE)
        c.shaded_box(lx + 13, 117, lx + 20, 121, RAMP_IRON)

    # 4. Waist Pelvis & Braided Power Cables
    c.shaded_box(cx - 22, cy + 12, cx + 22, cy + 24, RAMP_IRON, rivets=True)
    c.shaded_poly([
        (cx - 7, cy + 13), (cx + 7, cy + 13),
        (cx + 5, cy + 27), (cx - 5, cy + 27)
    ], RAMP_BRONZE)
    c.thick_cable(cx - 18, cy + 6, cx - 22, cy + 20, 2.6, RAMP_GOLD)
    c.thick_cable(cx + 18, cy + 6, cx + 20, cy + 20, 2.6, RAMP_GOLD)

    # 5. Armored Chest Chassis + Split Blast Plates + Central Magitek Reactor Core
    c.shaded_poly([
        (cx - 26, cy - 18), (cx + 27, cy - 18),
        (cx + 22, cy + 14), (cx - 21, cy + 14)
    ], RAMP_STONE)
    # Ribbed inner frame & rune conduits
    c.shaded_box(cx - 14 - chest_split, cy - 12, cx - 4 - chest_split, cy + 10, RAMP_BRONZE, rivets=True)
    c.shaded_box(cx + 4 + chest_split, cy - 12, cx + 14 + chest_split, cy + 10, RAMP_BRONZE, rivets=True)
    # Recessed glowing core socket
    core_r = 7.5 + core_flare * 2.5
    c.shaded_ellipse(cx + 2, cy - 2, core_r + 3.0, core_r + 3.0, RAMP_GOLD)
    c.shaded_ellipse(cx + 2, cy - 2, core_r, core_r, [(160, 235, 255), (225, 252, 255), (255, 255, 255)], emissive=True)
    # Rune slits on chest shoulders
    for sy in (cy - 10, cy - 5, cy):
        c.put_em(int(cx - 17), int(sy), (210, 248, 255))
        c.put_em(int(cx - 16), int(sy), (210, 248, 255))
        c.put_em(int(cx + 18), int(sy), (210, 248, 255))
        c.put_em(int(cx + 19), int(sy), (210, 248, 255))

    # 6. Giant Layered Pauldrons (Shoulders)
    for sx, flip in [(cx - 26, -1), (cx + 25, 1)]:
        c.shaded_poly([
            (sx - 13, cy - 19), (sx + 13, cy - 19),
            (sx + 15 * flip, cy - 4), (sx - 12 * flip, cy - 2)
        ], RAMP_BRONZE)
        c.shaded_box(sx - 11, cy - 22, sx + 11, cy - 15, RAMP_GOLD, rivets=True)
        # Spiked crest
        c.shaded_poly([(sx - 4, cy - 22), (sx + 4, cy - 22), (sx + 2 * flip, cy - 31)], RAMP_IRON)

    # 7. Horned Magitek Helm & Glowing Visor
    hx, hy = cx + 2, cy - 27
    c.shaded_box(hx - 11, hy - 8, hx + 12, hy + 9, RAMP_IRON, rivets=True)
    c.shaded_poly([(hx - 9, hy - 8), (hx + 10, hy - 8), (hx + 5, hy - 15), (hx - 5, hy - 15)], RAMP_GOLD)
    # Swept bronze helm horns
    c.shaded_poly([(hx - 10, hy - 4), (hx - 21, hy - 16), (hx - 13, hy - 1)], RAMP_BRONZE)
    c.shaded_poly([(hx + 10, hy - 4), (hx + 21, hy - 16), (hx + 13, hy - 1)], RAMP_BRONZE)
    # Glowing Visor Slit
    for vx in range(int(hx - 3), int(hx + 10)):
        c.put_em(vx, int(hy - 1), (225, 252, 255))
        c.put_em(vx, int(hy), (255, 255, 255))

    # 8. Foreground Heavy Arm Cannon (on left/front shoulder extending right-forward)
    ac_x = cx - 26 + cannon_dx
    ac_y = cy - 1 + cannon_dy
    c.thick_cable(cx - 18, cy - 10, ac_x - 2, ac_y + 4, 2.5, RAMP_BRONZE)
    c.shaded_box(ac_x - 8, ac_y - 7, ac_x + 8, ac_y + 9, RAMP_IRON, rivets=True)
    # Massive cannon barrel facing right
    c.shaded_box(ac_x + 4, ac_y - 5, ac_x + 34, ac_y + 11, RAMP_BRONZE, rivets=True)
    c.shaded_box(ac_x + 12, ac_y - 7, ac_x + 20, ac_y + 13, RAMP_GOLD)
    c.shaded_box(ac_x + 28, ac_y - 6, ac_x + 37, ac_y + 12, RAMP_IRON)
    # Emissive cannon coils & muzzle core
    for bx in (ac_x + 15, ac_x + 23):
        for by in range(int(ac_y - 3), int(ac_y + 9)):
            c.put_em(int(bx), by, (215, 250, 255))
    c.shaded_ellipse(ac_x + 36, ac_y + 3, 3.5 + core_flare * 1.2, 5.0 + core_flare * 1.2, [(190, 244, 255), (255, 255, 255)], emissive=True)

    # 9. Muzzle flash / Charge arcs / Hit sparks
    if muzzle_flash:
        mx, my = ac_x + 42, ac_y + 3
        c.shaded_ellipse(mx, my, 9.0, 7.0, [(200, 245, 255), (255, 255, 255)], emissive=True)
        for ray in range(5):
            ang = -0.5 + ray * 0.25
            for s in range(12):
                c.put_em(int(mx + math.cos(ang) * s * 1.4), int(my + math.sin(ang) * s * 1.4), (255, 255, 255))

    if row == 2:
        for i in range(6):
            a = col_idx * 0.7 + i * (math.pi / 3.0)
            rad = 18.0 - col_idx * 2.2
            c.shaded_ellipse(cx + 2 + math.cos(a) * rad, cy - 2 + math.sin(a) * rad, 2.2, 2.2, [(200, 245, 255), (255, 255, 255)], emissive=True)

    if hit_sparks:
        for sx, sy in [(cx + 8, cy - 12), (cx - 10, cy + 4), (cx + 16, cy + 8)]:
            c.shaded_ellipse(sx, sy, 2.5, 2.5, [(255, 220, 120), (255, 255, 255)], emissive=True)

    return c.finalize_outline()


def main() -> None:
    sheet = Image.new("RGBA", (FRAME_W * 4, FRAME_H * 4), (0, 0, 0, 0))
    em_sheet = Image.new("RGBA", (FRAME_W * 4, FRAME_H * 4), (0, 0, 0, 0))

    all_colors: set[tuple[int, int, int]] = set()
    for row in range(4):
        for col in range(4):
            frame_img, em_img = draw_colossus_frame(row, col)
            sheet.paste(frame_img, (col * FRAME_W, row * FRAME_H))
            em_sheet.paste(em_img, (col * FRAME_W, row * FRAME_H))
            arr = np.array(frame_img)
            opaque = arr[arr[:, :, 3] > 128][:, :3]
            for rgb in opaque:
                all_colors.add((int(rgb[0]), int(rgb[1]), int(rgb[2])))

    assert len(all_colors) >= 40, f"Expected >= 40 distinct colors, got {len(all_colors)}"
    sheet.save(SPRITES_DIR / "colosso_magitek_sheet.png")
    em_sheet.save(SPRITES_DIR / "colosso_magitek_emissive.png")

    # Inspection preview on dark slate background
    prev = Image.new("RGBA", (FRAME_W * 4, FRAME_H * 4 + 32), (24, 28, 40, 255))
    d = ImageDraw.Draw(prev)
    labels = ["IDLE", "ATTACK", "CHARGE", "HIT"]
    for r in range(4):
        d.line([(0, 32 + r * FRAME_H), (FRAME_W * 4, 32 + r * FRAME_H)], fill=(60, 72, 96, 255))
        d.text((8, 36 + r * FRAME_H), labels[r], fill=(230, 200, 120, 255))
    d.text((10, 8), f"COLOSSO MAGITEK MK-IV | 512x512 (4x4x128) | Colors: {len(all_colors)}", fill=(220, 240, 255, 255))
    prev.alpha_composite(sheet, (0, 32))
    prev.save(QA_DIR / "sprint4_boss_sprite_preview.png")
    print(f"[OK] Generated Colosso Magitek 512x512 spritesheet + emissive mask ({len(all_colors)} colors).")


if __name__ == "__main__":
    main()
