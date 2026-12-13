"""AP01 V4.0 — rig do protagonista (recorte articulado + substituição de partes).

Método (decisão registrada em docs/decisions.md):
  * cabeça = raster da V3.1 (3/4) e suas derivadas (frente, costas, piscada, dor) — art/src/ap01_v4/heads.py
  * corpo = partes desenhadas por articulação (tronco, gola, capa, bolsa, braços em dois segmentos + punho,
    pernas em coxa/canela/bota, espada) com a paleta exata da V3.1, em dois tons chapados
  * cada parte recebe o próprio contorno (11 u, a linha interna da V3.1); a silhueta recebe +7 u (contorno externo)
  * unidades "u" = pixels da V3.1 full (736×859); origem no chão entre os pés; y para baixo
  * render interno 8× o tamanho de jogo, mestre 4×, jogo 1× (120 px de altura em 1920×1080)
Cada quadro é uma pose nova do esqueleto: nada é obtido girando, deslocando ou deformando a figura inteira.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PARTS = ROOT / "art/specs/AP01_V4/master/parts"

# ------------------------------------------------------------------ escala e quadro
K1 = 120.0 / 859.0           # px de jogo por u (V3.1: 859 u = 120 px)
M = 4                        # mestre = 4× o jogo
SS = 2                       # supersample interno sobre o mestre
KI = K1 * M * SS             # px internos por u
CELL = (208, 176)            # célula de jogo (1×)
PIV = (104, 156)             # pivô (chão entre os pés) na célula 1×
IW, IH = CELL[0] * M * SS, CELL[1] * M * SS
LINE = 11.0                  # u — linha interna
RING = 7.0                   # u — acréscimo do contorno da silhueta

# ------------------------------------------------------------------ paleta (amostrada da V3.1)
INK = (36, 28, 34)
SKIN = (248, 171, 111); SKIN_D = (220, 140, 92)
TUNIC = (243, 214, 168); TUNIC_D = (209, 184, 144)
CAPE = (91, 116, 87); CAPE_D = (64, 74, 64); CAPE_IN = (54, 47, 43)
LBROWN = (173, 101, 63); LBROWN_D = (141, 82, 60)
GLOVE = (141, 82, 60); GLOVE_D = (112, 64, 50)
PANTS = (120, 69, 55); PANTS_D = (92, 52, 40)
BOOT = (141, 82, 60); BOOT_D = (113, 64, 48)
BROOCH = (220, 145, 80)
GOLD = (226, 178, 72); GOLD_D = (178, 128, 52)
STEEL_L = (222, 228, 232); STEEL_D = (174, 184, 196)
GRIP = (104, 62, 44)


def rgb(c):
    return tuple(v / 255.0 for v in c)


def rot(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def polar(deg, r):
    """ângulo em graus: 0 = para baixo, +90 = para a frente (direita da tela)."""
    a = math.radians(deg)
    return (math.sin(a) * r, math.cos(a) * r)


# ------------------------------------------------------------------ primitivas de desenho (em u)
def smooth_path(cr, pts, closed=True, tension=0.5):
    """Catmull-Rom → Bézier: contornos orgânicos a partir de poucos pontos."""
    n = len(pts)
    if n < 3:
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]
        return
    P = pts
    cr.move_to(*P[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = P[(i - 1) % n] if (closed or i > 0) else P[i]
        p1, p2 = P[i], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        cr.curve_to(*c1, *c2, *p2)
    if closed:
        cr.close_path()


def poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()


def ellipse(cr, c, rx, ry, deg=0.0):
    cr.save(); cr.translate(*c); cr.rotate(math.radians(deg)); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


def capsule(cr, p0, p1, w0, w1):
    """segmento afunilado com pontas arredondadas (contorno único, sem costura)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    a = math.atan2(dy, dx)
    r0, r1 = w0 / 2, w1 / 2
    # tangentes externas aproximadas (raios diferentes)
    phi = math.asin(max(-0.99, min(0.99, (r0 - r1) / L)))
    cr.new_sub_path()
    cr.arc(p1[0], p1[1], r1, a - math.pi / 2 - phi, a + math.pi / 2 + phi)
    cr.arc(p0[0], p0[1], r0, a + math.pi / 2 + phi, a + 3 * math.pi / 2 - phi)
    cr.close_path()


def two_tone(cr, path_fn, base, shade, off):
    """sombra chapada: preenche a sombra e por cima a base deslocada, recortada pela forma."""
    path_fn(); cr.set_source_rgb(*rgb(shade)); cr.fill()
    cr.save(); path_fn(); cr.clip()
    cr.translate(*off); path_fn(); cr.set_source_rgb(*rgb(base)); cr.fill()
    cr.restore()


def ink_line(cr, pts, w=LINE, smooth=False):
    cr.set_source_rgb(*rgb(INK)); cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if smooth:
        smooth_path(cr, pts, closed=False)
    else:
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]
    cr.stroke()


# ------------------------------------------------------------------ compositor por partes
_DISK = {}


def disk(r):
    r = max(1, int(round(r)))
    if r not in _DISK:
        _DISK[r] = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return _DISK[r]


