"""hero — folha de sprites do herói (AP01): idle, andar, ataque (2 golpes), esquiva, dano, poder, queda.

Fonte paramétrica (asset_forge build): build(ctx) -> {"hero": {"svg", "meta"}}. Quadro 160×160, pivô (80, 140)
= pés no chão. Linhas = direções (down, up, right, left) + linha 4 = queda. Colunas descritas em ANIMS.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chara import HERO, ball, draw, flip  # noqa: E402
from svgkit import Svg, document, f  # noqa: E402

CELL = 160
PIVOT = (80, 140)
DIRS = ["down", "up", "right", "left"]
ANIMS = [("idle", 4, 6), ("walk", 6, 12), ("attack0", 3, 0), ("attack1", 3, 0), ("dodge", 4, 0), ("hurt", 1, 0), ("cast", 1, 0)]


def view_of(d: str) -> str:
    return "right" if d in ("right", "left") else d


def walk_pose(d: str, i: int) -> dict:
    ph = 2 * math.pi * i / 6
    bob = 1.0 + 1.0 * math.cos(2 * ph)
    if view_of(d) == "right":
        fx = 8.5 * math.sin(ph)
        return {"bob": bob, "feet": [(fx, 0, max(0.0, math.cos(ph)) * 4.0), (-fx, 0, max(0.0, -math.cos(ph)) * 4.0)],
                "free_hand": (-2 - 8 * math.sin(ph), -27), "sword_hand": (6 + 6 * math.sin(ph), -28), "sword_ang": 40,
                "flare": 3.0, "wave": 2.0 * math.sin(ph)}
    ly = max(0.0, math.sin(ph)) * 4.5
    ry = max(0.0, -math.sin(ph)) * 4.5
    sw = math.sin(ph) * 2.2
    s = 1 if d == "down" else -1
    return {"bob": bob, "feet": [(-8, -1.2 * math.sin(ph), ly), (8, 1.2 * math.sin(ph), ry)],
            "free_hand": (-17 * s, -26 + sw), "sword_hand": (17 * s, -26 - sw), "flare": 1.5, "wave": 2.0 * math.sin(ph)}


def idle_pose(d: str, i: int) -> dict:
    b = [0.0, 0.6, 1.1, 0.6][i]
    p = {"bob": b, "wave": [0.0, 0.8, 1.4, 0.8][i], "flare": 0.5 * b}
    if view_of(d) == "right":
        p.update({"free_hand": (-1, -27 + b * 0.3), "sword_hand": (6, -28 + b * 0.3), "sword_ang": 40, "feet": [(3, 0, 0), (-4, 0, 0)]})
    return p


# golpes: (mão da espada, ângulo da lâmina, camada, lean, bob, mão livre) por direção, 3 quadros (preparo, golpe, fim)
ATK = {
    ("down", 0): [((25, -52), -55, "over", 2, 0, (-20, -30)), ((6, -25), 100, "over", -1, 2.5, (-19, -36)), ((-15, -28), 165, "over", -2, 1, (-16, -30))],
    ("down", 1): [((-17, -45), -150, "over", -2, 0, (-21, -28)), ((-2, -24), 80, "over", 1, 2.5, (-20, -34)), ((22, -30), 15, "over", 2, 1, (-17, -30))],
    ("up", 0): [((-26, -40), 165, "over", -2, 0, (18, -30)), ((6, -52), -40, "under", 0, -1, (19, -34)), ((22, -44), 8, "over", 2, 0, (17, -30))],
    ("up", 1): [((22, -42), 15, "over", 2, 0, (18, -30)), ((-6, -52), -140, "under", 0, -1, (19, -34)), ((-24, -40), 172, "over", -2, 0, (17, -30))],
    ("right", 0): [((-8, -54), -125, "under", -2, 0, (-4, -29)), ((17, -39), 4, "over", 3, 1, (-10, -31)), ((12, -26), 55, "over", 2, 1, (-6, -29))],
    ("right", 1): [((7, -24), 100, "under", -1, 0, (-4, -29)), ((18, -43), -10, "over", 3, 1, (-10, -31)), ((7, -58), -75, "under", 1, 0, (-6, -30))],
}


def attack_pose(d: str, combo: int, i: int) -> dict:
    hand, ang, z, lean, bob, free = ATK[(view_of(d), combo)][i]
    p = {"sword_hand": hand, "sword_ang": ang, "sword_z": z, "lean": lean, "bob": bob, "free_hand": free, "face": "focus",
         "flare": 2.0 + i, "wave": -1.0 + i}
    if view_of(d) == "right":
        p["feet"] = [(6, 0, 0), (-6, 0, 0)] if i == 1 else [(3, 0, 0), (-4, 0, 0)]
    else:
        p["feet"] = [(-9, 0, 0), (9, 0, 0)] if i == 1 else [(-8, 0, 0), (8, 0, 0)]
    return p


def hurt_pose(d: str) -> dict:
    if view_of(d) == "right":
        return {"lean": -4, "bob": -1, "face": "hurt", "free_hand": (-14, -44), "sword_hand": (-4, -50), "sword_ang": -60,
                "sword_z": "under", "feet": [(1, 0, 0), (-6, 0, 2)], "flare": 4, "wave": 3}
    s = 1 if d == "down" else -1
    return {"bob": -1.5, "face": "hurt", "free_hand": (-23 * s, -47), "sword_hand": (24 * s, -46), "sword_ang": -40 if s > 0 else -140,
            "head_dy": -1.5, "feet": [(-9, 0, 2), (9, 0, 0)], "flare": 4, "wave": 3}


def cast_pose(d: str) -> dict:
    if view_of(d) == "right":
        return {"free_hand": (8, -66), "sword_hand": (4, -28), "sword_ang": 70, "face": "focus", "bob": -1, "flare": 3}
    s = 1 if d == "down" else -1
    return {"free_hand": (-12 * s, -70), "sword_hand": (18 * s, -26), "face": "focus", "bob": -1, "flare": 3}


def frame(d: str, anim: str, i: int) -> Svg:
    v = view_of(d)
    if anim == "dodge":
        if i == 0:
            p = {"bob": 6, "lean": 0, "face": "focus", "free_hand": (-12, -22) if v != "right" else (2, -22),
                 "sword_hand": (12, -22) if v != "right" else (8, -22), "sword_ang": 30, "flare": 5, "feet": [(-7, 0, 0), (7, 0, 0)] if v != "right" else [(5, 0, 0), (-5, 0, 0)]}
        else:
            spin = {"right": 1, "left": -1, "down": 1, "up": -1}[d]
            s = ball(spin * (i - 1) * 120.0, squash=0.95)
            return s
    elif anim == "idle":
        p = idle_pose(d, i)
    elif anim == "walk":
        p = walk_pose(d, i)
    elif anim.startswith("attack"):
        p = attack_pose(d, int(anim[-1]), i)
    elif anim == "hurt":
        p = hurt_pose(d)
    elif anim == "cast":
        p = cast_pose(d)
    else:
        p = {}
    if d == "left":
        p["near_is_sword"] = True
        return flip(draw("right", p, HERO))
    return draw(v, p, HERO)


def dead_frame() -> Svg:
    s = Svg("d")
    body = draw("down", {"face": "closed", "free_hand": (-20, -30), "sword": False, "feet": [(-7, 0, 0), (7, 0, 0)]}, HERO)
    s.group(body, "translate(-6 -14) rotate(-86 0 -30)")
    return s


def sheet() -> tuple[str, dict]:
    cols = sum(n for _, n, _ in ANIMS)
    W, H = cols * CELL, 5 * CELL
    out = Svg("s")
    anims = {}
    for r, d in enumerate(DIRS):
        c = 0
        for name, n, fps in ANIMS:
            anims[f"{name}_{d}"] = {"row": r, "col": c, "count": n, "fps": fps}
            for i in range(n):
                fr = frame(d, name, i)
                out.group(fr, f"translate({f(c * CELL + PIVOT[0])} {f(r * CELL + PIVOT[1])})")
                c += 1
    out.group(dead_frame(), f"translate({f(PIVOT[0])} {f(4 * CELL + PIVOT[1])})")
    anims["dead"] = {"row": 4, "col": 0, "count": 1, "fps": 0}
    meta = {"cell": CELL, "pivot": list(PIVOT), "anims": anims, "size": [W, H]}
    return document(W, H, out.body()), meta


def build(ctx):
    svg, meta = sheet()
    return {"hero": {"svg": svg, "meta": {"ss": 2, **meta}}}


if __name__ == "__main__":
    svg, meta = sheet()
    Path(sys.argv[1] if len(sys.argv) > 1 else "hero.svg").write_text(svg)
    print(meta["size"])
