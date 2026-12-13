"""AP01 V4.0 — renderiza todas as animações, exporta mestres (4×), quadros de jogo (1×), folhas e metadados.

Saídas:
  art/specs/AP01_V4/master/<anim>_<dir>.png     folha mestre 4× (uma linha por animação/direção)
  art/specs/AP01_V4/export/frames/<anim>_<dir>_<i>.png   quadros 1× individuais
  art/specs/AP01_V4/export/<anim>_<dir>.png     folha 1×
  game/assets/hero/hero_v4.png + hero_v4.json   atlas usado pela engine (todas as folhas 1×)
Uso:  .venv-art/bin/python art/src/ap01_v4/build.py [--only anim[,anim]] [--review DIR]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anims  # noqa: E402
import rig  # noqa: E402

ROOT = rig.ROOT
SPEC = ROOT / "art/specs/AP01_V4"
ENGINE = ROOT / "game/assets/hero"
VIEWS = ("side", "front", "back")


def build(only=None):
    t0 = time.time()
    plan = []
    for name, fn in anims.ANIMS.items():
        if only and name not in only:
            continue
        for v in VIEWS:
            frames, ticks = fn(v)
            plan.append((name, v, frames, ticks))
    if not only or "dead" in only:
        frames, ticks = anims.dead()
        plan.append(("dead", "side", frames, ticks))
    meta = {"cell": list(rig.CELL), "pivot": list(rig.PIV), "scale_note": "120 px de altura a 1920×1080; esquerda = espelho de side",
            "run_cycle_px": anims.RUN_CYCLE_PX, "anims": {}}
    (SPEC / "master").mkdir(parents=True, exist_ok=True)
    (SPEC / "export/frames").mkdir(parents=True, exist_ok=True)
    sheets_1x = []
    for name, v, frames, ticks in plan:
        mas, game = [], []
        for i, p in enumerate(frames):
            im = rig.render(p)
            m4 = rig.to_master(im); g1 = rig.to_game(im)
            mas.append(m4); game.append(g1)
            g1.save(SPEC / f"export/frames/{name}_{v}_{i:02d}.png")
        W4, H4 = mas[0].size
        sm = Image.new("RGBA", (W4 * len(mas), H4), (0, 0, 0, 0))
        for i, f in enumerate(mas):
            sm.paste(f, (i * W4, 0))
        sm.save(SPEC / f"master/{name}_{v}.png", optimize=True)
        W1, H1 = game[0].size
        sg = Image.new("RGBA", (W1 * len(game), H1), (0, 0, 0, 0))
        for i, f in enumerate(game):
            sg.paste(f, (i * W1, 0))
        sg.save(SPEC / f"export/{name}_{v}.png", optimize=True)
        # ângulo da lâmina por quadro (0 = cima, + = horário), contínuo: o teste confere o sentido do golpe
        sw = [frames[0].sword]
        for p in frames[1:]:
            sw.append(round(anims.short_angle(sw[-1], p.sword), 1))
        sheets_1x.append((f"{name}_{v}", sg, ticks, len(game), sw))
        print(f"{name}_{v}: {len(frames)} quadros", flush=True)
    # atlas da engine: uma linha por animação/direção
    W1, H1 = rig.CELL
    cols = max(e[3] for e in sheets_1x)
    atlas = Image.new("RGBA", (W1 * cols, H1 * len(sheets_1x)), (0, 0, 0, 0))
    for row, (key, sg, ticks, n, sw) in enumerate(sheets_1x):
        atlas.paste(sg, (0, row * H1))
        meta["anims"][key] = {"row": row, "frames": n, "ticks": ticks}
        if key.startswith("attack"):
            meta["anims"][key]["sword_deg"] = sw
    ENGINE.mkdir(parents=True, exist_ok=True)
    if not only:
        atlas.save(ENGINE / "hero_v4.png", optimize=True)
        (ENGINE / "hero_v4.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
        (SPEC / "export/hero_v4.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(f"ok em {time.time() - t0:.1f}s; atlas {atlas.size}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    build(set(a.only.split(",")) if a.only else None)