class Frame:
    def __init__(self):
        self.rgb = np.zeros((IH, IW, 3), np.uint8)
        self.a = np.zeros((IH, IW), bool)
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, IW, IH)
        self.pv = (PIV[0] * M * SS, PIV[1] * M * SS)

    def ctx(self):
        cr = cairo.Context(self.surf)
        cr.set_operator(cairo.OPERATOR_CLEAR); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
        cr.set_antialias(cairo.ANTIALIAS_NONE)
        cr.translate(*self.pv); cr.scale(KI, KI)
        return cr

    def commit(self, outline=True, no_line_mask=None):
        self.surf.flush()
        buf = np.frombuffer(self.surf.get_data(), np.uint8).reshape(IH, self.surf.get_stride() // 4, 4)[:, :IW]
        m = buf[..., 3] > 127
        if not m.any():
            return
        x, y, w, h = cv2.boundingRect(m.astype(np.uint8))
        r = int(round(LINE * KI))
        x0, y0 = max(0, x - r - 2), max(0, y - r - 2)
        x1, y1 = min(IW, x + w + r + 2), min(IH, y + h + r + 2)
        sub = m[y0:y1, x0:x1]
        if outline:
            band = cv2.dilate(sub.astype(np.uint8), disk(r)).astype(bool)
            if no_line_mask is not None:
                band &= ~no_line_mask[y0:y1, x0:x1]
            self.rgb[y0:y1, x0:x1][band] = INK
            self.a[y0:y1, x0:x1] |= band
        col = buf[y0:y1, x0:x1][..., [2, 1, 0]]
        self.rgb[y0:y1, x0:x1][sub] = col[sub]
        self.a[y0:y1, x0:x1] |= sub

    def part(self, draw, outline=True):
        cr = self.ctx(); draw(cr); del cr
        self.commit(outline)

    def image(self, img, anchor_px, at, scale=1.0, deg=0.0, flip=False, cut_y=None):
        """raster (cabeça) ancorado: anchor_px no raster vai para 'at' (u); sem contorno na borda de corte."""
        cr = self.ctx()
        cr.translate(*at); cr.rotate(math.radians(deg)); cr.scale(scale * (-1 if flip else 1), scale)
        cr.translate(-anchor_px[0], -anchor_px[1])
        pat = cairo.SurfacePattern(img)
        pat.set_filter(cairo.FILTER_GOOD)
        cr.set_source(pat); cr.paint()
        # região da borda de corte (pescoço): não recebe contorno
        nl = None
        self.surf.flush()
        buf = np.frombuffer(self.surf.get_data(), np.uint8).reshape(IH, self.surf.get_stride() // 4, 4)[:, :IW]
        if cut_y is not None:
            # pontos abaixo da linha de corte, no referencial do raster
            inv = cr.get_matrix(); inv.invert()
            ys, xs = np.nonzero(buf[..., 3] > 127)
            if len(xs):
                ty = inv.yy * ys + inv.yx * xs + inv.y0
                low = ty > cut_y - 26
                nl = np.zeros((IH, IW), bool)
                nl[ys[low], xs[low]] = True
                nl = cv2.dilate(nl.astype(np.uint8), disk(LINE * KI + 2)).astype(bool)
        del cr
        self.commit(True, no_line_mask=nl)

    def finish(self):
        ring = cv2.dilate(self.a.astype(np.uint8), disk(RING * KI)).astype(bool)
        out = np.zeros((IH, IW, 4), np.uint8)
        out[ring & ~self.a, :3] = INK
        out[self.a, :3] = self.rgb[self.a]
        out[..., 3] = (ring | self.a) * 255
        return Image.fromarray(out, "RGBA")


def to_master(img):
    return img.resize((CELL[0] * M, CELL[1] * M), Image.LANCZOS)


def to_game(img):
    return img.resize(CELL, Image.LANCZOS)


# ------------------------------------------------------------------ cabeças
_HEADS = {}


def head(name):
    if name not in _HEADS:
        im = Image.open(PARTS / f"{name}.png").convert("RGBA")
        meta = json.loads((PARTS / f"{name}.json").read_text())
        a = np.array(im)
        bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]])
        bgra[..., :3] = (bgra[..., :3].astype(np.uint16) * bgra[..., 3:4] // 255).astype(np.uint8)  # pré-multiplicado
        surf = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)
        _HEADS[name] = (surf, meta)
    return _HEADS[name]


# ------------------------------------------------------------------ pose
@dataclass
class Pose:
    view: str = "side"                       # side (3/4 direita), front (baixo), back (cima)
    body: tuple = (0.0, 0.0)                 # deslocamento da pelve (u)
    lean: float = 0.0                        # inclinação do tronco (graus, + = para a frente)
    twist: float = 0.0                       # torção do tronco (-1..1), vistas frente/costas: ombro que lidera avança
    head: tuple = (0.0, 0.0)                 # deslocamento extra da cabeça
    head_rot: float = 0.0
    face: str = ""                           # "", "blink", "hurt"
    # pernas: perfil (ângulo da coxa, flexão do joelho, ângulo do pé, levantamento);
    #         frente/costas (abertura, flexão, alcance do pé, levantamento) — próxima (n) e distante (f)
    leg_n: tuple = (0.0, 0.0, 0.0, 0.0)
    leg_f: tuple = (0.0, 0.0, 0.0, 0.0)
    hip_dx: float = 1.0                      # fração do afastamento dos quadris (perfil da corrida: < 1)
    # braços: (ombro, cotovelo, punho) — próximo/livre (n) e da espada (s)
    arm_n: tuple = (0.0, 0.0, 0.0)
    arm_s: tuple = (0.0, 0.0, 0.0)
    sword: float = 0.0                       # ângulo da espada relativo ao antebraço
    sword_back: bool = False                 # espada atrás do corpo (preparação por cima do ombro)
    sword_len: float = 1.0                   # escorço da lâmina (vista frente/costas)
    cape_wind: float = 0.0                   # 0 parado .. 1 corrida
    cape_phase: float = 0.0
    cape_lift: float = 0.0
    bag_swing: float = 0.0
    squash: float = 1.0                      # respiração/impacto do tronco (escala vertical da parte superior)
    extras: dict = field(default_factory=dict)


