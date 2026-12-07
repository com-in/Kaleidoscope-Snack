"""Normalize food textures, then refresh MCreator's model copies.

Run with Python + Pillow. Originals are preserved outside resources.
Already normalized sprites are left alone, so repeated runs are lossless.
"""
from pathlib import Path
import shutil

from PIL import Image

import make_3d_models

ROOT = Path(__file__).resolve().parent.parent
TEXTURES = make_3d_models.ASSETS / "textures"
BACKUP = ROOT / "hd_texture_backup" / "before_vanilla_32"
SIZE = (32, 32)
COLORS = 24


def normalize(image):
    # Pillow's RGBa mode filters premultiplied colors, preventing dark halos.
    small = image.convert("RGBA").convert("RGBa").resize(
        SIZE, Image.Resampling.BOX
    ).convert("RGBA")
    pixels = list(small.getdata())
    visible = [rgb[:3] for rgb in pixels if rgb[3] >= 128]
    if not visible:
        raise ValueError("Texture has no opaque pixels")
    # Learn the palette from visible pixels only, with no dithering noise.
    strip = Image.new("RGB", (len(visible), 1))
    strip.putdata(visible)
    palette = strip.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT)
    rgb = small.convert("RGB").quantize(
        palette=palette, dither=Image.Dither.NONE
    ).convert("RGB")
    result = Image.new("RGBA", SIZE)
    result.putdata([
        (*color, 255) if original[3] >= 128 else (0, 0, 0, 0)
        for color, original in zip(rgb.getdata(), pixels)
    ])
    return result


def main():
    for path in sorted((TEXTURES / "item").glob("*.png")):
        with Image.open(path) as image:
            if image.size == SIZE:
                continue
            backup = BACKUP / "item" / path.name
            backup.parent.mkdir(parents=True, exist_ok=True)
            if not backup.exists():
                shutil.copy2(path, backup)
            normalized = normalize(image)
        normalized.save(path, optimize=True)
        print(f"32x32, <=24 colors: {path.name}")
    # Includes block copies consumed by MCreator's custom model mappings.
    return make_3d_models.main()


if __name__ == "__main__":
    raise SystemExit(main())
