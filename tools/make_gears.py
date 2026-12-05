"""Cut the Antikythera gear train out of the ratified carousel background (A.png, flat #0B0B17 ground) for the site.

No redraw: every pixel comes from the generated image.
- dark: the gears unblended from the obsidian ground into true transparency (alpha = the brightest channel above the
  ground, colour divided back out), the same method the carousel build uses over its background.
- light: a line engraving in the marks gold (#75602F): the edges of the same render, plus a trace of its tone,
  because the flat faces laid over ivory read as a stain while their edges read as a technical drawing.

Run with the Python that has Pillow and NumPy: python3 tools/make_gears.py <A.png> assets/
220 px files: Lanczos resize of art-gears-dark.webp to 220 x 261; WebP with cwebp -q 80 -alpha_q 80 -m 6 -sharp_yuv; AVIF with macOS sips at quality 60.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

src, out = Path(sys.argv[1]), Path(sys.argv[2])
im = Image.open(src).convert("RGB").crop((489, 0, 1088, 711))
a = np.asarray(im).astype(np.float32)
ground = np.array([11, 11, 23], dtype=np.float32)
diff = np.clip(a - ground, 0, None)
alpha = diff.max(axis=2) / (255 - ground.min())          # 0..1
alpha = np.clip((alpha - 0.012) / (1 - 0.012), 0, 1)      # drop the noise floor of the flat ground
safe = np.where(alpha[..., None] > 0, alpha[..., None], 1)
colour = np.clip(ground + diff / safe, 0, 255)

dark = np.dstack([colour, alpha * 255]).astype(np.uint8)
Image.fromarray(dark, "RGBA").save(out / "art-gears-dark.webp", quality=82, method=6)

lum = Image.fromarray((alpha * 255).astype(np.uint8))
edges = lum.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(0.4))
line = np.clip(np.asarray(edges).astype(np.float32) / 255 * 2.6 + alpha * 0.18, 0, 1)
gold = np.array([0x75, 0x60, 0x2F], dtype=np.float32)
eng = np.dstack([np.broadcast_to(gold, line.shape + (3,)), line * 255]).astype(np.uint8)
Image.fromarray(eng, "RGBA").save(out / "art-gears-light.webp", quality=84, method=6)

for name in ("art-gears-dark.webp", "art-gears-light.webp"):
    print(name, (out / name).stat().st_size // 1024, "KB")