# ------------------------------------------------------------------ esqueleto de repouso (vista 3/4 direita)
SIDE = dict(
    pelvis=(2.0, -152.0),
    hip_n=(-82.0, -150.0), hip_f=(84.0, -150.0),
    thigh=60.0, shin=52.0,
    sh_n=(-112.0, -364.0), sh_s=(110.0, -366.0),
    upper=64.0, fore=66.0,
    neck=(31.0, -452.0),
)
REST_ARM_N = (8.0, -6.0, 0.0)     # ombro, cotovelo
REST_ARM_S = (-38.0, 8.0, 0.0)


def A(x, y):
    """coordenada da V3.1 full → u relativo ao pivô."""
    return (x - 370.0, y - 832.0)


# ------------------------------------------------------------------ partes comuns
def draw_boot_side(cr, ankle, deg, length=118.0, near=True):
    """bota de perfil, bico para a direita; 'deg' gira o pé em torno do tornozelo (+ = bico para baixo)."""
    base, shade = (BOOT, BOOT_D) if near else (BOOT_D, (96, 54, 42))
    pts = [(-28, -16), (-38, 8), (-34, 30), (-10, 36), (length - 56, 36), (length - 40, 30), (length - 36, 12),
           (length - 52, -4), (24, -12)]
    P = [add(ankle, rot(p, deg)) for p in pts]
    two_tone(cr, lambda: smooth_path(cr, P, tension=0.35), base, shade, rot((6, -8), deg))
    sole = [add(ankle, rot(p, deg)) for p in ((-36, 30), (length - 40, 30))]
    ink_line(cr, sole, w=LINE * 0.7)


def draw_leg_side(cr, hip, a1, a2, foot_deg, thigh, shin, near=True):
    knee = add(hip, polar(a1, thigh))
    ankle = add(knee, polar(a1 - a2, shin))
    pb, ps = (PANTS, PANTS_D) if near else (PANTS_D, (78, 44, 34))
    bb, bs = (BOOT, BOOT_D) if near else (BOOT_D, (96, 54, 42))
    cb, cs = (LBROWN, LBROWN_D) if near else (LBROWN_D, BOOT_D)
    return knee, ankle, (pb, ps, bb, bs, cb, cs)


def leg_parts(fr, hip, a1, a2, foot_deg, thigh, shin, near=True, foot_len=118.0):
    knee, ankle, (pb, ps, bb, bs, cb, cs) = draw_leg_side(None, hip, a1, a2, foot_deg, thigh, shin, near)
    def thigh_p(cr):
        two_tone(cr, lambda: capsule(cr, hip, knee, 92, 80), pb, ps, rot((10, -4), a1))
    def shin_p(cr):
        d = polar(a1 - a2, 1.0)
        top = add(knee, d, -6)
        two_tone(cr, lambda: capsule(cr, top, ankle, 82, 74), bb, bs, rot((8, -4), a1 - a2))
        # dobra do cano (faixa clara) logo abaixo do joelho
        c0, c1 = add(knee, d, -12), add(knee, d, 26)
        cr.save(); capsule(cr, top, ankle, 82, 74); cr.clip()
        cr.set_source_rgb(*rgb(cb)); capsule(cr, c0, c1, 104, 100); cr.fill(); cr.restore()
        cr.set_source_rgb(*rgb(cb)); capsule(cr, c0, c1, 100, 96); cr.fill()
        ink_line(cr, [add(c1, rot(polar(a1 - a2 + 90, 1), 0), 46), add(c1, polar(a1 - a2 - 90, 1), 46)], w=LINE * 0.8)
        draw_boot_side(cr, ankle, foot_deg, length=foot_len, near=near)
    fr.part(thigh_p)
    fr.part(shin_p)
    return knee, ankle


def arm_parts(fr, sh, s1, e, upper, fore, sleeve=True, fist_deg=0.0, near=True, open_hand=False):
    elbow = add(sh, polar(s1, upper))
    hand = add(elbow, polar(s1 + e, fore))
    d = polar(s1 + e, 1.0)
    tb, ts = (TUNIC, TUNIC_D) if near else (TUNIC_D, (182, 158, 122))
    gb, gs = (GLOVE, GLOVE_D) if near else (GLOVE_D, (96, 54, 42))
    def up(cr):
        two_tone(cr, lambda: capsule(cr, sh, elbow, 64, 46), tb, ts, rot((8, -6), s1))
    def lo(cr):
        wrist = add(hand, d, -24)
        cr.set_source_rgb(*rgb(SKIN if near else SKIN_D)); capsule(cr, elbow, wrist, 44, 42); cr.fill()
        cuff0 = add(elbow, d, fore * 0.42)
        two_tone(cr, lambda: capsule(cr, cuff0, hand, 58, 52), gb, gs, rot((6, -6), s1 + e))
        cr.set_source_rgb(*rgb(LBROWN if near else LBROWN_D)); capsule(cr, cuff0, add(cuff0, d, 14), 62, 60); cr.fill()
    def fist(cr):
        two_tone(cr, lambda: ellipse(cr, hand, 40, 35, s1 + e), gb, gs, (6, -7))
        # dedos: uma linha curta (legível a 1×)
        ink_line(cr, [add(hand, rot((-14, 10), fist_deg)), add(hand, rot((12, 14), fist_deg))], w=LINE * 0.6)
    fr.part(up)
    fr.part(lo)
    fr.part(fist)
    return elbow, hand


