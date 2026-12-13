"""svgkit — utilitários de desenho vetorial para as fontes de arte da ACF (SVG editável, sem assets externos).

Formas orgânicas: `blob()` gera um contorno fechado suave (B-spline quadrática pelos pontos médios), com
vértices marcados como "s" mantidos pontudos (espetos de cabelo, folhas, espinhos). Cores vêm de art/palette.txt
e das rampas abaixo (2–3 tons por material, bíblia artística). Nenhuma referência externa é lida aqui.
"""
from __future__ import annotations

import math
import random

INK = "#302A32"


def f(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(p) -> str:
    return f"{f(p[0])},{f(p[1])}"


def blob(points, closed: bool = True) -> str:
    """Contorno suave pelos pontos médios; pontos (x, y, 's') ficam pontudos."""
    P = [(p[0], p[1], len(p) > 2 and p[2] == "s") for p in points]
    n = len(P)
    if n < 3:
        return ""
    mids = [((P[i][0] + P[(i + 1) % n][0]) / 2, (P[i][1] + P[(i + 1) % n][1]) / 2) for i in range(n)]
    d = [f"M{pt(mids[-1])}"]
    for i, (x, y, sharp) in enumerate(P):
        if sharp:
            d.append(f"L{pt((x, y))}L{pt(mids[i])}")
        else:
            d.append(f"Q{pt((x, y))} {pt(mids[i])}")
    d.append("Z")
    return "".join(d)


def poly(points) -> str:
    return "M" + "L".join(pt(p) for p in points) + "Z"


def ellipse_pts(cx, cy, rx, ry, n=12, rot=0.0, jitter=0.0, rng=None):
    out = []
    for k in range(n):
        a = rot + k * 2 * math.pi / n
        j = 1.0 + (rng.uniform(-jitter, jitter) if rng and jitter else 0.0)
        out.append((cx + math.cos(a) * rx * j, cy + math.sin(a) * ry * j))
    return out


def xform(points, dx=0.0, dy=0.0, sx=1.0, sy=1.0, rot=0.0, ox=0.0, oy=0.0):
    """Escala/rotação em torno de (ox, oy) e depois translação; preserva marcadores 's'."""
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for p in points:
        x, y = (p[0] - ox) * sx, (p[1] - oy) * sy
        x, y = x * c - y * s, x * s + y * c
        q = (x + ox + dx, y + oy + dy)
        out.append(q + (p[2],) if len(p) > 2 else q)
    return out


def mirror(points, axis_x=0.0):
    return [((2 * axis_x - p[0]), p[1]) + ((p[2],) if len(p) > 2 else ()) for p in points]


class Svg:
    """Acumulador de elementos com ids únicos para clipPath."""

    def __init__(self, prefix: str = "a"):
        self.parts: list[str] = []
        self.defs: list[str] = []
        self._n = 0
        self.prefix = prefix

    def uid(self) -> str:
        self._n += 1
        return f"{self.prefix}{self._n}"

    def add(self, s: str) -> None:
        self.parts.append(s)

    def path(self, d: str, fill: str = "none", stroke: str | None = None, sw: float = 0.0, op: float = 1.0,
             clip: str | None = None, extra: str = "") -> None:
        a = [f'd="{d}"', f'fill="{fill}"']
        if stroke:
            a.append(f'stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round" stroke-linecap="round"')
        if op < 1.0:
            a.append(f'opacity="{f(op)}"')
        if clip:
            a.append(f'clip-path="url(#{clip})"')
        if extra:
            a.append(extra)
        self.parts.append(f"<path {' '.join(a)}/>")

    def clip(self, d: str) -> str:
        cid = self.uid()
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        return cid

    def shaded(self, d: str, base: str, shades=(), sw: float = 2.4, ink: str = INK, op_ink: float = 1.0) -> None:
        """Preenchimento chapado + sombras/luzes recortadas na forma + contorno por cima.
        shades: [(d, cor, opacidade)]"""
        self.path(d, fill=base)
        if shades:
            cid = self.clip(d)
            for sd, col, op in shades:
                self.path(sd, fill=col, op=op, clip=cid)
        if sw > 0:
            self.path(d, stroke=ink, sw=sw, op=op_ink)

    def line(self, a, b, col: str, w: float, op: float = 1.0) -> None:
        self.path(f"M{pt(a)}L{pt(b)}", stroke=col, sw=w, op=op)

    def limb(self, pts, w: float, col: str, sw: float = 2.4, ink: str = INK) -> None:
        """Membro com contorno: polilinha grossa em tinta + cor por cima (pontas redondas)."""
        d = "M" + "L".join(pt(p) for p in pts)
        self.path(d, stroke=ink, sw=w + 2 * sw)
        self.path(d, stroke=col, sw=w)

    def circle(self, c, r: float, fill: str, stroke: str | None = None, sw: float = 0.0, op: float = 1.0) -> None:
        a = f'cx="{f(c[0])}" cy="{f(c[1])}" r="{f(r)}" fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{f(sw)}"'
        if op < 1.0:
            a += f' opacity="{f(op)}"'
        self.parts.append(f"<circle {a}/>")

    def ellipse(self, c, rx: float, ry: float, fill: str, stroke: str | None = None, sw: float = 0.0, op: float = 1.0,
                rot: float = 0.0) -> None:
        a = f'cx="{f(c[0])}" cy="{f(c[1])}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{f(sw)}"'
        if op < 1.0:
            a += f' opacity="{f(op)}"'
        if rot:
            a += f' transform="rotate({f(rot)} {f(c[0])} {f(c[1])})"'
        self.parts.append(f"<ellipse {a}/>")

    def group(self, inner: "Svg", transform: str = "", op: float = 1.0, clip: str | None = None) -> None:
        self.defs.extend(inner.defs)
        t = f' transform="{transform}"' if transform else ""
        o = f' opacity="{f(op)}"' if op < 1.0 else ""
        g = f"<g{t}{o}>" + "".join(inner.parts) + "</g>"
        if clip:
            g = f'<g clip-path="url(#{clip})">{g}</g>'
        self.parts.append(g)

    def body(self) -> str:
        d = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return d + "".join(self.parts)


def document(w: int, h: int, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"{body}</svg>")


def rng(seed: int) -> random.Random:
    return random.Random(seed)


def lerp(a, b, t):
    return a + (b - a) * t


def hexmix(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(lerp(x, y, t)):02X}" for x, y in zip(a, b))
