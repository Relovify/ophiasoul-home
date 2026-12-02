#!/usr/bin/env python3
"""Cut the season's art for the site from the approved brand files (no redraw, no new art).

    python3 tools/make_season.py

Christmas 2026 (D-20261202-11): from brand-assets/ophiasoul/inbox/
  ophiasoul-banner-master-3x1-christmas-final.png          → assets/season-christmas-share.jpg
      the share image for link previews, 1200 x 630, cut from the centre

Needs Pillow (python3 -m pip install pillow); the site build itself does not.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path.home() / "Code/reLovify/brand-assets/ophiasoul/inbox"


def main() -> None:
    master = Image.open(SRC / "ophiasoul-banner-master-3x1-christmas-final.png").convert("RGB")
    cw = round(master.height * 1200 / 630)
    x0 = (master.width - cw) // 2
    master.crop((x0, 0, x0 + cw, master.height)).resize((1200, 630), Image.LANCZOS).save(
        ROOT / "assets/season-christmas-share.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    print("make_season.py: wrote assets/season-christmas-share.jpg")


if __name__ == "__main__":
    main()
