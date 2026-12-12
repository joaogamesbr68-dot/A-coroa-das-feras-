#!/usr/bin/env python3
"""contact_sheet — monta prancha de quadros capturados da engine (evidência visual de feel/legibilidade).

Uso:
  contact_sheet.py --frames DIR --out PNG [--cols 4] [--crop x,y,w,h] [--width 480] [--title TEXTO]
Os quadros devem se chamar t%05d.png (gerados por main.gd --capture-seq). Exit 0 PASS, 1 FAIL, 2 uso.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="contact_sheet", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--crop", default=None)
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--title", default="")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    files = sorted(Path(a.frames).glob("t*.png"))
    if not files:
        print(f"FAIL: nenhum quadro em {a.frames}")
        return 1
    crop = tuple(int(v) for v in a.crop.split(",")) if a.crop else None
    tiles = []
    for f in files:
        im = Image.open(f).convert("RGB")
        if crop:
            x, y, w, h = crop
            im = im.crop((x, y, x + w, y + h))
        h2 = round(im.height * a.width / im.width)
        im = im.resize((a.width, h2), Image.LANCZOS)
        tiles.append((int(f.stem[1:]), im))
    cols = max(1, a.cols)
    rows = (len(tiles) + cols - 1) // cols
    tw, th = a.width, tiles[0][1].height
    pad, head = 6, 34 if a.title else 0
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, head + rows * (th + pad + 18) + pad), (32, 28, 36))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 15)
        tfont = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = tfont = ImageFont.load_default()
    if a.title:
        d.text((pad + 2, 8), a.title, fill=(240, 232, 214), font=tfont)
    for i, (tick, im) in enumerate(tiles):
        cx = pad + (i % cols) * (tw + pad)
        cy = head + pad + (i // cols) * (th + pad + 18)
        sheet.paste(im, (cx, cy + 18))
        d.text((cx + 2, cy), f"tick {tick}", fill=(240, 232, 214), font=font)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(f"PASS contact_sheet {len(tiles)} quadros -> {a.out} {sheet.size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