class Sword:
    """espada curta da V3.1: lâmina reta em dois tons, guarda e pomo dourados.
    deg: direção da lâmina (0 = para cima, + = horário). length: escorço (vistas frente/costas)."""
    def __init__(self, hand, deg, length=1.0):
        self.hand, self.deg, self.k = hand, deg, max(length, 0.15)
        self.n = rot((1, 0), deg)
        self.G = add(hand, self.dirv(46))
        self.tip = add(self.G, self.dirv(196))

    def dirv(self, k):
        return rot((0, -k * self.k), self.deg)

    def under(self, fr):
        pomo = add(self.hand, self.dirv(-46))
        def draw(cr):
            cr.set_source_rgb(*rgb(GRIP)); capsule(cr, pomo, self.G, 20, 20); cr.fill()
            cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, pomo, 12, 12); cr.fill()
        fr.part(draw)

    def over(self, fr):
        G, tip, n = self.G, self.tip, self.n
        def blade(cr):
            HW = 17.0
            p0, p1 = add(G, self.dirv(6)), add(G, self.dirv(146))
            cr.set_source_rgb(*rgb(STEEL_L)); poly(cr, [add(p0, n, -HW), add(p1, n, -HW), tip, add(p1, n, HW), add(p0, n, HW)]); cr.fill()
            cr.set_source_rgb(*rgb(STEEL_D)); poly(cr, [p0, p1, tip, add(p1, n, HW), add(p0, n, HW)]); cr.fill()
        fr.part(blade)
        def guard(cr):
            GH, GT = 40.0, 10.0
            cr.set_source_rgb(*rgb(GOLD)); capsule(cr, add(G, n, -GH), add(G, n, GH), 2 * GT, 2 * GT); cr.fill()
            cr.set_source_rgb(*rgb(GOLD_D)); capsule(cr, add(G, n, GH * 0.3), add(G, n, GH), GT, GT); cr.fill()
        fr.part(guard)


# ------------------------------------------------------------------ capa (vela com pontos livres)
def cape_points(base, free, pose, wind_vec, wave_amp=10.0):
    out = []
    for i, ((x, y), w) in enumerate(zip(base, free)):
        ph = pose.cape_phase + i * 0.85
        wx = wind_vec[0] * pose.cape_wind * w
        wy = wind_vec[1] * pose.cape_wind * w - pose.cape_lift * w
        amp = wave_amp * (0.35 + pose.cape_wind) * w
        out.append((x + wx + math.sin(ph) * amp * 0.6, y + wy + math.cos(ph * 1.3) * amp))
    return out


# ------------------------------------------------------------------ vista 3/4 (direita)
CAPE_SIDE = [A(445, 392), A(330, 382), A(250, 402), A(165, 430), A(88, 468), A(30, 505), A(16, 560), A(26, 612),
             A(44, 604), A(58, 634), A(84, 620), A(98, 646), A(112, 638), A(140, 662), A(160, 648), A(182, 674),
             A(206, 660), A(222, 684), A(250, 670), A(268, 690), A(292, 672), A(330, 640), A(430, 560)]
CAPE_SIDE_FREE = [0, 0, 0.05, 0.2, 0.45, 0.7, 0.85, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.98, 0.95, 0.92, 0.9, 0.86,
                  0.82, 0.75, 0.4, 0.1]

TUNIC_SIDE = [A(330, 428), A(256, 448), A(234, 520), A(238, 600), A(262, 656), A(330, 668), A(420, 670), A(500, 652),
              A(498, 590), A(488, 500), A(466, 448), A(425, 428)]
COLLAR_SIDE = [A(232, 432), A(268, 396), A(330, 372), A(400, 366), A(462, 378), A(502, 408), A(506, 440), A(478, 452),
               A(432, 430), A(400, 426), A(338, 442), A(280, 470), A(242, 482)]


