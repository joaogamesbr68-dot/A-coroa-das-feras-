"""chara — boneco vetorial parametrizado dos personagens humanos da ACF (herói e moradores).

Proporção "chibi" de leitura top-down (bíblia artística / BRV01): cabeça grande (~40% da altura), corpo compacto,
contorno escuro orgânico, 2–3 tons por material, luz de cima-esquerda. Origem (0, 0) = ponto de contato dos pés
no chão (pivô do sprite). Altura total ~100 px em 1920×1080 (grade 64).

Vistas: "down" (frente), "up" (costas), "right" (perfil). "left" é o perfil espelhado com a mão da espada do lado
de perto (o herói é canhoto, como na CA01): o equipamento assimétrico é resolvido trocando a ordem das camadas,
não apenas espelhando.
"""
from __future__ import annotations

import math

from svgkit import INK, Svg, blob, f, mirror, xform

SW = 2.4  # espessura do contorno (px a 1x)

HERO = {
    "skin": "#E9AB76", "skin_d": "#C9845A", "blush": "#E0705E",
    "hair": "#7A4630", "hair_d": "#56301F", "hair_l": "#9A6242", "hair_style": "spiky",
    "tunic": "#F4E4BB", "tunic_d": "#D6BF8E",
    "pants": "#5C3B2E", "boots": "#8E5533", "boots_d": "#673B24", "cuff": "#A9683E",
    "cape": "#3E7A5E", "cape_d": "#2C5A47", "cape_l": "#5E9A72",
    "belt": "#6E4128", "metal": "#D3CBB5", "glove": "#7A4A2E",
    "bag": "#A8683A", "bag_d": "#7C4A28", "gold": "#EFC15A", "gold_d": "#B98A2E",
    "blade": "#E4E8E2", "blade_d": "#A9B1AD", "wood": "#B7864E",
    "eye": "#2B2230", "cape_on": True, "bag_on": True, "sword_on": True, "scale": 1.0,
}


def _eyes(s: Svg, c, side: bool, face: str, k: dict, dx: float = 7.2) -> None:
    cx, cy = c
    pos = [(cx + 10.5, cy + 3)] if side else [(cx - dx, cy + 3), (cx + dx, cy + 3)]
    for (ex, ey) in pos:
        if face == "hurt":
            s.path(f"M{f(ex - 3)},{f(ey - 3.5)}L{f(ex + 2.5)},{f(ey)}L{f(ex - 3)},{f(ey + 3.5)}" if ex > cx or side else
                   f"M{f(ex + 3)},{f(ey - 3.5)}L{f(ex - 2.5)},{f(ey)}L{f(ex + 3)},{f(ey + 3.5)}", stroke=k["eye"], sw=2.2)
        elif face == "closed":
            s.path(f"M{f(ex - 3.2)},{f(ey + 1)}Q{f(ex)},{f(ey + 3.4)} {f(ex + 3.2)},{f(ey + 1)}", stroke=k["eye"], sw=2.0)
        else:
            rx, ry = (2.7, 4.3) if side else (3.1, 4.5)
            s.ellipse((ex, ey), rx, ry, k["eye"])
            s.circle((ex + 1.0, ey - 1.7), 1.25, "#FFFFFF")
            if face == "focus":  # pálpebra superior reta = olhar determinado (CA01)
                s.path(f"M{f(ex - rx - 0.8)},{f(ey - 2.6)}L{f(ex + rx + 0.8)},{f(ey - 3.6)}", stroke=k["skin"], sw=2.6)
                s.path(f"M{f(ex - rx - 0.6)},{f(ey - 4.0)}L{f(ex + rx + 0.6)},{f(ey - 5.2)}", stroke=k["eye"], sw=1.6)


