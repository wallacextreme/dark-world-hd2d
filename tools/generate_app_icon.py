"""
Generate res://assets/ui/app_icon.png (256x256) for Windows .EXE application icon.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ui" / "app_icon.png"
OUT.parent.mkdir(parents=True, exist_ok=True)


def main() -> None:
    # Draw on 64x64 pixel-art grid, upscale 4x Nearest to 256x256
    im = Image.new("RGBA", (64, 64), (14, 18, 32, 255))
    d = ImageDraw.Draw(im)

    for y in range(64):
        t = y / 63.0
        r = int(14 * (1 - t) + 28 * t)
        g = int(18 * (1 - t) + 34 * t)
        b = int(34 * (1 - t) + 64 * t)
        d.line([(0, y), (63, y)], fill=(r, g, b, 255))

    # Golden outer shield crest
    d.polygon([(10, 8), (53, 8), (56, 36), (32, 58), (8, 36)], fill=(32, 42, 74, 255), outline=(230, 192, 86, 255))
    d.polygon([(13, 11), (50, 11), (53, 34), (32, 54), (11, 34)], outline=(140, 108, 46, 255))

    # Crossed Magitek sword silhouette behind crystal
    d.line([(16, 46), (48, 14)], fill=(196, 214, 236, 255), width=3)
    d.line([(48, 46), (16, 14)], fill=(176, 194, 218, 255), width=3)
    d.line([(18, 38), (25, 45)], fill=(230, 188, 78, 255), width=2)
    d.line([(39, 45), (46, 38)], fill=(230, 188, 78, 255), width=2)

    # Central glowing cyan Magitek diamond crystal
    d.polygon([(32, 14), (43, 30), (32, 48), (21, 30)], fill=(48, 178, 228, 255), outline=(14, 18, 30, 255))
    d.polygon([(32, 16), (37, 29), (32, 44), (24, 29)], fill=(116, 234, 255, 255))
    d.polygon([(32, 18), (35, 27), (32, 34), (28, 27)], fill=(224, 252, 255, 255))

    im.resize((256, 256), Image.Resampling.NEAREST).save(OUT)
    print(f"[OK] Saved app icon {OUT} (256x256)")


if __name__ == "__main__":
    main()