def render_side(pose: Pose) -> Image.Image:
    fr = Frame()
    S = SIDE
    pel_rest = S["pelvis"]
    pel = add(pel_rest, pose.body)
    sq = pose.squash

    def T(p):
        """ponto preso ao tronco (gira com 'lean' em torno da pelve, respira com 'squash')."""
        v = (p[0] - pel_rest[0], (p[1] - pel_rest[1]) * sq)
        return add(pel, rot(v, pose.lean))

    # capa (atrás de tudo)
    cbase = [T(p) for p in CAPE_SIDE]
    cpts = cape_points(cbase, CAPE_SIDE_FREE, pose, wind_vec=(-70, -90))
    def cape(cr):
        two_tone(cr, lambda: smooth_path(cr, cpts, tension=0.4), CAPE, CAPE_D, (16, -22))
        ink_line(cr, [cpts[3], lerp(cpts[3], cpts[8], 0.5), lerp(cpts[4], cpts[9], 0.8)], w=LINE * 0.8, smooth=True)
        ink_line(cr, [lerp(cpts[2], cpts[16], 0.3), lerp(cpts[3], cpts[13], 0.55), lerp(cpts[3], cpts[13], 0.85)], w=LINE * 0.8, smooth=True)
    fr.part(cape)

    # braço da espada e espada atrás (preparação por cima do ombro)
    sh_s = T(S["sh_s"])
    s1, e, _ = pose.arm_s
    elbow_s = add(sh_s, polar(s1, S["upper"])); hand_s = add(elbow_s, polar(s1 + e, S["fore"]))
    sw = Sword(hand_s, pose.sword, pose.sword_len)
    arm_front = pose.extras.get("arm_s_front", True)
    if pose.sword_back:
        sw.under(fr); sw.over(fr)
    if not arm_front:
        if not pose.sword_back:
            sw.under(fr)
        arm_parts(fr, sh_s, s1, e, S["upper"], S["fore"], near=False)
        if not pose.sword_back:
            sw.over(fr)

    # pernas (distante primeiro)
    hx = pose.hip_dx
    for key, leg, near in (("hip_f", pose.leg_f, False), ("hip_n", pose.leg_n, True)):
        h = S[key]
        hip = add(pel, ((h[0] - pel_rest[0]) * hx, h[1] - pel_rest[1] - leg[3]))
        leg_parts(fr, hip, leg[0], leg[1], leg[2], S["thigh"], S["shin"], near=near, foot_len=118 if not near else 108)

    # tronco
    tun = [T(p) for p in TUNIC_SIDE]
    def tunic(cr):
        two_tone(cr, lambda: smooth_path(cr, tun, tension=0.45), TUNIC, TUNIC_D, (16, -8))
        ink_line(cr, [T(A(455, 565)), T(A(461, 610)), T(A(464, 650))], w=LINE * 0.8, smooth=True)
        # cinto
        b = [T(A(334, 504)), T(A(492, 497)), T(A(494, 531)), T(A(336, 539))]
        cr.set_source_rgb(*rgb(PANTS_D)); poly(cr, b); cr.fill()
        ink_line(cr, [b[0], b[1]], w=LINE * 0.8); ink_line(cr, [b[3], b[2]], w=LINE * 0.8)
        bk = [T(A(410, 498)), T(A(446, 497)), T(A(447, 536)), T(A(411, 538))]
        cr.set_source_rgb(*rgb(GOLD_D)); poly(cr, bk); cr.fill()
        cr.set_source_rgb(*rgb(INK)); cr.set_line_width(LINE * 0.7); poly(cr, bk); cr.stroke()
        # alça da bolsa
        st = [T(A(408, 424)), T(A(432, 432)), T(A(342, 578)), T(A(318, 570))]
        cr.set_source_rgb(*rgb(LBROWN)); poly(cr, st); cr.fill()
        ink_line(cr, [st[0], st[3]], w=LINE * 0.7); ink_line(cr, [st[1], st[2]], w=LINE * 0.7)
        # medalhão
        mc = T(A(385, 600))
        ink_line(cr, [T(A(385, 538)), mc], w=LINE * 0.6)
        cr.set_source_rgb(*rgb(INK)); ellipse(cr, mc, 33, 33); cr.fill()
        cr.set_source_rgb(*rgb(PANTS)); ellipse(cr, mc, 27, 27); cr.fill()
        cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, mc, 19, 19); cr.fill()
        cr.set_source_rgb(*rgb(GOLD_D)); cr.save(); ellipse(cr, mc, 19, 19); cr.clip(); ellipse(cr, add(mc, (7, 7)), 19, 19); cr.fill(); cr.restore()
    fr.part(tunic)

    # bolsa (balança com atraso)
    bag_top = T(A(300, 566))
    def bag(cr):
        cr.save(); cr.translate(*bag_top); cr.rotate(math.radians(pose.bag_swing)); cr.translate(-bag_top[0], -bag_top[1])
        body = [A(244, 566), A(344, 566), A(348, 640), A(330, 664), A(258, 664), A(240, 640)]
        body = [T(p) for p in body]
        two_tone(cr, lambda: smooth_path(cr, body, tension=0.3), LBROWN, LBROWN_D, (10, -8))
        flap = [T(A(240, 566)), T(A(348, 566)), T(A(344, 606)), T(A(296, 618)), T(A(244, 606))]
        cr.set_source_rgb(*rgb(LBROWN_D)); smooth_path(cr, flap, tension=0.3); cr.fill()
        ink_line(cr, [flap[4], flap[3], flap[2]], w=LINE * 0.8, smooth=True)
        cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, T(A(296, 612)), 9, 9); cr.fill()
        cr.restore()
    fr.part(bag)

    # gola da capa e broche
    col = [T(p) for p in COLLAR_SIDE]
    col = cape_points(col, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.1, 0.2], pose, (-20, -10), wave_amp=4)
    def collar(cr):
        two_tone(cr, lambda: smooth_path(cr, col, tension=0.4), CAPE, CAPE_D, (0, -12))
    fr.part(collar)
    def brooch(cr):
        cr.set_source_rgb(*rgb(BROOCH)); ellipse(cr, T(A(402, 408)), 20, 20); cr.fill()
        cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, T(A(398, 403)), 8, 8); cr.fill()
    fr.part(brooch)

    # braço livre (lado próximo, junto à bolsa)
    n1, ne, _ = pose.arm_n
    arm_parts(fr, T(S["sh_n"]), n1, ne, S["upper"], S["fore"], near=True)

    # cabeça
    hname = "head_34" + (f"_{pose.face}" if pose.face else "")
    img, meta = head(hname)
    neck = add(T(S["neck"]), pose.head)
    fr.image(img, meta["neck"], neck, deg=pose.head_rot + pose.lean * 0.5, cut_y=meta["eyes"]["cut_y"])

    # braço da espada (frente)
    if arm_front:
        if not pose.sword_back:
            sw.under(fr)
        arm_parts(fr, sh_s, s1, e, S["upper"], S["fore"], near=True)
        if not pose.sword_back:
            sw.over(fr)
    return fr.finish()


def rest_side():
    return Pose(view="side", arm_n=(-11.0, -4.0, 0.0), arm_s=(16.0, 30.0, 0.0), sword=44.0)