HAIR = {
    "spiky": {
        "down": [(-19, 10, "s"), (-21, 1), (-26, -6, "s"), (-22, -12), (-24, -21, "s"), (-15, -23), (-12, -31, "s"), (-4, -26),
                 (2, -34, "s"), (8, -26), (16, -30, "s"), (19, -20), (26, -16, "s"), (21, -8), (24, 0, "s"), (19, 6),
                 (18, 12, "s"), (14, 2), (10, -2, "s"), (6, -7), (2, 0, "s"), (-3, -7), (-8, -1, "s"), (-12, -7), (-15, 2)],
        "up": [(-19, 12, "s"), (-22, 4), (-26, -6, "s"), (-22, -12), (-24, -21, "s"), (-15, -23), (-12, -31, "s"), (-4, -26),
               (2, -34, "s"), (8, -26), (16, -30, "s"), (19, -20), (26, -16, "s"), (21, -8), (24, 0, "s"), (20, 8),
               (16, 15, "s"), (8, 12), (3, 18, "s"), (-2, 13), (-8, 17, "s"), (-12, 11)],
        "right": [(-11, 14, "s"), (-17, 8), (-24, 0, "s"), (-21, -8), (-25, -17, "s"), (-17, -21), (-14, -31, "s"), (-5, -26),
                  (1, -35, "s"), (6, -27), (14, -30, "s"), (16, -21), (24, -17, "s"), (19, -11), (22, -4, "s"), (15, -6),
                  (12, 0, "s"), (8, -5), (2, -4), (-3, -3), (-9, 1), (-9, 9)],
    },
    "bun": {  # cabelo preso em coque (anciã, moradora)
        "down": [(-17, 6), (-19, -6), (-14, -16), (-4, -20), (8, -19), (16, -14), (19, -4), (17, 6), (12, -2), (4, -8), (-6, -7), (-13, -1)],
        "up": [(-18, 10), (-20, -4), (-14, -16), (-2, -20), (10, -18), (18, -10), (19, 4), (15, 12), (4, 15), (-8, 14)],
        "right": [(-12, 12), (-18, 4), (-19, -8), (-12, -17), (0, -20), (12, -17), (17, -9), (13, -4), (4, -6), (-4, -2), (-8, 6)],
        "bun": (0, -21, 9),
    },
    "short": {  # cabelo curto arrepiado (criança, guarda)
        "down": [(-18, 6, "s"), (-20, -4), (-17, -15, "s"), (-9, -19), (-4, -25, "s"), (2, -19), (9, -24, "s"), (13, -16), (20, -12, "s"),
                 (19, -2), (17, 6, "s"), (12, -3), (7, -1, "s"), (3, -6), (-2, -1, "s"), (-7, -6), (-12, -1, "s"), (-15, -5)],
        "up": [(-18, 10), (-20, -4), (-17, -15, "s"), (-9, -19), (-4, -25, "s"), (2, -19), (9, -24, "s"), (13, -16), (20, -12, "s"),
               (19, 2), (16, 12), (4, 15), (-8, 14)],
        "right": [(-11, 12), (-18, 4), (-19, -8, "s"), (-12, -17), (-6, -24, "s"), (2, -19), (9, -23, "s"), (14, -14), (19, -9, "s"),
                  (15, -5), (11, 0, "s"), (6, -5), (0, -3), (-6, 1), (-8, 8)],
    },
}


