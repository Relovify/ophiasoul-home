#!/usr/bin/env python3
"""Cut the season's art for the site from the approved brand files (no redraw, no new art).

    python3 tools/make_season.py

Christmas 2026 (D-20261202-11): from brand-assets/ophiasoul/inbox/
  ophiasoul-banner-linkedin-6x1-christmas-final-wide.png   → assets/season-christmas-left.webp, -right.webp
      the two ends of the band (the gear trains with the garland), 720 x 320, each fading to transparent toward the
      middle so the page's own ground shows between them; the lettering in the middle is left out
  ophiasoul-banner-master-3x1-christmas-final.png          → assets/season-christmas-share.jpg
      the share image for link previews, 1200 x 630, cut from the centre

Needs Pillow (python3 -m pip install pillow); the site build itself does not.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path.home() / "Code/reLovify/brand-assets/ophiasoul/inbox"


def end_piece(wide: Image.Image, box: tuple, fade_toward: str, out: Path) -> None:
    im = wide.crop(box).resize((720, 320), Image.LANCZOS).convert("RGBA")
    w, h = im.size
    alpha = Image.new("L", (w, h), 255)
    px = alpha.load()
    f = int(w * 0.34)   # the inner third fades out
    for x in range(w):
        d = (w - 1 - x) if fade_toward == "right" else x
        v = 255 if d >= f else int(255 * (d / f) ** 1.6)
        for y in range(h):
            px[x, y] = v
    im.putalpha(alpha)
    im.save(out, "WEBP", quality=82, method=6)


def main() -> None:
    wide = Image.open(SRC / "ophiasoul-banner-linkedin-6x1-christmas-final-wide.png").convert("RGB")
    W, H = wide.size
    end_piece(wide, (0, 0, 1150, H), "right", ROOT / "assets/season-christmas-left.webp")
    end_piece(wide, (W - 1150, 0, W, H), "left", ROOT / "assets/season-christmas-right.webp")
    master = Image.open(SRC / "ophiasoul-banner-master-3x1-christmas-final.png").convert("RGB")
    cw = round(master.height * 1200 / 630)
    x0 = (master.width - cw) // 2
    master.crop((x0, 0, x0 + cw, master.height)).resize((1200, 630), Image.LANCZOS).save(
        ROOT / "assets/season-christmas-share.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    print("make_season.py: wrote assets/season-christmas-left.webp, -right.webp, -share.jpg")


if __name__ == "__main__":
    main()