# ------------------------------------------------------------------ vistas de frente (baixo) e de costas (cima)
FB = dict(pelvis=(0.0, -152.0), hip=62.0, thigh=60.0, shin=52.0, sh=(128.0, -372.0), upper=64.0, fore=66.0,
          neck=(0.0, -452.0))
TUNIC_FRONT = [(-40, -424), (-112, -404), (-128, -330), (-126, -250), (-136, -168), (-60, -158), (0, -156), (60, -158),
               (136, -168), (126, -250), (128, -330), (112, -404), (40, -424)]
COLLAR_FRONT = [(-142, -392), (-110, -430), (-50, -448), (0, -452), (50, -448), (110, -430), (142, -392), (128, -372),
                (70, -398), (0, -408), (-70, -398), (-128, -372)]
CAPE_FRONT = [(-112, -420), (-150, -392), (-178, -300), (-196, -200), (-182, -176), (-170, -150), (-150, -168), (-130, -146),
              (130, -146), (150, -168), (170, -150), (182, -176), (196, -200), (178, -300), (150, -392), (112, -420)]
CAPE_FRONT_FREE = [0, 0.05, 0.4, 0.8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.8, 0.4, 0.05]
CAPE_BACK = [(-60, -440), (-124, -414), (-142, -340), (-152, -250), (-160, -170), (-140, -150), (-118, -170), (-96, -140),
             (-70, -162), (-44, -134), (-16, -158), (12, -130), (40, -156), (66, -132), (92, -160), (118, -140), (138, -166),
             (160, -150), (156, -250), (146, -340), (128, -414), (60, -440)]
CAPE_BACK_FREE = [0, 0.02, 0.3, 0.6, 0.9, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.6, 0.3, 0.02, 0]


def draw_boot_fb(cr, ankle, back=False, near=True, lift=0.0):
    """bota vista de frente (bico para a câmera) ou de trás (calcanhar)."""
    base, shade = (BOOT, BOOT_D) if near else (BOOT_D, (96, 54, 42))
    if back:
        pts = [(-40, -24), (-44, 6), (-38, 28), (0, 34), (38, 28), (44, 6), (40, -24)]
    else:
        pts = [(-40, -24), (-46, 10), (-44, 34), (-20, 46), (20, 46), (44, 34), (46, 10), (40, -24)]
    P = [add(ankle, p) for p in pts]
    two_tone(cr, lambda: smooth_path(cr, P, tension=0.4), base, shade, (8, -8))


def leg_fb(fr, hip, bend, lift, back=False, near=True, splay=0.0, reach=0.0):
    """perna de frente/costas: 'bend' encurta a perna (joelho para a câmera), 'lift' tira o pé do chão,
    'reach' põe o pé à frente (+, mais baixo na tela) ou atrás (−) do quadril — é o pé que acompanha o chão na corrida."""
    th, sh = FB["thigh"], FB["shin"]
    k = math.cos(math.radians(bend))
    knee = add(hip, (splay * 0.5, th * (0.55 + 0.45 * k) + reach * 0.45))
    ankle = add(knee, (splay * 0.5, sh * (0.6 + 0.4 * k) - lift + reach * 0.55))
    pb, ps = (PANTS, PANTS_D) if near else (PANTS_D, (78, 44, 34))
    bb, bs = (BOOT, BOOT_D) if near else (BOOT_D, (96, 54, 42))
    cb = LBROWN if near else LBROWN_D
    def thigh(cr):
        two_tone(cr, lambda: capsule(cr, hip, knee, 92, 82), pb, ps, (10, -4))
    def shin(cr):
        two_tone(cr, lambda: capsule(cr, add(knee, (0, -6)), ankle, 82, 74), bb, bs, (8, -4))
        cr.set_source_rgb(*rgb(cb)); capsule(cr, add(knee, (0, -10)), add(knee, (0, 22)), 100, 96); cr.fill()
        ink_line(cr, [add(knee, (-46, 26)), add(knee, (46, 26))], w=LINE * 0.8)
        draw_boot_fb(cr, ankle, back=back, near=near)
    fr.part(thigh); fr.part(shin)


def arm_fb(fr, sh, s1, e, near=True, fwd=0.0):
    """braço de frente/costas. s1/e no plano da tela (0 = para baixo, + = para a direita da imagem).
    fwd (−1..1): braço para a câmera (+) encurta o antebraço e aumenta o punho; para trás (−) encurta e esconde."""
    up_len = FB["upper"] * (1 - 0.35 * abs(fwd))
    fo_len = FB["fore"] * (1 - 0.45 * abs(fwd))
    return arm_parts(fr, sh, s1, e, up_len, fo_len, near=near)