def head(s: Svg, view: str, c, k: dict, face: str = "normal") -> None:
    cx, cy = c
    style = k["hair_style"]
    hair_pts = HAIR[style]
    if view == "right":
        s.ellipse((cx - 4, cy + 3), 3.4, 4.7, k["skin"], INK, SW * 0.8)
    elif view in ("down", "up"):
        for sx in (-1, 1):
            s.ellipse((cx + sx * 18.2, cy + 3), 3.4, 4.7, k["skin"], INK, SW * 0.8)
            s.ellipse((cx + sx * 18.0, cy + 4), 1.4, 2.4, k["skin_d"])
    if view != "up":
        if view == "down":
            fp = [(-17, -6), (-17.5, 6), (-12.5, 16), (0, 20.5), (12.5, 16), (17.5, 6), (17, -6), (10, -16), (-10, -16)]
            sh = [(5, 21), (18, 10), (19, -6), (14, 8)]
        else:
            fp = [(-13, -4), (-12.5, 8), (-4, 17.5), (6, 19.5), (13.5, 14), (17, 7), (19.5, 1), (17, -6), (12, -15), (-8, -16)]
            sh = [(-14, 8), (-6, 19), (4, 21), (-4, 13), (-10, 6)]
        fpts = xform(fp, cx, cy)
        s.shaded(blob(fpts), k["skin"], [(blob(xform(sh, cx, cy)), k["skin_d"], 0.55)], SW)
        side = view == "right"
        bx = [(cx + 12, cy + 10.5)] if side else [(cx - 12.3, cy + 10), (cx + 12.3, cy + 10)]
        for b in bx:
            s.ellipse(b, 3.2, 1.8, k["blush"], op=0.45)
        _eyes(s, c, side, face, k)
        if face == "hurt":
            mx = cx + (13 if side else 1)
            s.ellipse((mx, cy + 13), 2.4, 2.0, "#7A2E35", INK, 1.2)
        elif side:
            s.path(f"M{f(cx + 12.5)},{f(cy + 12.6)}Q{f(cx + 14.5)},{f(cy + 13.6)} {f(cx + 16.5)},{f(cy + 11.8)}", stroke=INK, sw=1.5)
        else:
            s.path(f"M{f(cx - 1.8)},{f(cy + 12.2)}Q{f(cx + 1.2)},{f(cy + 14.4)} {f(cx + 3.6)},{f(cy + 11.6)}", stroke=INK, sw=1.5)
    else:
        s.ellipse((cx, cy + 15), 7, 4, k["skin_d"], INK, SW * 0.7)
    if style == "spiky":
        _tufted_hair(s, view, cx, cy, k)
        return
    hp = xform(hair_pts[view], cx, cy)
    if style == "bun":
        bx_, by_, br = HAIR["bun"]["bun"]
        s.shaded(blob(xform([(bx_ + math.cos(a) * br, by_ + math.sin(a) * br * 0.85) for a in [i * math.pi / 5 for i in range(10)]], cx, cy)),
                 k["hair"], [(blob(xform([(2, -24), (10, -20), (6, -14), (-2, -16)], cx, cy)), k["hair_d"], 0.7)], SW)
    hd = blob(hp)
    dark = blob(xform([(6, -30), (22, -22), (28, -6), (22, 16), (10, 4), (12, -12)] if view != "right" else
                      [(-26, -14), (-14, -8), (-6, 4), (-12, 16), (-28, 6)], cx, cy))
    s.shaded(hd, k["hair"], [(dark, k["hair_d"], 0.75)], SW)
    for (a, b, cc) in ([((-15, -16), (-6, -24), (-11, -24)), ((-3, -22), (5, -26), (1, -28))] if view != "right" else
                       [((-12, -18), (-3, -25), (-8, -25)), ((3, -24), (10, -24), (7, -28))]):
        s.path(f"M{f(cx + a[0])},{f(cy + a[1])}Q{f(cx + cc[0])},{f(cy + cc[1])} {f(cx + b[0])},{f(cy + b[1])}", stroke=k["hair_l"], sw=2.6)


