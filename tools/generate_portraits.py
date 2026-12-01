"""
Sprint 8 Task 2 — Generate 10 crisp 96x96 pixel-art portraits (48x48 hand-pixelled grid upscaled 2x Nearest)
in res://assets/ui/portraits/ plus contact sheet tools/qa_screenshots/sprint8_portraits_preview.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PORTRAITS_DIR = ROOT / "assets" / "ui" / "portraits"
QA_DIR = ROOT / "tools" / "qa_screenshots"
PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)


def _shade(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(rgb[0] * factor))),
        max(0, min(255, int(rgb[1] * factor))),
        max(0, min(255, int(rgb[2] * factor))),
    )


def draw_portrait(spec: dict) -> Image.Image:
    # 48x48 pixel-art bust -> 96x96 Nearest
    img = Image.new("RGBA", (48, 48), (18, 22, 34, 255))
    d = ImageDraw.Draw(img)

    bg_top = spec["bg_top"]
    bg_bot = spec["bg_bot"]
    for y in range(48):
        t = y / 47.0
        col = tuple(int(bg_top[i] * (1 - t) + bg_bot[i] * t) for i in range(3)) + (255,)
        d.line([(0, y), (47, y)], fill=col)

    # Subtle radial backlight behind bust
    glow = spec.get("glow", _shade(bg_bot, 1.5))
    d.ellipse([8, 6, 40, 42], fill=glow + (255,))
    d.ellipse([12, 10, 36, 38], fill=_shade(glow, 1.18) + (255,))

    outline = (16, 14, 22, 255)
    skin = spec["skin"]
    skin_sh = _shade(skin, 0.80)
    skin_hi = _shade(skin, 1.10)
    hair = spec["hair"]
    hair_sh = _shade(hair, 0.72)
    hair_hi = _shade(hair, 1.24)
    eyes = spec["eyes"]
    armor = spec["armor"]
    armor_sh = _shade(armor, 0.70)
    armor_hi = _shade(armor, 1.25)
    cape = spec["cape"]
    trim = spec.get("trim", (214, 178, 86))

    # Back cape / long hair behind neck
    d.polygon([(7, 47), (12, 32), (36, 32), (41, 47)], fill=cape + (255,), outline=outline)
    if spec.get("long_hair"):
        d.polygon([(12, 14), (10, 40), (18, 40), (18, 18)], fill=hair_sh + (255,))
        d.polygon([(30, 18), (30, 40), (38, 40), (36, 14)], fill=hair_sh + (255,))

    # Shoulders & Torso
    d.polygon([(8, 47), (11, 35), (19, 32), (29, 32), (37, 35), (40, 47)], fill=armor + (255,), outline=outline)
    d.polygon([(12, 36), (18, 34), (18, 46), (10, 46)], fill=armor_hi + (255,))
    d.polygon([(30, 34), (36, 36), (38, 46), (30, 46)], fill=armor_sh + (255,))

    # Pauldrons / collar / apron
    if spec.get("pauldrons"):
        d.ellipse([7, 33, 18, 42], fill=armor_hi + (255,), outline=outline)
        d.ellipse([30, 33, 41, 42], fill=armor + (255,), outline=outline)
        d.rectangle([10, 35, 14, 37], fill=trim + (255,))
        d.rectangle([33, 35, 37, 37], fill=trim + (255,))
    elif spec.get("apron"):
        d.polygon([(16, 34), (32, 34), (35, 47), (13, 47)], fill=spec["apron"] + (255,), outline=outline)

    # Trim / pendant / clasp
    d.polygon([(20, 32), (24, 39), (28, 32)], fill=trim + (255,))
    d.rectangle([22, 34, 26, 36], fill=_shade(trim, 1.2) + (255,))

    # Neck
    d.rectangle([21, 27, 27, 34], fill=skin_sh + (255,))
    d.rectangle([22, 28, 25, 33], fill=skin + (255,))

    # Head base
    d.ellipse([15, 10, 33, 30], fill=skin + (255,), outline=outline)
    d.arc([16, 12, 32, 29], 20, 160, fill=skin_sh + (255,))
    d.rectangle([19, 13, 27, 17], fill=skin_hi + (255,))

    # Ears
    d.rectangle([14, 19, 16, 23], fill=skin_sh + (255,))
    d.rectangle([32, 19, 34, 23], fill=skin_sh + (255,))

    # Eyes & eyebrows
    ey = 20
    d.rectangle([18, ey - 2, 22, ey - 2], fill=hair_sh + (255,))
    d.rectangle([26, ey - 2, 30, ey - 2], fill=hair_sh + (255,))
    d.rectangle([18, ey, 21, ey + 2], fill=(244, 246, 252, 255))
    d.rectangle([27, ey, 30, ey + 2], fill=(244, 246, 252, 255))
    d.rectangle([19, ey, 21, ey + 2], fill=eyes + (255,))
    d.rectangle([27, ey, 29, ey + 2], fill=eyes + (255,))
    d.point((19, ey), fill=(255, 255, 255, 255))
    d.point((27, ey), fill=(255, 255, 255, 255))

    # Nose & mouth
    d.point((24, 23), fill=skin_sh + (255,))
    d.line([(22, 26), (26, 26)], fill=_shade(skin_sh, 0.78) + (255,))

    # Spectacles / scar / beard
    if spec.get("beard"):
        d.polygon([(16, 24), (20, 32), (24, 34), (28, 32), (32, 24), (28, 28), (20, 28)], fill=hair + (255,), outline=outline)
        d.line([(21, 25), (27, 25)], fill=hair_hi + (255,))
    if spec.get("glasses"):
        d.rectangle([17, 19, 22, 23], outline=(224, 198, 120, 255))
        d.rectangle([26, 19, 31, 23], outline=(224, 198, 120, 255))
        d.line([(22, 21), (26, 21)], fill=(224, 198, 120, 255))
    if spec.get("scar"):
        d.line([(28, 16), (31, 24)], fill=(190, 95, 92, 255))

    # Hair / Hood / Circlet
    if spec.get("hood"):
        hood = spec["hood"]
        hood_sh = _shade(hood, 0.65)
        hood_hi = _shade(hood, 1.32)
        d.polygon([(11, 28), (13, 10), (24, 5), (35, 10), (37, 28), (33, 15), (24, 12), (15, 15)], fill=hood + (255,), outline=outline)
        d.polygon([(14, 13), (24, 7), (31, 11), (23, 10)], fill=hood_hi + (255,))
        d.line([(15, 16), (17, 28)], fill=hood_sh + (255,))
    else:
        # Crown of hair
        d.polygon([(14, 18), (15, 9), (24, 7), (33, 9), (34, 18), (30, 13), (24, 14), (18, 13)], fill=hair + (255,), outline=outline)
        # Hair highlights & bangs
        d.polygon([(17, 10), (24, 8), (30, 10), (25, 12)], fill=hair_hi + (255,))
        if spec.get("parted"):
            d.polygon([(15, 15), (20, 12), (21, 18), (16, 19)], fill=hair + (255,))
            d.polygon([(27, 12), (33, 15), (32, 19), (26, 17)], fill=hair_sh + (255,))
        else:
            d.polygon([(15, 14), (24, 12), (33, 14), (31, 18), (24, 15), (17, 18)], fill=hair + (255,))

    if spec.get("circlet"):
        d.line([(16, 13), (32, 13)], fill=trim + (255,))
        d.rectangle([23, 11, 25, 14], fill=(255, 224, 120, 255))

    if spec.get("weapon_peek"):
        wcol = spec["weapon_peek"]
        d.line([(39, 14), (34, 34)], fill=wcol + (255,), width=2)
        d.line([(39, 14), (36, 26)], fill=(250, 252, 255, 255), width=1)

    # Ornate inner pixel-art border
    d.rectangle([0, 0, 47, 47], outline=trim + (255,))
    d.rectangle([1, 1, 46, 46], outline=outline)

    return img.resize((96, 96), Image.Resampling.NEAREST)


SPECS = {
    "vael": {
        "bg_top": (22, 30, 56), "bg_bot": (44, 58, 96), "glow": (62, 82, 128),
        "skin": (244, 206, 178), "hair": (228, 178, 66), "eyes": (68, 142, 228),
        "armor": (146, 158, 176), "cape": (132, 38, 46), "trim": (224, 188, 92),
        "pauldrons": True, "parted": True, "weapon_peek": (188, 208, 228),
    },
    "lyra": {
        "bg_top": (18, 38, 62), "bg_bot": (32, 74, 110), "glow": (54, 110, 152),
        "skin": (246, 214, 192), "hair": (226, 232, 242), "eyes": (58, 196, 228),
        "armor": (38, 134, 148), "cape": (42, 68, 142), "trim": (122, 216, 240),
        "long_hair": True, "circlet": True,
    },
    "kael": {
        "bg_top": (22, 18, 38), "bg_bot": (48, 36, 74), "glow": (74, 58, 108),
        "skin": (236, 198, 172), "hair": (38, 36, 48), "eyes": (176, 122, 242),
        "armor": (46, 48, 60), "cape": (28, 28, 36), "trim": (162, 136, 210),
        "hood": (36, 38, 48), "weapon_peek": (168, 182, 212),
    },
    "sera": {
        "bg_top": (48, 32, 22), "bg_bot": (98, 68, 38), "glow": (146, 106, 56),
        "skin": (246, 212, 184), "hair": (236, 192, 82), "eyes": (218, 142, 42),
        "armor": (196, 156, 62), "cape": (152, 42, 46), "trim": (244, 212, 108),
        "long_hair": True, "pauldrons": True, "circlet": True,
    },
    "clara": {
        "bg_top": (46, 26, 22), "bg_bot": (94, 52, 36), "glow": (134, 78, 48),
        "skin": (244, 204, 176), "hair": (132, 74, 48), "eyes": (94, 146, 86),
        "armor": (144, 58, 64), "cape": (92, 44, 44), "trim": (232, 188, 114),
        "long_hair": True, "apron": (228, 216, 196),
    },
    "borin": {
        "bg_top": (44, 22, 16), "bg_bot": (108, 46, 24), "glow": (152, 68, 34),
        "skin": (228, 178, 148), "hair": (106, 62, 38), "eyes": (96, 118, 142),
        "armor": (104, 70, 48), "cape": (64, 42, 32), "trim": (232, 142, 58),
        "beard": True, "apron": (72, 48, 34),
    },
    "orin": {
        "bg_top": (28, 24, 44), "bg_bot": (62, 52, 88), "glow": (98, 82, 128),
        "skin": (238, 198, 172), "hair": (192, 196, 206), "eyes": (78, 128, 168),
        "armor": (76, 62, 102), "cape": (52, 42, 74), "trim": (218, 184, 102),
        "beard": True, "glasses": True,
    },
    "alden": {
        "bg_top": (34, 28, 24), "bg_bot": (78, 62, 46), "glow": (118, 92, 64),
        "skin": (238, 196, 168), "hair": (92, 58, 38), "eyes": (88, 118, 82),
        "armor": (122, 86, 54), "cape": (72, 52, 38), "trim": (224, 186, 84),
        "parted": True, "apron": (166, 134, 86),
    },
    "mirelle": {
        "bg_top": (20, 32, 52), "bg_bot": (44, 68, 104), "glow": (72, 102, 146),
        "skin": (242, 204, 180), "hair": (36, 38, 52), "eyes": (76, 148, 212),
        "armor": (62, 92, 152), "cape": (42, 58, 96), "trim": (212, 220, 232),
        "long_hair": True, "pauldrons": True, "weapon_peek": (182, 202, 224),
    },
    "arena_master": {
        "bg_top": (52, 22, 20), "bg_bot": (118, 48, 32), "glow": (164, 76, 44),
        "skin": (224, 176, 146), "hair": (52, 38, 38), "eyes": (232, 162, 52),
        "armor": (146, 42, 42), "cape": (92, 24, 28), "trim": (236, 192, 76),
        "pauldrons": True, "scar": True, "circlet": True,
    },
}


def main() -> None:
    cols = 5
    rows = 2
    pw, ph = 96, 96
    sheet = Image.new("RGBA", (cols * (pw + 20) + 20, rows * (ph + 34) + 20), (14, 16, 24, 255))
    sd = ImageDraw.Draw(sheet)

    for idx, (pid, spec) in enumerate(SPECS.items()):
        im = draw_portrait(spec)
        out_path = PORTRAITS_DIR / f"portrait_{pid}.png"
        im.save(out_path)
        colors = len(im.getcolors(maxcolors=4096) or [])
        print(f"  [portrait_{pid}] size={im.size} colors={colors}")

        c_i = idx % cols
        r_i = idx // cols
        px = 20 + c_i * (pw + 20)
        py = 16 + r_i * (ph + 34)
        sheet.paste(im, (px, py))
        sd.text((px + 4, py + ph + 4), pid, fill=(230, 200, 120, 255))

    prev_path = QA_DIR / "sprint8_portraits_preview.png"
    sheet.save(prev_path)
    print(f"[OK] Saved 10 portraits in {PORTRAITS_DIR} and preview {prev_path}")


if __name__ == "__main__":
    main()