def render_fb(pose: Pose) -> Image.Image:
    back = pose.view == "back"
    fr = Frame()
    pel_rest = FB["pelvis"]
    pel = add(pel_rest, pose.body)
    sq = pose.squash
    tw = pose.twist
    def T(p):
        """ponto do tronco: respira (squash), torce em torno do eixo vertical (twist: o ombro que lidera avança,
        o tronco estreita e a parte de cima desliza para o lado do giro) e inclina (lean) em torno da pelve."""
        v = (p[0] - pel_rest[0], (p[1] - pel_rest[1]) * sq)
        h = min(max(-v[1] / 300.0, 0.0), 1.0)
        v = (v[0] * (1.0 - 0.16 * abs(tw) * h) + tw * 34.0 * h, v[1] + tw * (v[0] / 128.0) * 12.0 * h)
        return add(pel, rot(v, pose.lean))
    # lado da espada: frente → direita da imagem (mão esquerda do herói); costas → esquerda da imagem
    ss = -1 if back else 1

    if not back:
        cp = cape_points([T(p) for p in CAPE_FRONT], CAPE_FRONT_FREE, pose, wind_vec=(0, -60), wave_amp=8)
        def cape(cr):
            two_tone(cr, lambda: smooth_path(cr, cp, tension=0.4), CAPE_D, CAPE_IN, (0, -26))
        fr.part(cape)

    # braço da espada atrás do corpo (preparação)
    s1, e, fwd_s = pose.arm_s
    sh_s = T((FB["sh"][0] * ss, FB["sh"][1]))
    up_len = FB["upper"] * (1 - 0.35 * abs(fwd_s)); fo_len = FB["fore"] * (1 - 0.45 * abs(fwd_s))
    elbow_s = add(sh_s, polar(s1, up_len)); hand_s = add(elbow_s, polar(s1 + e, fo_len))
    sw = Sword(hand_s, pose.sword, pose.sword_len)
    arm_front = pose.extras.get("arm_s_front", True)
    if pose.sword_back:
        sw.under(fr); sw.over(fr)
    if not arm_front:
        if not pose.sword_back:
            sw.under(fr)
        arm_parts(fr, sh_s, s1, e, up_len, fo_len, near=False)
        if not pose.sword_back:
            sw.over(fr)

    # pernas
    for sgn, leg in ((-1, pose.leg_n), (1, pose.leg_f)):
        hip = add(pel, (sgn * FB["hip"] * pose.hip_dx, -leg[3] * 0.0))
        leg_fb(fr, hip, leg[1], leg[3], back=back, near=True, splay=leg[0], reach=leg[2])

    if back:
        # bolsa (quadril direito do herói = direita da imagem nas costas), parcialmente sob a capa
        def bag(cr):
            b = [T(p) for p in ((86, -262), (150, -262), (156, -196), (140, -176), (96, -176), (82, -196))]
            two_tone(cr, lambda: smooth_path(cr, b, tension=0.3), LBROWN, LBROWN_D, (10, -8))
        fr.part(bag)

    # túnica
    tun = [T(p) for p in TUNIC_FRONT]
    def tunic(cr):
        two_tone(cr, lambda: smooth_path(cr, tun, tension=0.45), TUNIC, TUNIC_D, (12, -6) if not back else (-12, -6))
        b = [T((-126, -334)), T((0, -326)), T((126, -334)), T((126, -302)), T((0, -294)), T((-126, -302))]
        cr.set_source_rgb(*rgb(PANTS_D)); poly(cr, b); cr.fill()
        ink_line(cr, b[0:3], w=LINE * 0.8); ink_line(cr, b[3:6], w=LINE * 0.8)
        if not back:
            bk = [T((-20, -332)), T((20, -332)), T((20, -292)), T((-20, -292))]
            cr.set_source_rgb(*rgb(GOLD_D)); poly(cr, bk); cr.fill()
            cr.set_source_rgb(*rgb(INK)); cr.set_line_width(LINE * 0.7); poly(cr, bk); cr.stroke()
            st = [T((58, -420)), T((84, -412)), T((-84, -246)), T((-108, -256))]
            cr.set_source_rgb(*rgb(LBROWN)); poly(cr, st); cr.fill()
            ink_line(cr, [st[0], st[3]], w=LINE * 0.7); ink_line(cr, [st[1], st[2]], w=LINE * 0.7)
            mc = T((18, -236))
            ink_line(cr, [T((18, -294)), mc], w=LINE * 0.6)
            cr.set_source_rgb(*rgb(INK)); ellipse(cr, mc, 33, 33); cr.fill()
            cr.set_source_rgb(*rgb(PANTS)); ellipse(cr, mc, 27, 27); cr.fill()
            cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, mc, 19, 19); cr.fill()
            cr.set_source_rgb(*rgb(GOLD_D)); cr.save(); ellipse(cr, mc, 19, 19); cr.clip(); ellipse(cr, add(mc, (7, 7)), 19, 19); cr.fill(); cr.restore()
        else:
            st = [T((-70, -420)), T((-46, -424)), T((110, -262)), T((88, -252))]
            cr.set_source_rgb(*rgb(LBROWN)); poly(cr, st); cr.fill()
            ink_line(cr, [st[0], st[3]], w=LINE * 0.7); ink_line(cr, [st[1], st[2]], w=LINE * 0.7)
    fr.part(tunic)

    if not back:
        def bag(cr):
            top = T((-110, -262))
            cr.save(); cr.translate(*top); cr.rotate(math.radians(pose.bag_swing)); cr.translate(-top[0], -top[1])
            b = [T(p) for p in ((-156, -262), (-66, -262), (-62, -196), (-78, -172), (-140, -172), (-160, -196))]
            two_tone(cr, lambda: smooth_path(cr, b, tension=0.3), LBROWN, LBROWN_D, (10, -8))
            fl = [T(p) for p in ((-160, -262), (-62, -262), (-66, -226), (-110, -214), (-156, -226))]
            cr.set_source_rgb(*rgb(LBROWN_D)); smooth_path(cr, fl, tension=0.3); cr.fill()
            ink_line(cr, [fl[4], fl[3], fl[2]], w=LINE * 0.8, smooth=True)
            cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, T((-110, -220)), 9, 9); cr.fill()
            cr.restore()
        fr.part(bag)
        col = [T(p) for p in COLLAR_FRONT]
        def collar(cr):
            two_tone(cr, lambda: smooth_path(cr, col, tension=0.4), CAPE, CAPE_D, (0, -12))
        fr.part(collar)
        def brooch(cr):
            cr.set_source_rgb(*rgb(BROOCH)); ellipse(cr, T((26, -416)), 20, 20); cr.fill()
            cr.set_source_rgb(*rgb(GOLD)); ellipse(cr, T((22, -411)), 8, 8); cr.fill()
        fr.part(brooch)
    else:
        cp = cape_points([T(p) for p in CAPE_BACK], CAPE_BACK_FREE, pose, wind_vec=(0, -40), wave_amp=8)
        def cape(cr):
            two_tone(cr, lambda: smooth_path(cr, cp, tension=0.4), CAPE, CAPE_D, (12, -30))
            ink_line(cr, [lerp(cp[1], cp[6], 0.35), lerp(cp[2], cp[8], 0.7), cp[9]], w=LINE * 0.8, smooth=True)
            ink_line(cr, [lerp(cp[20], cp[15], 0.35), lerp(cp[19], cp[14], 0.7), cp[13]], w=LINE * 0.8, smooth=True)
            ink_line(cr, [lerp(cp[0], cp[21], 0.5), lerp(cp[0], cp[11], 0.5), lerp(cp[0], cp[11], 0.85)], w=LINE * 0.7, smooth=True)
        fr.part(cape)

    # braço livre
    n1, ne, fwd_n = pose.arm_n
    arm_fb(fr, T((-FB["sh"][0] * ss, FB["sh"][1])), n1, ne, near=True, fwd=fwd_n)

    # cabeça
    hname = ("head_back" if back else "head_front" + (f"_{pose.face}" if pose.face else ""))
    img, meta = head(hname)
    neck = add(T(FB["neck"]), pose.head)
    fr.image(img, meta["neck"], neck, deg=pose.head_rot, cut_y=meta["eyes"]["cut_y"])
    if back:
        # gola da capa por cima da nuca? não: o cabelo cobre a gola nas costas
        pass

    if arm_front:
        if not pose.sword_back:
            sw.under(fr)
        arm_parts(fr, sh_s, s1, e, up_len, fo_len, near=True)
        if not pose.sword_back:
            sw.over(fr)
    return fr.finish()


