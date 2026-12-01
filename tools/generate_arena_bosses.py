"""Sprint 7 Etapa 7.5 — Remastered 16-Bit SNES/Octopath Pixel-Art Arena Bosses (Curated 24-38 Color Palettes + Bayer Dithering)."""

from __future__ import annotations

import json
import math
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SPRITES_DIR = ROOT / "assets" / "sprites"
POSTERS_DIR = ROOT / "assets" / "ui" / "arena_posters"
UI_DIR = ROOT / "assets" / "ui"
ICONS_DIR = ROOT / "assets" / "icons"
TEX_DIR = ROOT / "assets" / "textures"
AUDIO_DIR = ROOT / "assets" / "audio"
MUSIC_DIR = AUDIO_DIR / "music"
QA_DIR = ROOT / "tools" / "qa_screenshots"

for d in (SPRITES_DIR, POSTERS_DIR, UI_DIR, ICONS_DIR, TEX_DIR, AUDIO_DIR, MUSIC_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUTLINE = (16, 12, 24, 255)
CREASE_DARK = (26, 18, 34)

BAYER4 = (
    (0.0 / 16.0 - 0.5, 8.0 / 16.0 - 0.5, 2.0 / 16.0 - 0.5, 10.0 / 16.0 - 0.5),
    (12.0 / 16.0 - 0.5, 4.0 / 16.0 - 0.5, 14.0 / 16.0 - 0.5, 6.0 / 16.0 - 0.5),
    (3.0 / 16.0 - 0.5, 11.0 / 16.0 - 0.5, 1.0 / 16.0 - 0.5, 9.0 / 16.0 - 0.5),
    (15.0 / 16.0 - 0.5, 7.0 / 16.0 - 0.5, 13.0 / 16.0 - 0.5, 5.0 / 16.0 - 0.5),
)


def sample_ramp_dither(ramp: list[tuple[int, int, int]], lum: float, x: int, y: int) -> tuple[int, int, int]:
    """Quantize strictly to one of the discrete colors in `ramp` using 4x4 Bayer dithering."""
    b = BAYER4[y & 3][x & 3]
    t = max(0.0, min(1.0, lum))
    pos = t * (len(ramp) - 1) + b * 0.58
    idx = max(0, min(len(ramp) - 1, int(round(pos))))
    return ramp[idx]


def _tex_modulate(tex_mode: str, x: int, y: int, lum: float) -> float:
    if tex_mode == "scales":
        row = y // 3
        col = (x + (row & 1) * 2) % 4
        dy = y % 3
        if dy == 2 or col == 0:
            return lum - 0.22
        if dy == 0 and col == 2:
            return lum + 0.14
        return lum
    if tex_mode == "fur":
        tuft = ((x * 5 + (y // 3) * 3) % 7)
        if tuft == 0 and (y % 4 == 3):
            return lum - 0.24
        if tuft in (2, 3) and (y % 3 == 0):
            return lum + 0.12
        return lum
    if tex_mode == "chitin":
        band = y % 5
        if band == 0:
            return lum - 0.25
        if band == 1:
            return lum + 0.16
        return lum
    if tex_mode == "feathers":
        row = y // 4
        col = (x + (row & 1) * 2) % 5
        if col == 0 or (y % 4 == 3):
            return lum - 0.20
        if col == 2 and (y % 4 == 1):
            return lum + 0.16
        return lum
    if tex_mode == "bark":
        ridge = ((x + (y // 4)) % 5)
        if ridge == 0:
            return lum - 0.22
        if ridge == 2:
            return lum + 0.12
        return lum
    if tex_mode == "water":
        curl = ((x // 2 + y // 2) % 4)
        return lum + (0.15 if curl == 1 else (-0.15 if curl == 3 else 0.0))
    return lum


class BossCanvas:
    def __init__(self, w: int = 128, h: int = 128):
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

    def _draw_pixel_cluster(self, x: int, y: int, rgb: tuple[int, int, int], em_col: tuple[int, int, int] | None = None) -> None:
        self.put(x, y, rgb)
        if em_col is not None:
            self.em[y, x] = (em_col[0], em_col[1], em_col[2], 255)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[tuple[int, int, int]],
        tex_mode: str = "",
        light_dir: tuple[float, float] = (-0.55, -0.70),
        em_col: tuple[int, int, int] | None = None,
        with_crease_rim: bool = True,
    ) -> None:
        if rx <= 0.5 or ry <= 0.5:
            return
        x0, x1 = max(0, int(cx - rx - 1)), min(self.w - 1, int(cx + rx + 1))
        y0, y1 = max(0, int(cy - ry - 1)), min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if with_crease_rim and d2 > 0.88 and (dx * light_dir[0] + dy * light_dir[1]) < -0.1:
                        # Subtle inner bottom-right pixel crease
                        self.put(x, y, ramp[0])
                        continue
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    lum = 0.48 + 0.44 * (dx * light_dir[0] + dy * light_dir[1]) + 0.20 * nz
                    lum = _tex_modulate(tex_mode, x, y, lum)
                    c = sample_ramp_dither(ramp, lum, x, y)
                    self._draw_pixel_cluster(x, y, c, em_col if d2 < 0.68 else None)

    def bezier_limb(
        self,
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        w0: float,
        w2: float,
        ramp: list[tuple[int, int, int]],
        tex_mode: str = "",
        emissive: bool = False,
        ribbed: bool = False,
    ) -> None:
        steps = max(14, int((math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + math.hypot(p2[0] - p1[0], p2[1] - p1[1])) * 1.4))
        for k in range(steps + 1):
            t = k / float(steps)
            omt = 1.0 - t
            x = omt * omt * p0[0] + 2.0 * omt * t * p1[0] + t * t * p2[0]
            y = omt * omt * p0[1] + 2.0 * omt * t * p1[1] + t * t * p2[1]
            r = max(1.0, w0 + (w2 - w0) * t)
            if ribbed and (k % 5 == 0):
                self.ellipse(x, y, r + 0.6, r + 0.6, [ramp[0], ramp[0], ramp[1]], tex_mode="", with_crease_rim=False)
            else:
                self.ellipse(x, y, r, r, ramp, tex_mode=tex_mode, em_col=ramp[-1] if emissive else None, with_crease_rim=False)

    def poly_shaded(
        self,
        pts: list[tuple[float, float]],
        ramp: list[tuple[int, int, int]],
        tex_mode: str = "",
        em_edge: bool = False,
    ) -> None:
        im_mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(im_mask).polygon([(int(x), int(y)) for x, y in pts], fill=255)
        mask = np.array(im_mask) > 128
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return
        min_x, max_x = int(xs.min()), int(xs.max())
        min_y, max_y = int(ys.min()), int(ys.max())
        span_x = max(1, max_x - min_x)
        span_y = max(1, max_y - min_y)
        for y, x in zip(ys, xs):
            nx = (x - min_x) / float(span_x)
            ny = (y - min_y) / float(span_y)
            lum = 0.88 - 0.38 * nx - 0.44 * ny
            lum = _tex_modulate(tex_mode, int(x), int(y), lum)
            c = sample_ramp_dither(ramp, lum, int(x), int(y))
            self._draw_pixel_cluster(int(x), int(y), c, c if em_edge else None)

    def stroke(self, pts: list[tuple[float, float]], col: tuple[int, int, int], emissive: bool = False) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
            for k in range(steps + 1):
                u = k / float(steps)
                px = int(round(x0 + (x1 - x0) * u))
                py = int(round(y0 + (y1 - y0) * u))
                if emissive:
                    self.put_em(px, py, col)
                else:
                    self.put(px, py, col)

    def tooth(self, x: float, y: float, dx: float, dy: float, col: tuple[int, int, int]) -> None:
        self.poly_shaded([(x - 2, y), (x + 2, y), (x + dx, y + dy)], [CREASE_DARK, col, col])

    def outline(self) -> None:
        alpha = self.col[:, :, 3] > 20
        out = self.col.copy()
        h, w = alpha.shape
        for y in range(h):
            for x in range(w):
                if not alpha[y, x]:
                    hit = False
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx]:
                            hit = True
                            break
                    if hit:
                        out[y, x] = OUTLINE
        self.col = out


def _apply_pose_shift(row: int, col_i: int) -> tuple[float, float, float]:
    """Return (dx, dy, charge_boost) for idle(0), attack(1), charge(2), hit(3)."""
    if row == 0:
        return (0.0, [0.0, -2.0, -3.0, -1.0][col_i], 0.0)
    if row == 1:
        return ([0.0, 5.0, 10.0, 4.0][col_i], [0.0, -2.0, 1.0, 0.0][col_i], 0.35 if col_i >= 2 else 0.0)
    if row == 2:
        return ([0.0, -2.0, 0.0, 2.0][col_i], [-2.0, -5.0, -4.0, -6.0][col_i], 0.7 + 0.3 * math.sin(col_i * 1.4))
    return ([-4.0, -6.0, -3.0, -1.0][col_i], [1.0, 3.0, 2.0, 0.0][col_i], 0.0)


def draw_behemoth(row: int, ci: int) -> BossCanvas:
    """1. Gorgon Behemoth — Obsidian carapace, shaggy dark-violet mane, ribbed curved horns, magma chest."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_FUR = [(24, 18, 38), (38, 30, 58), (56, 44, 84), (78, 62, 112), (104, 86, 142)]
    R_PLATE = [(48, 34, 44), (74, 48, 58), (108, 68, 76), (144, 96, 98), (182, 128, 122), (214, 166, 152)]
    R_HORN = [(76, 30, 26), (118, 48, 34), (164, 82, 48), (206, 134, 80), (236, 190, 128), (252, 232, 184)]
    R_IRON = [(42, 46, 62), (72, 78, 102), (112, 120, 148), (158, 168, 196)]
    R_EMBER = [(214, 62, 20), (248, 134, 36), (255, 214, 96), (255, 248, 196)]

    # Whipping spiked tail
    c.bezier_limb((34 + dx * 0.5, 84 + dy), (14, 72 + dy), (20, 44 + dy - ch * 4), 7.5, 2.5, R_FUR, tex_mode="fur", ribbed=True)
    c.poly_shaded([(18, 46 + dy), (10, 36 + dy), (24, 40 + dy)], R_IRON)

    # Far leg + armored knee
    c.bezier_limb((42 + dx, 84 + dy), (32 + dx, 100), (34 + dx, 118), 9.5, 6.5, R_FUR, tex_mode="fur")
    c.ellipse(35 + dx, 118, 8, 4, R_IRON, tex_mode="chitin")

    # Muscular hunched back & spiked shoulder carapace
    c.ellipse(56 + dx, 74 + dy, 26, 22, R_FUR, tex_mode="fur")
    c.ellipse(70 + dx, 62 + dy, 22, 19, R_PLATE, tex_mode="chitin")
    c.ellipse(54 + dx, 50 + dy, 16, 13, R_FUR, tex_mode="fur")
    for spx, spy in ((44, 48), (56, 42), (68, 44)):
        c.poly_shaded([(spx + dx - 4, spy + dy + 4), (spx + dx, spy + dy - 10), (spx + dx + 5, spy + dy + 4)], R_HORN)

    # Glowing magma fissure across chest
    c.stroke([(68 + dx, 64 + dy), (76 + dx, 70 + dy), (72 + dx, 78 + dy)], R_EMBER[1], emissive=True)
    c.stroke([(76 + dx, 70 + dy), (82 + dx, 73 + dy)], R_EMBER[2], emissive=True)

    # Front leg & heavy chained fist
    swing = 13.0 if (row == 1 and ci >= 2) else 0.0
    c.bezier_limb((54 + dx, 78 + dy), (56 + dx, 100), (58 + dx, 118), 9.5, 7.0, R_FUR, tex_mode="fur")
    c.bezier_limb((74 + dx, 70 + dy), (92 + dx + swing, 88 + dy), (94 + dx + swing, 114), 10.5, 8.5, R_PLATE, tex_mode="chitin")
    c.ellipse(90 + dx + swing, 104 + dy * 0.4, 9, 4, R_IRON)  # iron shackle cuff
    for clx in (-5, 0, 5):
        c.tooth(94 + dx + swing + clx, 117, 3, 5, R_HORN[-1])

    # Curved ribbed twin bull horns (rear & front) + snarling head
    hx, hy = 86 + dx, 50 + dy
    c.bezier_limb((hx - 2, hy - 8), (hx - 14, hy - 26), (hx - 28, hy - 22), 6.0, 2.0, R_HORN, ribbed=True)
    c.ellipse(hx, hy, 14, 12, R_FUR, tex_mode="fur")
    c.ellipse(hx + 2, hy - 3, 10, 7, R_PLATE, tex_mode="chitin")
    c.bezier_limb((hx + 4, hy - 7), (hx + 18, hy - 28), (hx + 30, hy - 20), 6.5, 2.0, R_HORN, ribbed=True)

    # Snarling jaw with ivory fangs
    c.poly_shaded([(hx + 2, hy + 4), (hx + 20, hy + 4), (hx + 16, hy + 13), (hx + 1, hy + 11)], R_PLATE)
    c.stroke([(hx + 3, hy + 4), (hx + 18, hy + 5)], CREASE_DARK)
    for fx in (hx + 8, hx + 14):
        c.tooth(fx, hy + 5, 1, 4, R_HORN[-1])
        c.tooth(fx + 2, hy + 10, 0, -4, R_HORN[-1])

    eye_col = R_EMBER[1] if row != 2 else R_EMBER[2]
    for ex in (hx + 6, hx + 7, hx + 8):
        c.put_em(int(ex), int(hy - 2), eye_col)
    if ch > 0.2:
        c.ellipse(hx + 16, hy + 3, 5 + ch * 3, 4 + ch * 2, R_EMBER, em_col=R_EMBER[2])
    c.outline()
    return c


def draw_flora(row: int, ci: int) -> BossCanvas:
    """2. Flora Devoradora — Gnarled thorny vine stalks, veined petals, toxic glowing maw."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_BARK = [(24, 46, 28), (38, 76, 40), (58, 114, 52), (88, 152, 66), (126, 188, 86)]
    R_PETAL = [(72, 16, 36), (118, 26, 56), (168, 42, 78), (218, 76, 112), (248, 146, 174)]
    R_FANG = [(186, 178, 148), (226, 220, 194), (252, 248, 232)]
    R_CORE = [(110, 206, 48), (186, 255, 92), (238, 255, 172)]

    # Rooted base & twisted thorny central stalk
    c.ellipse(60, 113, 32, 9, R_BARK, tex_mode="bark")
    c.bezier_limb((54, 114), (42 + dx * 0.4, 86 + dy), (62 + dx, 62 + dy), 11.5, 8.5, R_BARK, tex_mode="bark", ribbed=True)
    whip = 15.0 if (row == 1 and ci >= 2) else 0.0
    c.bezier_limb((50 + dx * 0.4, 92 + dy), (24, 82 + dy), (18, 52 + dy), 6.5, 2.2, R_BARK, tex_mode="bark")
    c.bezier_limb((66 + dx * 0.5, 88 + dy), (92 + whip, 84 + dy), (114 + whip, 64 + dy), 7.0, 2.2, R_BARK, tex_mode="bark")
    # Small thorns along whip tentacles
    c.tooth(32, 78 + dy, -5, -4, R_BARK[-1])
    c.tooth(92 + whip * 0.6, 80 + dy, 4, -5, R_BARK[-1])

    # Layered veined crimson blossom petals
    cx, cy = 68 + dx, 50 + dy
    for ang, rlen, rwid in ((-2.45, 30, 14), (-1.45, 31, 13), (-0.45, 29, 14), (0.65, 27, 13), (2.15, 26, 13)):
        px = cx + math.cos(ang) * rlen * 0.68
        py = cy + math.sin(ang) * rlen * 0.68
        c.ellipse(px, py, rwid + 4, rwid - 1, R_PETAL, tex_mode="feathers")
        c.stroke([(cx, cy), (px, py)], R_PETAL[0])

    # Dark fanged maw & bio-luminescent throat core
    c.ellipse(cx + 8, cy, 18, 15, [(28, 10, 18), (52, 16, 32), (84, 26, 48)])
    for i in range(4):
        fx = cx + 1 + i * 5
        c.tooth(fx, cy - 11, 0, 7, R_FANG[-1])
        c.tooth(fx + 2, cy + 11, 0, -7, R_FANG[-1])
    c.ellipse(cx + 12, cy, 6 + ch * 3, 6 + ch * 3, R_CORE, em_col=R_CORE[1])
    c.outline()
    return c


def draw_spore(row: int, ci: int) -> BossCanvas:
    """2b. Esporo Venenoso — Crisp pixel mushroom imp."""
    c = BossCanvas(64, 64)
    dx, dy, ch = _apply_pose_shift(row, ci)
    dx *= 0.45
    dy *= 0.45
    R_STEM = [(44, 52, 42), (74, 88, 68), (112, 128, 98), (154, 170, 136), (196, 208, 176)]
    R_CAP = [(58, 20, 82), (92, 32, 126), (132, 50, 168), (176, 82, 208), (218, 126, 238)]
    R_SPOT = [(118, 204, 84), (174, 246, 132), (226, 255, 184)]
    c.ellipse(32 + dx, 43 + dy, 9, 11, R_STEM, tex_mode="bark")
    c.ellipse(32 + dx, 27 + dy, 18, 12, R_CAP, tex_mode="chitin")
    for sx, sy, sr in ((22, 24, 3.3), (34, 21, 3.8), (42, 27, 2.8)):
        c.ellipse(sx + dx, sy + dy, sr, sr * 0.85, R_SPOT, em_col=R_SPOT[1])
    for ex in (29, 36):
        c.put_em(int(ex + dx), int(38 + dy), (255, 88, 218))
        c.put_em(int(ex + 1 + dx), int(38 + dy), (255, 88, 218))
    if ch > 0.2:
        c.ellipse(32 + dx, 34 + dy, 4, 3, R_SPOT, em_col=R_SPOT[1])
    c.outline()
    return c


def draw_drake(row: int, ci: int) -> BossCanvas:
    """3. Wyvern Esmeralda — Diamond-scaled wyvern with articulated scalloped leather wings & swept horns."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_SCALE = [(18, 38, 28), (30, 62, 38), (48, 94, 48), (74, 132, 60), (112, 170, 76), (160, 208, 106)]
    R_BELLY = [(102, 76, 38), (144, 112, 52), (186, 152, 74), (224, 192, 108), (248, 228, 164)]
    R_WING = [(52, 24, 20), (84, 38, 28), (124, 60, 38), (168, 90, 50), (210, 132, 68)]
    R_FIRE = [(216, 64, 20), (248, 142, 38), (255, 208, 76), (255, 246, 176)]

    flap = [-4.0, 2.0, -8.0, -2.0][ci] if row != 2 else -10.0
    # Scalloped wing membranes with articulated finger struts
    c.poly_shaded([(52 + dx, 62 + dy), (18 + dx, 20 + flap + dy), (48 + dx, 28 + flap + dy), (72 + dx, 52 + dy)], R_WING, tex_mode="feathers")
    c.poly_shaded([(48 + dx, 66 + dy), (10 + dx, 34 + flap + dy), (22 + dx, 58 + dy), (36 + dx, 66 + dy), (56 + dx, 76 + dy)], R_WING, tex_mode="feathers")
    for wx, wy in ((18 + dx, 20 + flap + dy), (48 + dx, 28 + flap + dy), (10 + dx, 34 + flap + dy)):
        c.stroke([(52 + dx, 62 + dy), (wx, wy)], R_BELLY[1])

    # Sinuous barbed tail + scaled legs
    c.bezier_limb((38 + dx, 84 + dy), (18, 96 + dy), (12, 76 + dy), 8.0, 2.5, R_SCALE, tex_mode="scales", ribbed=True)
    c.bezier_limb((48 + dx, 86 + dy), (42 + dx, 104), (44 + dx, 118), 8.5, 5.5, R_SCALE, tex_mode="scales")
    c.bezier_limb((66 + dx, 88 + dy), (72 + dx, 104), (76 + dx, 118), 8.0, 5.0, R_SCALE, tex_mode="scales")

    # Scaled body & plated gold belly
    c.ellipse(58 + dx, 76 + dy, 22, 18, R_SCALE, tex_mode="scales")
    c.ellipse(64 + dx, 80 + dy, 15, 12, R_BELLY, tex_mode="chitin")

    # Sinuous neck, swept horns & fiery jaw facing RIGHT
    c.bezier_limb((68 + dx, 70 + dy), (80 + dx, 54 + dy), (92 + dx, 46 + dy), 11.0, 8.0, R_SCALE, tex_mode="scales", ribbed=True)
    c.bezier_limb((84 + dx, 40 + dy), (70 + dx, 24 + dy), (60 + dx, 20 + dy), 4.5, 1.5, R_BELLY, ribbed=True)
    c.ellipse(94 + dx, 46 + dy, 14, 10, R_SCALE, tex_mode="scales")
    c.poly_shaded([(96 + dx, 48 + dy), (116 + dx, 50 + dy), (110 + dx, 58 + dy), (92 + dx, 55 + dy)], R_BELLY)
    for tx in (100, 106, 112):
        c.tooth(tx + dx, 51 + dy, 0, 3, R_BELLY[-1])
    for ex in (96, 97, 98):
        c.put_em(int(ex + dx), int(42 + dy), R_FIRE[1])
    if (row == 1 and ci >= 2) or ch > 0.2:
        c.ellipse(114 + dx, 51 + dy, 6 + ch * 3, 4 + ch * 2, R_FIRE, em_col=R_FIRE[1])
    c.outline()
    return c


def draw_sandlion(row: int, ci: int) -> BossCanvas:
    """4. Leão-Formiga Dourado — Segmented chitin scorpion beast, twin serrated pincers, glowing venom tail."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_SHELL = [(60, 28, 16), (94, 46, 22), (138, 70, 28), (182, 102, 38), (222, 142, 60), (248, 192, 106)]
    R_CHITIN = [(36, 20, 18), (58, 32, 24), (88, 48, 32), (122, 70, 42)]
    R_GOLD = [(158, 116, 40), (208, 162, 62), (246, 214, 114)]
    R_VENOM = [(52, 182, 176), (108, 232, 220), (178, 255, 246), (236, 255, 255)]

    # 5-segment arched chitin scorpion tail + venom sting
    c.bezier_limb((36 + dx, 74 + dy), (10 + dx, 50 + dy), (32 + dx, 24 + dy), 9.0, 4.0, R_SHELL, tex_mode="chitin", ribbed=True)
    c.bezier_limb((32 + dx, 24 + dy), (44 + dx, 20 + dy), (52 + dx, 28 + dy), 4.0, 2.0, R_CHITIN, ribbed=True)
    c.ellipse(53 + dx, 29 + dy, 4, 3, R_VENOM, em_col=R_VENOM[2])

    # 6 jointed insectoid legs
    for lx in (38, 54, 70):
        c.bezier_limb((lx + dx, 84 + dy), (lx - 10 + dx, 98), (lx - 10 + dx, 118), 4.5, 2.0, R_CHITIN, ribbed=True)
        c.bezier_limb((lx + 10 + dx, 86 + dy), (lx + 20 + dx, 100), (lx + 18 + dx, 118), 4.5, 2.0, R_CHITIN, ribbed=True)

    # Segmented thorax & heavy bronze-ochre carapace with gilded collar trim
    c.ellipse(52 + dx, 76 + dy, 24, 16, R_CHITIN, tex_mode="chitin")
    c.ellipse(58 + dx, 70 + dy, 22, 14, R_SHELL, tex_mode="chitin")
    c.ellipse(72 + dx, 69 + dy, 10, 12, R_GOLD, tex_mode="chitin")

    # Serrated colossal pincers facing right
    snap = 10.0 if (row == 1 and ci >= 2) else 0.0
    c.bezier_limb((74 + dx, 72 + dy), (92 + dx + snap, 64 + dy), (104 + dx + snap, 56 + dy), 8.0, 7.0, R_SHELL, tex_mode="chitin")
    c.poly_shaded([(100 + dx + snap, 50 + dy), (122 + dx + snap, 44 + dy), (114 + dx + snap, 56 + dy)], R_SHELL, tex_mode="chitin")
    c.poly_shaded([(100 + dx + snap, 60 + dy), (120 + dx + snap, 66 + dy), (112 + dx + snap, 56 + dy)], R_SHELL, tex_mode="chitin")
    c.bezier_limb((70 + dx, 82 + dy), (88 + dx + snap, 88 + dy), (104 + dx + snap, 92 + dy), 8.0, 6.5, R_GOLD, tex_mode="chitin")

    c.ellipse(84 + dx, 70 + dy, 13, 11, R_SHELL, tex_mode="chitin")
    c.tooth(92 + dx, 76 + dy, 4, 4, R_GOLD[-1])
    for ey in (66, 70):
        c.put_em(int(91 + dx), int(ey + dy), R_VENOM[2])
        c.put_em(int(92 + dx), int(ey + dy), R_VENOM[2])
    if ch > 0.2:
        c.ellipse(84 + dx, 68 + dy, 5, 5, R_VENOM, em_col=R_VENOM[2])
    c.outline()
    return c


def draw_leviathan(row: int, ci: int) -> BossCanvas:
    """5. Leviatã Abissal — Scaled sea-dragon erupting from foaming pixel whirlpool, serrated shark maw."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_SHARK = [(18, 30, 54), (30, 50, 82), (46, 78, 118), (72, 112, 152), (104, 146, 186), (144, 184, 218)]
    R_BELLY = [(114, 128, 152), (150, 166, 188), (188, 202, 222), (228, 236, 246)]
    R_FIN = [(26, 62, 78), (44, 98, 114), (74, 144, 158), (118, 192, 204)]
    R_WATER = [(20, 86, 158), (44, 148, 224), (102, 208, 255), (192, 244, 255)]
    R_SCAR = [(152, 36, 48), (206, 72, 80)]

    # Churning whirlpool base
    c.ellipse(62, 110, 42, 12, R_WATER, tex_mode="water", em_col=R_WATER[2])
    c.ellipse(62, 112, 28, 7, R_WATER[1:], tex_mode="water", em_col=R_WATER[3])

    # Jagged dorsal fin + arching scaled body
    c.poly_shaded([(48 + dx, 54 + dy), (28 + dx, 14 + dy), (62 + dx, 42 + dy)], R_FIN, tex_mode="feathers")
    c.bezier_limb((40 + dx, 104), (48 + dx, 76 + dy), (88 + dx, 48 + dy), 24.0, 15.0, R_SHARK, tex_mode="scales")
    c.ellipse(72 + dx, 72 + dy, 15, 19, R_BELLY, tex_mode="chitin")

    # Pectoral fins + battle scars + glowing runes
    c.poly_shaded([(60 + dx, 72 + dy), (30 + dx, 84 + dy), (56 + dx, 92 + dy)], R_FIN, tex_mode="feathers")
    c.poly_shaded([(82 + dx, 72 + dy), (104 + dx, 88 + dy), (80 + dx, 86 + dy)], R_FIN, tex_mode="feathers")
    c.stroke([(56 + dx, 58 + dy), (66 + dx, 68 + dy)], R_SCAR[1])
    c.stroke([(64 + dx, 55 + dy), (72 + dx, 64 + dy)], R_SCAR[1])
    c.stroke([(48 + dx, 84 + dy), (54 + dx, 78 + dy)], R_WATER[2], emissive=True)

    # Serrated shark maw with gleaming white triangular teeth
    c.poly_shaded([(82 + dx, 36 + dy), (116 + dx, 44 + dy), (98 + dx, 54 + dy), (80 + dx, 50 + dy)], R_SHARK, tex_mode="scales")
    c.poly_shaded([(82 + dx, 56 + dy), (112 + dx, 64 + dy), (94 + dx, 68 + dy), (78 + dx, 62 + dy)], R_BELLY)
    for tx in (86, 92, 98, 104):
        c.tooth(tx + dx, 52 + dy, 1, 5, R_BELLY[-1])
        c.tooth(tx + 2 + dx, 62 + dy, 0, -4, R_BELLY[-1])
    for ex in (92, 93, 94):
        c.put_em(int(ex + dx), int(43 + dy), R_WATER[2])
    if ch > 0.2:
        c.ellipse(62, 108, 36, 9, R_WATER, tex_mode="water", em_col=R_WATER[3])
    c.outline()
    return c


def draw_phoenix(row: int, ci: int) -> BossCanvas:
    """6. Fênix Solar Eterna — Fanned feathered wings, triple crown plumes, golden breastplate, tail ribbons."""
    c = BossCanvas(128, 128)
    dx, dy, ch = _apply_pose_shift(row, ci)
    R_CRIMSON = [(86, 18, 22), (126, 26, 22), (172, 44, 22), (218, 78, 26), (246, 134, 38)]
    R_GOLD = [(118, 62, 18), (166, 98, 24), (210, 146, 36), (244, 198, 66), (255, 242, 156)]
    R_PLUME = [(74, 28, 56), (118, 42, 78), (178, 62, 76), (234, 106, 62)]
    R_SOLAR = [(255, 212, 92), (255, 246, 184), (255, 255, 234)]

    wing_y = [-6.0, 2.0, -10.0, -2.0][ci] if row != 2 else -12.0
    # Trailing tail ribbons + deep plum wing back-coverts
    c.bezier_limb((52 + dx, 78 + dy), (32 + dx, 94 + dy), (12 + dx, 114), 8.5, 2.5, R_CRIMSON, tex_mode="feathers", emissive=True)
    c.bezier_limb((58 + dx, 82 + dy), (42 + dx, 102), (26 + dx, 120), 6.5, 2.0, R_GOLD, tex_mode="feathers", emissive=True)
    c.bezier_limb((64 + dx, 84 + dy), (56 + dx, 106), (44 + dx, 122), 5.0, 1.5, R_PLUME, tex_mode="feathers")

    # Fanned feathered wings (deep plum outer tips + crimson mid + golden inner coverts)
    c.poly_shaded([(56 + dx, 62 + dy), (10 + dx, 20 + wing_y + dy), (22 + dx, 54 + dy), (46 + dx, 74 + dy)], R_PLUME, tex_mode="feathers")
    c.poly_shaded([(70 + dx, 58 + dy), (116 + dx, 16 + wing_y + dy), (108 + dx, 50 + dy), (78 + dx, 70 + dy)], R_PLUME, tex_mode="feathers")
    c.poly_shaded([(55 + dx, 60 + dy), (18 + dx, 28 + wing_y + dy), (32 + dx, 54 + dy), (46 + dx, 68 + dy)], R_CRIMSON, tex_mode="feathers", em_edge=True)
    c.poly_shaded([(71 + dx, 57 + dy), (108 + dx, 24 + wing_y + dy), (98 + dx, 50 + dy), (78 + dx, 64 + dy)], R_CRIMSON, tex_mode="feathers", em_edge=True)
    c.poly_shaded([(54 + dx, 58 + dy), (26 + dx, 36 + wing_y + dy), (44 + dx, 58 + dy)], R_GOLD, tex_mode="feathers", em_edge=True)
    c.poly_shaded([(72 + dx, 56 + dy), (102 + dx, 30 + wing_y + dy), (82 + dx, 56 + dy)], R_GOLD, tex_mode="feathers", em_edge=True)

    # Radiant armored breast & talons
    c.ellipse(64 + dx, 66 + dy, 15, 20, R_CRIMSON, tex_mode="feathers", em_col=R_CRIMSON[-1])
    c.ellipse(64 + dx, 66 + dy, 9, 13, R_GOLD, tex_mode="chitin", em_col=R_GOLD[-1])
    c.bezier_limb((58 + dx, 84 + dy), (56 + dx, 96), (55 + dx, 106), 3.0, 1.8, R_GOLD)
    c.bezier_limb((70 + dx, 84 + dy), (73 + dx, 96), (75 + dx, 106), 3.0, 1.8, R_GOLD)

    # Triple flame crest crown & regal beak
    c.poly_shaded([(60 + dx, 42 + dy), (50 + dx, 16 + dy), (66 + dx, 30 + dy)], R_GOLD, em_edge=True)
    c.poly_shaded([(68 + dx, 40 + dy), (72 + dx, 12 + dy), (78 + dx, 32 + dy)], R_CRIMSON, em_edge=True)
    c.ellipse(72 + dx, 42 + dy, 10, 9, R_GOLD, tex_mode="feathers", em_col=R_GOLD[-1])
    c.poly_shaded([(80 + dx, 40 + dy), (95 + dx, 44 + dy), (80 + dx, 48 + dy)], R_SOLAR)
    for ex in (75, 76, 77):
        c.put_em(int(ex + dx), int(40 + dy), R_SOLAR[2])
    if ch > 0.2:
        c.ellipse(64 + dx, 66 + dy, 12 + ch * 4, 12 + ch * 4, R_SOLAR, em_col=R_SOLAR[1])
    c.outline()
    return c


BOSS_BUILDERS = [
    ("arena_behemoth", 128, draw_behemoth, "poster_behemoth.png"),
    ("arena_flora", 128, draw_flora, "poster_flora.png"),
    ("arena_spore", 64, draw_spore, ""),
    ("arena_drake", 128, draw_drake, "poster_drake.png"),
    ("arena_sandlion", 128, draw_sandlion, "poster_sandlion.png"),
    ("arena_leviathan", 128, draw_leviathan, "poster_leviathan.png"),
    ("arena_phoenix", 128, draw_phoenix, "poster_phoenix.png"),
]


def build_sheets_and_posters() -> None:
    preview = Image.new("RGBA", (960, 420), (22, 24, 34, 255))
    pd = ImageDraw.Draw(preview)

    for idx, (key, fw, fn, poster_name) in enumerate(BOSS_BUILDERS):
        sheet = Image.new("RGBA", (fw * 4, fw * 4), (0, 0, 0, 0))
        em_sheet = Image.new("RGBA", (fw * 4, fw * 4), (0, 0, 0, 0))
        first_frame = None
        for r in range(4):
            for c_i in range(4):
                cell = fn(r, c_i)
                im_c = Image.fromarray(cell.col, "RGBA")
                im_e = Image.fromarray(cell.em, "RGBA")
                sheet.paste(im_c, (c_i * fw, r * fw))
                em_sheet.paste(im_e, (c_i * fw, r * fw))
                if r == 0 and c_i == 0:
                    first_frame = im_c

        sheet.save(SPRITES_DIR / f"{key}_sheet.png")
        em_sheet.save(SPRITES_DIR / f"{key}_emissive.png")

        # Count unique opaque colors
        arr = np.array(sheet)
        opaque = arr[arr[:, :, 3] > 20][:, :3]
        colors = len(np.unique(opaque.reshape(-1, 3), axis=0))
        print(f"  [{key}] sheet={sheet.size} opaque_colors={colors}")
        assert (14 if key == "arena_spore" else 18) <= colors <= 44, f"{key} color count out of pixel-art budget: {colors}"

        if poster_name and first_frame is not None:
            first_frame.save(POSTERS_DIR / poster_name)

        px = 20 + (idx % 4) * 235
        py = 20 + (idx // 4) * 200
        thumb = first_frame.resize((128, 128), Image.NEAREST) if fw != 128 else first_frame
        preview.alpha_composite(thumb, (px + 42, py + 12))
        pd.text((px + 26, py + 148), f"{key} ({colors}c)", fill=(235, 225, 195, 255))

    preview.save(QA_DIR / "arena_bosses_preview.png")
    preview.save(QA_DIR / "sprint7_bosses_sheet_aaa.png")
    print(f"[OK] Saved {QA_DIR / 'sprint7_bosses_sheet_aaa.png'}")

    # Aged ornate parchment background (440x560)
    w, h = 440, 560
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge_x = np.abs(xx - w * 0.5) / (w * 0.5)
    edge_y = np.abs(yy - h * 0.5) / (h * 0.5)
    vign = np.clip(np.maximum(edge_x ** 2.2, edge_y ** 2.2), 0.0, 1.0)
    grain = 0.5 * np.sin(xx * 0.14 + yy * 0.07) + 0.5 * np.cos(xx * 0.09 - yy * 0.16)
    r_ch = 216.0 - vign * 68.0 + grain * 5.0
    g_ch = 190.0 - vign * 66.0 + grain * 4.0
    b_ch = 140.0 - vign * 56.0 + grain * 3.0
    parch = np.stack([np.clip(r_ch, 0, 255), np.clip(g_ch, 0, 255), np.clip(b_ch, 0, 255), np.full_like(r_ch, 255)], axis=2).astype(np.uint8)
    pim = Image.fromarray(parch, "RGBA")
    pdraw = ImageDraw.Draw(pim)
    pdraw.rectangle([8, 8, w - 9, h - 9], outline=(76, 52, 28, 255), width=4)
    pdraw.rectangle([16, 16, w - 17, h - 17], outline=(142, 104, 48, 255), width=2)
    pdraw.rectangle([24, 24, w - 25, 72], fill=(64, 44, 26, 225), outline=(198, 156, 74, 255), width=2)
    pim.save(UI_DIR / "arena_poster_bg.png")
    print(f"[OK] Saved {UI_DIR / 'arena_poster_bg.png'}")


def build_icons() -> None:
    icon_specs = [
        ("icon_arena_axe.png", [(8, 2, 13, 7, (196, 206, 220)), (7, 3, 9, 13, (148, 92, 46)), (10, 3, 12, 6, (236, 72, 64))]),
        ("icon_thorn_cloak.png", [(4, 3, 11, 13, (46, 112, 62)), (3, 7, 12, 13, (88, 164, 78)), (6, 2, 9, 4, (198, 58, 88))]),
        ("icon_dragon_staff.png", [(7, 4, 8, 14, (166, 122, 60)), (5, 2, 10, 5, (86, 212, 246)), (4, 3, 6, 4, (244, 206, 98))]),
        ("icon_desert_fang.png", [(5, 2, 10, 8, (238, 186, 86)), (7, 7, 11, 13, (250, 232, 166)), (9, 11, 11, 14, (255, 255, 220))]),
        ("icon_champion_cuirass.png", [(4, 3, 11, 12, (82, 118, 168)), (5, 4, 10, 8, (226, 184, 76)), (3, 4, 5, 7, (198, 152, 56)), (10, 4, 12, 7, (198, 152, 56))]),
        ("icon_champion_seal.png", [(3, 3, 12, 12, (218, 162, 44)), (5, 5, 10, 10, (255, 96, 38)), (7, 7, 8, 8, (255, 246, 178))]),
    ]
    for name, boxes in icon_specs:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x0, y0, x1, y1, col in boxes:
            d.rectangle([x0, y0, x1, y1], fill=(*col, 255), outline=(18, 16, 24, 255))
        im.save(ICONS_DIR / name)
    print("[OK] Generated 6 16x16 Arena equipment icons (arena_sand managed by upgrade_hd2d_textures.py)")


def write_wav_mono(path: Path, data: np.ndarray, sr: int = 44100) -> None:
    pcm = np.clip(data * 32767.0, -32768.0, 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_audio() -> None:
    sr = 44100
    rng = np.random.default_rng(303)

    n1 = int(1.4 * sr)
    t1 = np.arange(n1, dtype=np.float32) / float(sr)
    noise = rng.uniform(-1.0, 1.0, n1).astype(np.float32)
    roar = 0.5 * (noise + np.roll(noise, 1))
    roar = 0.6 * roar + 0.4 * np.roll(roar, 3)
    env1 = np.sin(np.pi * np.clip(t1 / 1.4, 0.0, 1.0)) ** 0.7
    claps = np.zeros(n1, dtype=np.float32)
    for ctime in np.linspace(0.08, 1.18, 22):
        idx = int(ctime * sr)
        cl = min(1400, n1 - idx)
        if cl > 0:
            tc = np.arange(cl, dtype=np.float32) / float(sr)
            claps[idx : idx + cl] += rng.uniform(-0.4, 0.4, cl) * np.exp(-32.0 * tc)
    write_wav_mono(AUDIO_DIR / "crowd_cheer.wav", (roar * 0.36 + claps * 0.35) * env1 * 0.72, sr)

    n2 = int(1.1 * sr)
    t2 = np.arange(n2, dtype=np.float32) / float(sr)
    env2 = np.clip(t2 / 0.04, 0.0, 1.0) * np.exp(-1.5 * np.maximum(0.0, t2 - 0.15))
    horn = (
        0.55 * np.sin(2 * np.pi * 220.0 * t2) + 0.25 * np.sin(2 * np.pi * 440.0 * t2)
        + 0.45 * np.sin(2 * np.pi * 330.0 * t2) + 0.20 * np.sin(2 * np.pi * 660.0 * t2)
    )
    write_wav_mono(AUDIO_DIR / "arena_horn.wav", horn * env2 * 0.55, sr)

    n3 = int(1.2 * sr)
    t3 = np.arange(n3, dtype=np.float32) / float(sr)
    f3 = 520.0 + 680.0 * np.sin(np.pi * t3 / 1.2) + 32.0 * np.sin(2 * np.pi * 24.0 * t3)
    ph3 = 2.0 * np.pi * np.cumsum(f3, dtype=np.float64) / float(sr)
    env3 = np.clip(t3 / 0.05, 0.0, 1.0) * np.exp(-2.2 * np.maximum(0.0, t3 - 0.1))
    cry = (0.65 * np.sin(ph3) + 0.35 * np.sin(2.0 * ph3)).astype(np.float32) * env3 * 0.65
    write_wav_mono(AUDIO_DIR / "phoenix_cry.wav", cry, sr)

    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import generate_music as gm

    bpm = 138.0
    spb = 60.0 / bpm
    bars = 12
    buf = np.zeros((int(round(bars * 4 * spb * sr)), 2), dtype=np.float32)
    roots = [45, 45, 48, 50, 41, 43, 45, 45, 43, 45, 48, 52]
    for bar, rt in enumerate(roots):
        b0 = bar * 4.0
        for sub in range(8):
            bn = rt - 12 if sub % 2 == 0 else rt
            gm.add_circular(buf, b0 + sub * 0.5, spb, gm.synth_instrument(gm.midi_to_hz(bn), 0.36 * spb, "bass", 0.85), gain=0.46)
        for v in gm.chord_notes(rt, "m" if rt in (45, 52) else "M"):
            gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(v + 12), 3.6 * spb, "pad", 0.35), gain=0.22)
        for db in (0.0, 1.5, 2.0, 3.0):
            gm.add_circular(buf, b0 + db, spb, gm.synth_drum("kick", 0.72, rng), gain=0.40)
        for sb in (1.0, 3.0):
            gm.add_circular(buf, b0 + sb, spb, gm.synth_drum("snare", 0.65, rng), gain=0.34)
    hero_mel = [
        (0.0, 69, 0.75), (0.75, 72, 0.75), (1.5, 76, 1.5), (3.0, 74, 1.0),
        (4.0, 76, 2.0), (6.0, 79, 1.0), (7.0, 76, 1.0),
        (8.0, 81, 1.5), (9.5, 79, 0.5), (10.0, 77, 1.5), (11.5, 76, 0.5),
        (12.0, 74, 3.0),
        (16.0, 77, 1.5), (17.5, 79, 0.5), (18.0, 81, 2.0),
        (20.0, 79, 1.5), (21.5, 77, 0.5), (22.0, 76, 2.0),
        (24.0, 74, 1.5), (25.5, 76, 0.5), (26.0, 77, 1.0), (27.0, 79, 1.0),
        (28.0, 81, 3.5),
        (32.0, 79, 1.5), (33.5, 81, 0.5), (34.0, 84, 2.0),
        (36.0, 83, 1.5), (37.5, 81, 0.5), (38.0, 79, 2.0),
        (40.0, 77, 1.5), (41.5, 76, 0.5), (42.0, 74, 2.0),
        (44.0, 76, 3.5),
    ]
    for st, nt, dur in hero_mel:
        gm.add_circular(buf, st, spb, gm.synth_instrument(gm.midi_to_hz(nt), dur * spb * 0.9, "lead_brass", 0.92), gain=0.52)
    buf = gm.apply_subtle_stereo_delay(buf, spb, 0.14)
    rms_db, peak_db = gm.finalize_and_write(MUSIC_DIR / "bgm_colosseum.wav", buf)
    print(f"[OK] Generated 3 Arena SFX + bgm_colosseum.wav (rms={rms_db:.1f} dBFS peak={peak_db:.1f} dBFS)")


def update_manifest() -> None:
    mpath = ROOT / "assets" / "asset_manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    for key, fw, _, _ in BOSS_BUILDERS:
        manifest[key] = {
            "path": f"res://assets/sprites/{key}_sheet.png",
            "emissive_path": f"res://assets/sprites/{key}_emissive.png",
            "frame_w": fw,
            "frame_h": fw,
            "hframes": 4,
            "vframes": 4,
            "rows": {"idle": 0, "walk": 0, "attack": 1, "cast": 2, "charge": 2, "hit": 3},
        }
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[OK] Updated res://assets/asset_manifest.json with 7 Colosseum sprites (preserved existing entries)")


if __name__ == "__main__":
    build_sheets_and_posters()
    build_icons()
    build_audio()
    update_manifest()