def tuft(b, ang_deg: float, L: float, w: float, bend: float = 0.0):
    """Mecha curva (folha) saindo da base b na direção ang; bend curva a ponta para o lado."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    bx, by = b
    tip = (bx + ux * L + px * bend * L * 0.55, by + uy * L + py * bend * L * 0.55, "s")
    m1 = (bx + ux * L * 0.5 + px * (w * 0.55 + bend * L * 0.3), by + uy * L * 0.5 + py * (w * 0.55 + bend * L * 0.3))
    m2 = (bx + ux * L * 0.5 - px * (w * 0.55 - bend * L * 0.3), by + uy * L * 0.5 - py * (w * 0.55 - bend * L * 0.3))
    return [(bx + px * w * 0.5, by + py * w * 0.5), m1, tip, m2, (bx - px * w * 0.5, by - py * w * 0.5)]


# cabelo do herói (CA01): massa arredondada + mechas soltas varridas; contorno único (traço largo por baixo de tudo)
TUFTS = {
    "down": {
        "mass": [(-19, 5), (-20.5, -8), (-14, -19.5), (0, -23.5), (14, -19.5), (20.5, -8), (19, 5), (13, -3), (0, -6.5), (-13, -3)],
        "back": [((-13, -15), -150, 15, 10, -0.35), ((-5, -19), -112, 15, 10, -0.3), ((5, -19), -72, 16, 10, 0.25),
                 ((13, -14), -32, 15, 10, 0.35), ((18, -3), 8, 10, 8, 0.45), ((-18, -3), 172, 10, 8, -0.45),
                 ((-17, 3), 100, 9, 7, 0.2), ((17, 3), 78, 9, 7, -0.2)],
        "front": [((-11, -6), 112, 8, 9, 0.35), ((-2, -7), 88, 9.5, 9, -0.25), ((8, -6), 66, 8.5, 9, -0.35)],
        "dark": [(6, -26), (24, -18), (26, 6), (14, 0), (12, -12)],
        "lines": [((-6, -4), (-3, -14), (-6, -9)), ((4, -4), (6, -14), (6, -9))],
        "light": [((-15, -13), (-5, -20), (-11, -20)), ((0, -20), (8, -20), (4, -23))],
    },
    "up": {
        "mass": [(-19, 10), (-21, -6), (-14, -19.5), (0, -23.5), (14, -19.5), (21, -6), (19, 10), (10, 15), (0, 16), (-10, 15)],
        "back": [((-13, -15), -150, 15, 10, -0.35), ((-5, -19), -112, 15, 10, -0.3), ((5, -19), -72, 16, 10, 0.25),
                 ((13, -14), -32, 15, 10, 0.35), ((18, -3), 8, 10, 8, 0.45), ((-18, -3), 172, 10, 8, -0.45)],
        "front": [((-10, 9), 105, 9, 9, 0.3), ((0, 10), 88, 10, 9, -0.2), ((10, 9), 72, 9, 9, -0.3)],
        "dark": [(4, -26), (24, -18), (26, 18), (8, 20), (10, -4)],
        "lines": [((-8, 12), (-4, -2), (-7, 4)), ((4, 12), (6, -2), (6, 4)), ((-14, -4), (-6, -14), (-11, -10))],
        "light": [((-15, -12), (-5, -20), (-11, -20)), ((0, -20), (8, -20), (4, -23))],
    },
    "right": {
        "mass": [(-11, 13), (-18, 4), (-19, -9), (-12, -19.5), (2, -23), (13, -18), (17, -9), (14, -4), (5, -6), (-2, -3), (-7, 3), (-8, 10)],
        "back": [((-14, -14), -160, 15, 10, -0.4), ((-15, -3), 170, 14, 9, -0.45), ((-13, 6), 140, 11, 8, -0.35),
                 ((-6, -19), -125, 15, 10, -0.3), ((5, -20), -78, 15, 10, 0.3), ((13, -14), -40, 13, 9, 0.35)],
        "front": [((14, -11), 35, 9, 8, 0.3), ((8, -9), 70, 8.5, 8, 0.2)],
        "dark": [(-24, -12), (-10, -6), (-4, 6), (-10, 18), (-26, 6)],
        "lines": [((-6, -2), (-10, -14), (-9, -8)), ((2, -6), (0, -16), (2, -11))],
        "light": [((-10, -16), (0, -21), (-5, -21)), ((4, -20), (11, -17), (8, -21))],
    },
}


def _tufted_hair(s: Svg, view: str, cx: float, cy: float, k: dict) -> None:
    H = TUFTS[view]
    T = lambda pts: xform(pts, cx, cy)  # noqa: E731
    kl, kw = (0.8, 1.15) if view == "right" else (0.7, 1.2)
    parts = [blob(T(tuft(b, a, L * kl, w * kw, bd * 1.2))) for (b, a, L, w, bd) in H["back"]]
    mass = blob(T(H["mass"]))
    front = [blob(T(tuft((b[0], b[1] - 2.0), a, L * 0.72, w * 1.05, bd))) for (b, a, L, w, bd) in H["front"]]
    for d in parts + [mass] + front:
        s.path(d, fill=INK, stroke=INK, sw=SW * 2)
    for d in parts:
        s.path(d, fill=k["hair"])
    s.path(mass, fill=k["hair"])
    cid = s.clip(mass)
    s.path(blob(T(H["dark"])), fill=k["hair_d"], op=0.7, clip=cid)
    for d in parts:
        c2 = s.clip(d)
        s.path(blob(T([(-40, 0), (40, 0), (40, 40), (-40, 40)] if view != "up" else [(0, -40), (40, -40), (40, 40), (0, 40)])), fill=k["hair_d"], op=0.45, clip=c2)
    for d in front:
        s.path(d, fill=k["hair"])
    for (a, b, cc) in H["lines"]:
        s.path(f"M{f(cx + a[0])},{f(cy + a[1])}Q{f(cx + cc[0])},{f(cy + cc[1])} {f(cx + b[0])},{f(cy + b[1])}", stroke=k["hair_d"], sw=1.6)
    for (a, b, cc) in H["light"]:
        s.path(f"M{f(cx + a[0])},{f(cy + a[1])}Q{f(cx + cc[0])},{f(cy + cc[1])} {f(cx + b[0])},{f(cy + b[1])}", stroke=k["hair_l"], sw=2.6)


def sword(s: Svg, hand, ang_deg: float, k: dict) -> None:
    blade = [(4, -2.9), (27, -2.5), (33.5, 0, "s"), (27, 2.5), (4, 2.9)]
    inner = Svg(s.uid())
    inner.limb([(-7, 0), (2, 0)], 3.2, k["belt"], SW * 0.8)
    inner.circle((-7.5, 0), 2.4, k["gold"], INK, 1.5)
    inner.shaded(blob(blade), k["blade"], [(blob([(4, 0), (30, 0), (30, 3), (4, 3)]), k["blade_d"], 0.9)], SW * 0.85)
    inner.line((7, -0.6), (25, -0.4), "#FFFFFF", 1.1, 0.8)
    inner.path(blob([(2, -7, "s"), (4.5, -6.5), (4.5, 6.5), (2, 7, "s"), (0.6, 0)]), k["gold"], INK, 1.6)
    s.group(inner, f"translate({f(hand[0])} {f(hand[1])}) rotate({f(ang_deg)})")


def arm(s: Svg, shoulder, hand, k: dict, outward: float, fist: bool = True) -> None:
    sx, sy = shoulder
    hx, hy = hand
    ex, ey = (sx + hx) / 2 + outward, (sy + hy) / 2
    s.limb([(sx, sy), (ex, ey), (hx, hy)], 6.2, k["skin"], SW * 0.85)
    s.limb([(sx, sy), (sx + (ex - sx) * 0.9, sy + (ey - sy) * 0.9)], 8.4, k["tunic"], SW * 0.85)
    if fist:
        s.circle((hx, hy), 4.9, k["glove"], INK, SW * 0.85)
        s.circle((hx - 1.4, hy - 1.6), 1.6, "#9A6646", op=0.8)


def boot(s: Svg, view: str, p, k: dict, far: bool = False) -> None:
    x, y = p
    col, cold, cuff = k["boots"], k["boots_d"], k["cuff"]
    if far:
        col, cuff = cold, k["boots_d"]
    if view == "right":
        b = [(-6, -13), (4, -13), (5, -7), (10, -4.5), (10.5, 0), (-6.5, 0), (-7, -5)]
        c = [(-7, -14.5), (5.2, -14.5), (5.6, -9.2), (-7.4, -9.2)]
        sh = [(-7, -4), (11, -4), (11, 1), (-7, 1)]
    else:
        b = [(-6, -13), (6, -13), (7, -6), (7.5, -1.5), (4, 1), (-4, 1), (-7.5, -1.5), (-7, -6)]
        c = [(-7, -14.5), (7, -14.5), (7.5, -9), (-7.5, -9)]
        sh = [(1.5, -12), (8, -12), (8, 2), (1.5, 2)] if view == "down" else [(-8, -5), (8, -5), (8, 2), (-8, 2)]
    s.shaded(blob(xform(b, x, y)), col, [(blob(xform(sh, x, y)), cold, 0.7)], SW)
    s.shaded(blob(xform(c, x, y)), cuff, [], SW * 0.9)
    if view != "right" and not far:
        s.path(f"M{f(x - 2.5)},{f(y - 13.3)}L{f(x + 0.5)},{f(y - 10.3)}M{f(x + 0.5)},{f(y - 13.3)}L{f(x - 2.5)},{f(y - 10.3)}",
               stroke=cold, sw=1.2)


def legs(s: Svg, view: str, feet, k: dict, bob: float) -> None:
    for i, (fx, fy, lift) in enumerate(feet):
        top = -19 + bob * 0.5
        s.limb([(fx * 0.8, top), (fx, fy - lift - 10)], 7.8, k["pants"] if not (view == "right" and i == 1) else "#47302A", SW * 0.85)
    order = [1, 0] if view == "right" else [0, 1]
    for i in order:
        fx, fy, lift = feet[i]
        boot(s, view, (fx, fy - lift), k, far=(view == "right" and i == 1))


def cape(s: Svg, view: str, k: dict, bob: float, flare: float, wave: float, lean: float = 0.0) -> None:
    if not k["cape_on"]:
        return
    if view == "down":
        p = [(-14, -47), (14, -47), (20, -32), (22 + flare, -14 + wave), (17, -12), (13, -15), (-13, -15), (-17, -12), (-22 - flare, -14 - wave), (-20, -32)]
        s.shaded(blob(xform(p, lean, bob)), k["cape_d"], [(blob(xform([(14, -40), (24, -30), (26, -10), (16, -10)], lean, bob)), "#22473A", 0.8)], SW)
    elif view == "up":
        p = [(-15, -49), (15, -49), (18.5, -32), (21 + flare, -11 + wave), (12, -13), (6, -9.5, "s"), (0, -13), (-6, -9.5, "s"), (-12, -13), (-21 - flare, -11 - wave), (-18.5, -32)]
        sh = [(3, -50), (20, -48), (26, -8), (6, -8)]
        s.shaded(blob(xform(p, lean, bob)), k["cape"], [(blob(xform(sh, lean, bob)), k["cape_d"], 0.75),
                                                        (blob(xform([(-14, -47), (0, -49), (-6, -38), (-16, -36)], lean, bob)), k["cape_l"], 0.6)], SW)
        for (x, y) in ((-8, -28), (9, -20)):
            x += lean
            y += bob
            s.path(f"M{f(x - 2.2)},{f(y - 2.2)}L{f(x + 2.2)},{f(y + 2.2)}M{f(x + 2.2)},{f(y - 2.2)}L{f(x - 2.2)},{f(y + 2.2)}", stroke="#22473A", sw=1.5)
    else:
        p = [(-6, -50), (4, -50), (1, -40), (-4, -30), (-8, -13 + wave), (-15, -12), (-21 - flare, -14 - wave), (-19, -30), (-14, -44)]
        s.shaded(blob(xform(p, lean, bob)), k["cape"], [(blob(xform([(-8, -40), (-2, -30), (-6, -10), (-12, -12)], lean, bob)), k["cape_d"], 0.8)], SW)


def collar(s: Svg, view: str, k: dict, bob: float, lean: float) -> None:
    if not k["cape_on"]:
        return
    if view == "down":
        p = [(-18, -40), (-14, -48), (0, -51), (14, -48), (18, -40), (10, -37), (0, -39.5), (-10, -37)]
        s.shaded(blob(xform(p, lean, bob)), k["cape"], [(blob(xform([(-13, -48), (0, -51), (13, -48), (0, -45)], lean, bob)), k["cape_l"], 0.8),
                                                        (blob(xform([(8, -46), (19, -42), (12, -36), (4, -38)], lean, bob)), k["cape_d"], 0.7)], SW)
        s.circle((lean, -42.5 + bob), 3.6, k["gold"], INK, 1.6)
        s.ellipse((lean, -42.5 + bob), 1.2, 2.0, k["cape"])
    elif view == "up":
        p = [(-17, -42), (-13, -50), (0, -52.5), (13, -50), (17, -42), (0, -45)]
        s.shaded(blob(xform(p, lean, bob)), k["cape_l"], [(blob(xform([(4, -52), (17, -44), (6, -44)], lean, bob)), k["cape"], 0.8)], SW)
    else:
        p = [(-10, -42), (-8, -50), (4, -51.5), (10, -46), (9, -40), (0, -38)]
        s.shaded(blob(xform(p, lean, bob)), k["cape"], [(blob(xform([(-8, -50), (4, -51), (2, -46), (-6, -46)], lean, bob)), k["cape_l"], 0.8)], SW)
        s.circle((8 + lean, -44 + bob), 3.2, k["gold"], INK, 1.5)


def torso(s: Svg, view: str, k: dict, bob: float, lean: float, bag_near: bool) -> None:
    T = lambda pts: xform(pts, lean, bob)  # noqa: E731
    if view == "down":
        p = [(-13, -46), (13, -46), (15.5, -34), (16.5, -20), (15, -15, "s"), (5, -14), (0, -17, "s"), (-5, -14), (-15, -15, "s"), (-16.5, -20), (-15.5, -34)]
        s.shaded(blob(T(p)), k["tunic"], [(blob(T([(7, -47), (16, -46), (18, -18), (15, -13), (7, -13)])), k["tunic_d"], 0.75),
                                         (blob(T([(-17, -22), (17, -22), (17, -12), (-17, -12)])), k["tunic_d"], 0.45)], SW)
        s.shaded(blob(T([(-16, -28.5), (16, -28.5), (16.5, -23.3), (-16.5, -23.3)])), k["belt"], [], SW * 0.9)
        s.shaded(blob(T([(-3.2, -29.6), (3.2, -29.6), (3.2, -22.4), (-3.2, -22.4)])), k["metal"], [], 1.5)
        if k["bag_on"]:
            s.limb(T([(10, -45), (-12, -27)]), 3.4, k["belt"], SW * 0.8)
            s.circle(T([(4.5, -36)])[0], 3.1, k["wood"], INK, 1.4)
            s.shaded(blob(T([(-21.5, -29), (-9, -29), (-8, -18), (-11, -15), (-19, -15), (-22.5, -18)])), k["bag"],
                     [(blob(T([(-23, -30), (-8, -30), (-8, -23), (-15, -21), (-23, -23)])), k["bag_d"], 0.85)], SW)
            s.circle(T([(-15.2, -22.4)])[0], 1.4, k["gold"], INK, 0.9)
    elif view == "up":
        p = [(-13, -46), (13, -46), (15.5, -34), (16.5, -20), (15, -15), (-15, -15), (-16.5, -20), (-15.5, -34)]
        s.shaded(blob(T(p)), k["tunic"], [(blob(T([(4, -47), (16, -46), (18, -14), (4, -14)])), k["tunic_d"], 0.7)], SW)
        s.shaded(blob(T([(-16, -28.5), (16, -28.5), (16.5, -23.3), (-16.5, -23.3)])), k["belt"], [], SW * 0.9)
        if k["bag_on"]:
            s.shaded(blob(T([(10, -29), (21, -29), (22, -18), (19, -15), (12, -15), (9, -18)])), k["bag"], [(blob(T([(9, -30), (23, -30), (23, -24), (9, -24)])), k["bag_d"], 0.85)], SW)
    else:
        p = [(-9, -47), (8, -47), (10, -34), (11, -20), (9, -15, "s"), (0, -14), (-9, -15, "s"), (-11, -20), (-10, -34)]
        s.shaded(blob(T(p)), k["tunic"], [(blob(T([(3, -47), (11, -46), (13, -14), (3, -14)])), k["tunic_d"], 0.7)], SW)
        s.shaded(blob(T([(-11, -28.5), (11, -28.5), (11.5, -23.3), (-11.5, -23.3)])), k["belt"], [], SW * 0.9)
        s.shaded(blob(T([(7, -29.6), (11.5, -29.6), (11.5, -22.4), (7, -22.4)])), k["metal"], [], 1.4)
        if k["bag_on"]:
            s.limb(T([(5, -46), (-4, -28)]), 3.2, k["belt"], SW * 0.8)
            if bag_near:
                s.shaded(blob(T([(-10.5, -28), (1, -28), (2, -17), (-1, -14), (-8, -14), (-11.5, -17)])), k["bag"],
                         [(blob(T([(-12, -29), (2, -29), (2, -22), (-4, -20), (-12, -22)])), k["bag_d"], 0.85)], SW)


VIEW_SHOULDERS = {"down": ((-14, -43), (14, -43)), "up": ((14, -43), (-14, -43)), "right": ((-2, -43), (4, -45))}


def draw(view: str, pose: dict, k: dict = HERO) -> Svg:
    """Desenha um quadro. pose: bob, lean, feet[(dx,dy,lift)x2], free_hand, sword_hand (absolutos, antes do bob),
    sword_ang (graus), sword_z ('over'|'under'), flare, wave, face, near_is_sword (só perfil)."""
    s = Svg("h")
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    feet = pose.get("feet", [(-8, 0, 0), (8, 0, 0)])
    flare, wave = pose.get("flare", 0.0), pose.get("wave", 0.0)
    face = pose.get("face", "normal")
    sh_free, sh_sword = VIEW_SHOULDERS[view]
    sh_free = (sh_free[0] + lean, sh_free[1] + bob)
    sh_sword = (sh_sword[0] + lean, sh_sword[1] + bob)
    fh = pose.get("free_hand")
    swh = pose.get("sword_hand")
    fh = (fh[0] + lean, fh[1] + bob) if fh else (sh_free[0] - 3 if view != "right" else sh_free[0] + 1, sh_free[1] + 17)
    swh = (swh[0] + lean, swh[1] + bob) if swh else (sh_sword[0] + 3 if view != "right" else sh_sword[0] + 2, sh_sword[1] + 17)
    sang = pose.get("sword_ang", 62 if view != "up" else 118)
    sz = pose.get("sword_z", "over")
    near_sword = pose.get("near_is_sword", False)
    has_sword = k["sword_on"] and pose.get("sword", True)
    out = 1.0 if view == "down" else -1.0

    def do_sword():
        if has_sword:
            sword(s, swh, sang, k)

    if view == "down":
        cape(s, view, k, bob, flare, wave, lean)
        if sz == "under":
            do_sword()
        legs(s, view, feet, k, bob)
        torso(s, view, k, bob, lean, True)
        arm(s, sh_free, fh, k, -3)
        if sz == "over":
            do_sword()
        arm(s, sh_sword, swh, k, 3)
        collar(s, view, k, bob, lean)
        head(s, view, (lean + pose.get("head_dx", 0.0), -64 + bob + pose.get("head_dy", 0.0)), k, face)
    elif view == "up":
        if sz == "under":
            do_sword()
            arm(s, sh_sword, swh, k, -3)
        legs(s, view, feet, k, bob)
        torso(s, view, k, bob, lean, True)
        arm(s, sh_free, fh, k, 3)
        if sz != "under":
            arm(s, sh_sword, swh, k, -3)
        cape(s, view, k, bob, flare, wave, lean)
        if sz == "over":
            do_sword()
            s.circle(swh, 4.9, k["glove"], INK, SW * 0.85)
        collar(s, view, k, bob, lean)
        head(s, view, (lean + pose.get("head_dx", 0.0), -64 + bob + pose.get("head_dy", 0.0)), k, face)
    else:
        # perfil: braço de longe atrás do corpo; com near_is_sword (olhando à esquerda) a espada vem para frente
        far_hand, far_sh = (fh, sh_free) if near_sword else (swh, sh_sword)
        near_hand, near_sh = (swh, (sh_free[0], sh_free[1])) if near_sword else (fh, sh_free)
        if not near_sword and sz == "under":
            do_sword()
        arm(s, far_sh, far_hand, k, 2)
        cape(s, view, k, bob, flare, wave, lean)
        legs(s, view, feet, k, bob)
        torso(s, view, k, bob, lean, not near_sword)
        if near_sword and sz == "under":
            do_sword()
        if not near_sword and sz == "over":
            do_sword()
            s.circle(far_hand, 4.9, k["glove"], INK, SW * 0.85)
        arm(s, near_sh, near_hand, k, -2)
        if near_sword and sz == "over":
            do_sword()
            s.circle(near_hand, 4.9, k["glove"], INK, SW * 0.85)
        collar(s, view, k, bob, lean)
        head(s, "right", (2 + lean + pose.get("head_dx", 0.0), -64 + bob + pose.get("head_dy", 0.0)), k, face)
    return s


def ball(angle: float, k: dict = HERO, squash: float = 1.0) -> Svg:
    """Rolamento da esquiva: herói enrolado na capa; detalhes giram com o ângulo (graus)."""
    s = Svg("b")
    c = (0, -22)
    r = 21.5
    pts = [(c[0] + math.cos(a) * r * (1 + 0.04 * math.sin(3 * a)), c[1] + math.sin(a) * r * squash) for a in [i * math.pi / 8 for i in range(16)]]
    inner = Svg(s.uid())
    inner.shaded(blob(pts), k["cape"], [(blob([(4, -44), (24, -30), (22, -2), (2, 0)]), k["cape_d"], 0.8),
                                        (blob([(-17, -34), (-5, -42), (-10, -30)]), k["cape_l"], 0.7)], SW)
    det = Svg(s.uid())
    det.shaded(blob(xform(HAIR["spiky"]["up"], 0, 0, 0.55, 0.55)), k["hair"], [], SW * 0.8)
    det2 = Svg(s.uid())
    det2.shaded(blob([(-6, -3), (6, -3), (7, 4), (-7, 4)]), k["boots"], [], SW * 0.8)
    det3 = Svg(s.uid())
    det3.ellipse((0, 0), 6.5, 3.2, k["tunic"], INK, SW * 0.7)
    rad = math.radians(angle)
    cid = inner.clip(blob(pts))
    for g, off, dist in ((det, 0, 13.5), (det2, 150, 12.5), (det3, 250, 12)):
        a = rad + math.radians(off)
        p = (c[0] + math.cos(a) * dist, c[1] + math.sin(a) * dist * squash)
        inner.group(g, f"translate({f(p[0])} {f(p[1])}) rotate({f(angle + off + 90)})", clip=cid)
    inner.path(blob(pts), stroke=INK, sw=SW)
    inner.path(f"M{f(-14)},{f(-32)}Q{f(-4)},{f(-40)} {f(8)},{f(-38)}", stroke=k["cape_l"], sw=2.4, op=0.8)
    s.group(inner)
    return s


def flip(svg: Svg) -> Svg:
    out = Svg("m")
    out.group(svg, "scale(-1 1)")
    return out