def render_ball(pose: Pose) -> Image.Image:
    """esquiva: herói enrolado na capa; cabelo, luva e botas saem da bola e giram com ela."""
    fr = Frame()
    th = pose.extras.get("ball_rot", 0.0)
    C = (0.0, -168.0)
    R = 150.0
    def at(deg, d):
        a = math.radians(th + deg)
        return (C[0] + math.sin(a) * d, C[1] - math.cos(a) * d)
    def boots(cr):
        for off, near in ((188.0, False), (214.0, True)):
            p = at(off, 150.0)
            draw_boot_side(cr, p, th + off + 90.0, length=104.0, near=near)
    fr.part(boots)
    img, meta = head("head_back")
    fr.image(img, (meta["neck"][0], meta["neck"][1] - 190), at(24.0, 96.0), scale=0.66, deg=th + 24.0, cut_y=None)
    def disk(cr):
        two_tone(cr, lambda: ellipse(cr, C, R, R), CAPE, CAPE_D, rot((12, -22), 0))
        ink_line(cr, [at(130, 24), at(160, 76), at(200, 118)], w=LINE * 0.8, smooth=True)
        ink_line(cr, [at(-60, 40), at(-28, 92), at(10, 126)], w=LINE * 0.8, smooth=True)
        cr.set_source_rgb(*rgb(BROOCH)); ellipse(cr, at(70, 60), 18, 18); cr.fill()
    fr.part(disk)
    def glove(cr):
        p = at(112.0, 142.0)
        two_tone(cr, lambda: ellipse(cr, p, 40, 35, th), GLOVE, GLOVE_D, (6, -7))
    fr.part(glove)
    return fr.finish()


def render(pose: Pose, flip=False) -> Image.Image:
    if pose.extras.get("ball"):
        im = render_ball(pose)
    elif pose.view == "side":
        im = render_side(pose)
    else:
        im = render_fb(pose)
    fall = pose.extras.get("fall")
    if fall:
        # queda: o corpo tomba para trás como um todo (rotação física do corpo inteiro, só na morte)
        a = np.array(im)
        pv = (PIV[0] * M * SS, PIV[1] * M * SS)
        ys, xs = np.nonzero(a[..., 3] > 0)
        cen = ((xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0)
        Mr = cv2.getRotationMatrix2D(cen, fall, 1.0)
        # após girar em torno do centro do corpo, assenta no chão e centraliza no pivô
        pts = np.stack([xs, ys, np.ones_like(xs)], 1).astype(np.float32) @ Mr.T
        Mr[0, 2] += pv[0] - (pts[:, 0].min() + pts[:, 0].max()) / 2
        Mr[1, 2] += pv[1] - pts[:, 1].max() + RING * KI
        im = Image.fromarray(cv2.warpAffine(a, Mr, (IW, IH), flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0)), "RGBA")
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def rest_front():
    return Pose(view="front", arm_n=(-10.0, -6.0, 0.0), arm_s=(12.0, 26.0, 0.0), sword=40.0)


def rest_back():
    return Pose(view="back", arm_n=(10.0, 6.0, 0.0), arm_s=(-12.0, -14.0, 0.0), sword=200.0)


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rig_test")
    out.mkdir(parents=True, exist_ok=True)
    for nm, ps in (("side", rest_side()), ("front", rest_front()), ("back", rest_back())):
        im = render(ps)
        to_master(im).save(out / f"{nm}_rest_master.png")
        to_game(im).save(out / f"{nm}_rest_1x.png")
    print("ok")
