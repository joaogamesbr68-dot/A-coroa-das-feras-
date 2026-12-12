#!/usr/bin/env python3
"""temple_sheet — prancha dos templates do templo (levels/temple/T0*.lvl.json) com rota do solver.

Uso: temple_sheet.py [--out reports/level_validation/temple/temple_templates.png] [--scale 24] [--flip]
Para cada template: rota do spawn (entrada S) até o primeiro socket de saída (N, senão E/W) exigindo
room_clear; T06 até o portal; T08 até o baú e volta. A rota é a do solver (BFS) — combate aparece como
suposição. Exit 0 PASS (todas as rotas encontradas), 1 FAIL, 2 uso.
"""
from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, Level, read_json, rel  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="temple_sheet", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="reports/level_validation/temple/temple_templates.png")
    ap.add_argument("--scale", type=int, default=24)
    ap.add_argument("--flip", action="store_true", help="usar a versão espelhada (mesma regra do loader)")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    from PIL import Image, ImageDraw, ImageFont
    from dungeon_forge import flip_level
    from level_lab import preview, solve
    files = sorted((ROOT / "levels/temple").glob("T0*.lvl.json"))
    if not files:
        print("NOT_RUN: nenhum template em levels/temple")
        return 1
    out = ROOT / a.out
    tmp = out.parent / "_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    tiles, bad = [], []
    for p in files:
        d = read_json(p)
        if a.flip:
            d = flip_level(copy.deepcopy(d))
        lv = Level(d, rel(p))
        sp = lv.by_id[d["spawn"]]
        need = d.get("clear", {}).get("type", "none") != "none"
        sk = d.get("sockets", {})
        if d.get("goal"):
            goal = {(sp["x"], sp["y"])}
            r = solve(lv, 30, start=(sp["x"], sp["y"]), goal_cells=goal, goal_flags=tuple(d["goal"].get("flags", [])))
        elif any(e["type"] == "portal" for e in lv.entities):
            r = solve(lv, 30, start=(sp["x"], sp["y"]), need_clear=need)
        else:
            side = next(s for s in ("N", "E", "W") if s in sk)
            r = solve(lv, 30, start=(sp["x"], sp["y"]), goal_cells={tuple(sk[side])}, need_clear=need)
        route = r.get("route") if r["status"] in ("PASS", "INCONCLUSIVE") else None
        if not route:
            bad.append(f"{lv.id}: {r['status']} {r.get('reason') or ''}")
        f = tmp / f"{lv.id}{'_flip' if a.flip else ''}.png"
        preview(lv, f, route, a.scale)
        tiles.append((lv.id, d.get("title", ""), d.get("function", ""), r["status"], len(route or []), r.get("assumptions", []), f))
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    ims = [Image.open(t[6]).convert("RGB") for t in tiles]
    tw = max(i.width for i in ims); th = max(i.height for i in ims) + 30
    cols = 4
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 10, rows * th + (rows + 1) * 10), (16, 14, 18))
    dr = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(tiles, ims)):
        x = 10 + (i % cols) * (tw + 10); y = 10 + (i // cols) * (th + 10)
        lab = f"{t[0]} {t[1]} [{t[2]}] {t[3]} rota={t[4]}" + (" (combate suposto)" if t[5] else "")
        dr.text((x, y + 4), lab, fill=(235, 225, 200), font=font)
        sheet.paste(im, (x, y + 30))
    sheet.save(out)
    print(f"{'PASS' if not bad else 'FAIL'} prancha {rel(out)} ({len(tiles)} templates{', espelhados' if a.flip else ''})")
    for b in bad:
        print("  -", b)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
