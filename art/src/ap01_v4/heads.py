"""AP01 V4.0 — cabeças do protagonista por direção, todas derivadas da cabeça 3/4 da V3.1.

  head_34        3/4 (direita; a esquerda é o espelho) — a própria V3.1
  head_34_blink  olhos fechados (piscada do idle)
  head_34_hurt   olhos apertados (dano)
  head_front     frente (para baixo): metade próxima da V3.1 espelhada, região do cabelo de trás comprimida,
                 olhos redesenhados no mesmo traço (branco + aro + pupila), queixo arredondado
  head_front_blink / head_front_hurt
  head_back      costas (para cima): mesma silhueta da frente, rosto coberto pelo cabelo, nuca e pescoço

Não há rotação de imagem: frente e costas são reconstruídas (espelho de metade + repintura).
Entrada: art/specs/AP01_V4/master/parts/head_34.png (gerada por v31_head.py)
Uso:  .venv-art/bin/python art/src/ap01_v4/heads.py
"""
import json
import math
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PARTS = ROOT / "art/specs/AP01_V4/master/parts"

INK = (36, 28, 34)
SKIN = (248, 171, 111)
HAIR = (120, 69, 55)
HAIR_D = (92, 52, 40)
EYE_W = (244, 238, 228)
LINE = 11.0                      # largura das linhas internas (IN_R da V3.1)


def load(name):
    im = np.array(Image.open(PARTS / name).convert("RGBA"))
    return im[..., :3].copy(), im[..., 3] > 127


def save(name, rgb, mk, meta):
    Image.fromarray(np.dstack([rgb, mk.astype(np.uint8) * 255]), "RGBA").save(PARTS / f"{name}.png")
    (PARTS / f"{name}.json").write_text(json.dumps(meta, indent=1))


def near(rgb, col, tol=30):
    return np.abs(rgb.astype(np.int32) - np.asarray(col)).sum(2) < tol


def draw(shape, fn):
    """Desenha com cairo (sem antisserrilhado: cores exatas da paleta) e devolve RGB + máscara."""
    h, w = shape
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    cr = cairo.Context(surf)
    cr.set_antialias(cairo.ANTIALIAS_NONE)
    fn(cr)
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(h, surf.get_stride() // 4, 4)[:, :w]
    return a[..., [2, 1, 0]].copy(), a[..., 3] > 127


def over(rgb, mk, layer):
    lrgb, lmk = layer
    rgb[lmk] = lrgb[lmk]
    return rgb, mk | lmk


def col(cr, c):
    cr.set_source_rgb(*(v / 255 for v in c))


def ellipse(cr, cx, cy, rx, ry, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


# ---------------------------------------------------------------- olhos (mesmo traço da V3.1)
def eye(cr, cx, cy, rx, ry, look=(0.0, 0.0), rot=0.0):
    col(cr, INK); ellipse(cr, cx, cy, rx + LINE * 0.8, ry + LINE * 0.8, rot); cr.fill()
    col(cr, EYE_W); ellipse(cr, cx, cy, rx, ry, rot); cr.fill()
    col(cr, INK); ellipse(cr, cx + look[0] * rx, cy + look[1] * ry, rx * 0.78, ry * 0.9, rot); cr.fill()


def closed_eye(cr, cx, cy, rx, curve=1.0):
    col(cr, INK); cr.set_line_width(LINE * 1.05); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(cx - rx, cy); cr.curve_to(cx - rx * 0.4, cy + 12 * curve, cx + rx * 0.4, cy + 12 * curve, cx + rx, cy)
    cr.stroke()


def squeezed_eye(cr, cx, cy, rx, side):
    """olho apertado de dor: '>' ou '<'."""
    col(cr, INK); cr.set_line_width(LINE * 1.1); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    s = 1 if side > 0 else -1
    cr.move_to(cx - s * rx, cy - rx * 0.75); cr.line_to(cx + s * rx * 0.7, cy); cr.line_to(cx - s * rx, cy + rx * 0.75)
    cr.stroke()


# ---------------------------------------------------------------- 3/4
# geometria medida em head_34.png (olho próximo: branco 215–250 × 189–244 com pupila à direita; olho distante 318–356)
NEAR = (240.0, 220.0, 34.0, 38.0)    # cx, cy, rx, ry da área do olho próximo (branco + pupila + aro)
FAR = (338.0, 230.0, 24.0, 42.0)


def clear_eyes_34(rgb, mk):
    hair = near(rgb, HAIR, 40) | near(rgb, HAIR_D, 40)
    yy, xx = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
    reg = np.zeros(mk.shape, bool)
    for cx, cy, rx, ry in (NEAR, FAR):
        reg |= ((xx - cx) / (rx + 6)) ** 2 + ((yy - cy) / (ry + 6)) ** 2 <= 1
    reg &= (yy > 196) & mk & ~cv2.dilate(hair.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    out = rgb.copy(); out[reg] = SKIN
    return out


def head_34_variants():
    rgb, mk = load("head_34.png")
    meta = json.loads((PARTS / "head_34.json").read_text())
    base = clear_eyes_34(rgb, mk)
    r, m = over(base.copy(), mk.copy(), draw(mk.shape, lambda cr: (closed_eye(cr, 244, 236, 30), closed_eye(cr, 340, 244, 18))))
    save("head_34_blink", r, m & mk | m, meta)
    r, m = over(base.copy(), mk.copy(), draw(mk.shape, lambda cr: (squeezed_eye(cr, 242, 228, 24, +1), squeezed_eye(cr, 343, 236, 16, -1))))
    save("head_34_hurt", r, m, meta)


# ---------------------------------------------------------------- frente
XC, D, K = 290.0, 120.0, 0.5         # eixo do espelho na metade próxima; faixa do rosto sem compressão; compressão do cabelo de trás


def mirrored(rgb, mk):
    h = rgb.shape[0]
    fmax = D + (XC - D) * K
    Wn = int(2 * fmax) + 24
    cx = Wn / 2
    d_out = np.abs(np.arange(Wn) - cx).astype(np.float32)
    d_src = np.where(d_out <= D, d_out, D + (d_out - D) / K)
    mapx = np.tile((XC - d_src)[None, :], (h, 1)).astype(np.float32)
    mapy = np.tile(np.arange(h, dtype=np.float32)[:, None], (1, Wn))
    r = cv2.remap(rgb, mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    m = cv2.remap(mk.astype(np.uint8), mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 0
    return r, m, cx


def hair_layer():
    """Cabelo da frente/costas: metade próxima da V3.1 espelhada; só pixels de cabelo e as linhas que os contornam."""
    rgb, mk = load("head_34.png")
    meta = json.loads((PARTS / "head_34.json").read_text())
    r, m, cx = mirrored(rgb, mk)
    h, w = m.shape
    yy, xx = np.mgrid[:h, :w]
    hair = (near(r, HAIR, 40) | near(r, HAIR_D, 40) | near(r, (173, 101, 63), 40)) & m
    ink = near(r, INK, 30) & m & cv2.dilate(hair.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool)
    ink &= ~((np.abs(xx - cx) < FACE_HW - 6) & (yy > FRINGE_Y))       # restos do olho/sobrancelha 3/4 sob a franja
    hm = (hair | ink)
    hm &= ~((yy < 50) & (xx < cx - 4))                                 # topete: só a mecha da direita (sem laço simétrico)
    # mechas laterais terminam na altura da orelha, em pontas (não em corte reto)
    dx = np.abs(xx - cx)
    tips = SIDE_Y - np.clip(dx - 96, 0, None) * 0.35 + 16 * np.abs(((dx / 30.0) % 2) - 1)
    hm &= ~(yy > tips)
    # fragmentos de linha soltos (restos do olho 3/4) saem
    n, lab, st, _ = cv2.connectedComponentsWithStats((ink & hm).astype(np.uint8), connectivity=8)
    small = np.isin(lab, [i for i in range(1, n) if st[i, 4] < 160])
    hm &= ~small
    hm = cv2.morphologyEx(hm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    return r, hm, cx, meta


FACE_HW, FRINGE_Y, CHIN_Y, SIDE_Y = 104.0, 172.0, 336.0, 268
EAR_DX, EAR_Y = 118.0, 262.0


def face_path(cr, cx, close_top=True):
    """Rosto da frente: têmporas sob a franja, bochechas cheias, queixo macio (sem cantos)."""
    cr.move_to(cx - FACE_HW + 14, 110)
    cr.curve_to(cx - FACE_HW - 2, 176, cx - FACE_HW - 6, 214, cx - FACE_HW - 4, 250)
    cr.curve_to(cx - FACE_HW, 304, cx - 64, CHIN_Y, cx, CHIN_Y)
    cr.curve_to(cx + 64, CHIN_Y, cx + FACE_HW, 304, cx + FACE_HW + 4, 250)
    cr.curve_to(cx + FACE_HW + 6, 214, cx + FACE_HW + 2, 176, cx + FACE_HW - 14, 110)
    if close_top:
        cr.close_path()


def ears(cr, cx):
    for s in (-1, 1):
        col(cr, INK); ellipse(cr, cx + s * EAR_DX, EAR_Y, 21 + LINE / 2, 29 + LINE / 2); cr.fill()
        col(cr, SKIN); ellipse(cr, cx + s * EAR_DX, EAR_Y, 21 - LINE / 2, 29 - LINE / 2); cr.fill()
        col(cr, (220, 145, 80)); ellipse(cr, cx + s * (EAR_DX + 2), EAR_Y + 2, 6, 12); cr.fill()


def neck(cr, cx, y0, h, shade=False):
    col(cr, INK); cr.rectangle(cx - 40 - LINE / 2, y0, 80 + LINE, h - y0); cr.fill()
    col(cr, SKIN); cr.rectangle(cx - 40 + LINE / 2, y0, 80 - LINE, h - y0); cr.fill()
    if shade:
        col(cr, (220, 140, 92)); cr.rectangle(cx - 40 + LINE / 2, y0, 80 - LINE, 18); cr.fill()


EYE_DX, EYE_Y, EYE_RX, EYE_RY = 58.0, 226.0, 22.0, 31.0


def head_front_variants():
    r, hm, cx, meta = hair_layer()
    h, w = hm.shape
    yy, xx = np.mgrid[:h, :w]
    fringe = hm & (yy < FRINGE_Y + 30) & (np.abs(xx - cx) < FACE_HW + 30)
    eyes = {
        "head_front": lambda cr: [eye(cr, cx + s * EYE_DX, EYE_Y, EYE_RX, EYE_RY, look=(-s * 0.24, 0.08)) for s in (-1, 1)],
        "head_front_blink": lambda cr: [closed_eye(cr, cx + s * EYE_DX, EYE_Y + 14, EYE_RX + 3) for s in (-1, 1)],
        "head_front_hurt": lambda cr: [squeezed_eye(cr, cx + s * EYE_DX, EYE_Y + 6, 19, -s) for s in (-1, 1)],
    }
    nm = dict(meta); nm["neck"] = (cx, meta["neck"][1]); nm["eyes"] = {"cut_y": meta["eyes"]["cut_y"]}
    for name, fn in eyes.items():
        def face(cr, fn=fn):
            neck(cr, cx, 290, h)
            ears(cr, cx)
            face_path(cr, cx); col(cr, SKIN); cr.fill()
            face_path(cr, cx, close_top=False)                # contorno só nas laterais e no queixo
            col(cr, INK); cr.set_line_width(LINE); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            fn(cr)
        out = np.zeros((h, w, 3), np.uint8); m = np.zeros((h, w), bool)
        out[hm] = r[hm]; m |= hm                       # cabelo atrás (mechas laterais)
        out, m = over(out, m, draw((h, w), face))      # orelhas, rosto, olhos
        out[fringe] = r[fringe]; m |= fringe           # franja por cima
        save(name, out, m, nm)


def head_back():
    r, hm, cx, meta = hair_layer()
    h, w = hm.shape
    yy, xx = np.mgrid[:h, :w]
    top = hm & (yy < 120)
    def back(cr):
        neck(cr, cx, 300, h, shade=True)
        ears(cr, cx)
        nape = [(-108, 290), (-88, 318), (-66, 302), (-42, 330), (-14, 312), (14, 336), (42, 314), (66, 328), (88, 302), (108, 290)]
        def mass():
            cr.move_to(cx - FACE_HW - 6, 250)
            cr.curve_to(cx - FACE_HW - 14, 170, cx - 90, 70, cx, 66)
            cr.curve_to(cx + 90, 70, cx + FACE_HW + 14, 170, cx + FACE_HW + 6, 250)
            for px, py in reversed(nape):
                cr.line_to(cx + px, py)
            cr.close_path()
        col(cr, HAIR); mass(); cr.fill()
        # sombra da nuca
        col(cr, HAIR_D)
        cr.move_to(cx - FACE_HW - 4, 256)
        for px, py in nape:
            cr.line_to(cx + px, py)
        cr.line_to(cx + FACE_HW + 4, 256)
        cr.curve_to(cx + 50, 280, cx - 50, 280, cx - FACE_HW - 4, 256); cr.fill()
        # contorno só na nuca e nas laterais baixas (o alto fica com o contorno das pontas)
        col(cr, INK); cr.set_line_width(LINE); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(cx - FACE_HW - 8, 220); cr.line_to(cx - FACE_HW - 6, 250)
        for px, py in nape:
            cr.line_to(cx + px, py)
        cr.line_to(cx + FACE_HW + 6, 250); cr.line_to(cx + FACE_HW + 8, 220); cr.stroke()
        # mechas curtas em volta do redemoinho, no sentido do caimento
        crx, cry = cx + 16, 126
        for (x0, y0, x1, y1, x2, y2) in ((-18, 150, -44, 178, -70, 214), (8, 160, 4, 200, -6, 246),
                                         (40, 146, 62, 176, 76, 214), (-62, 120, -88, 140, -100, 170),
                                         (-40, 222, -52, 250, -58, 276), (44, 236, 52, 258, 50, 282)):
            cr.move_to(cx + x0, y0); cr.curve_to(cx + (x0 + x1) / 2, (y0 + y1) / 2, cx + x1, y1, cx + x2, y2); cr.stroke()
        cr.arc(crx, cry, 13, math.radians(160), math.radians(430)); cr.stroke()
    out = np.zeros((h, w, 3), np.uint8); m = np.zeros((h, w), bool)
    out[hm] = r[hm]; m |= hm
    out, m = over(out, m, draw((h, w), back))
    out[top] = r[top]; m |= top                       # pontas do topo (contorno original) por cima
    nm = dict(meta); nm["neck"] = (cx, meta["neck"][1]); nm["eyes"] = {"cut_y": meta["eyes"]["cut_y"]}
    save("head_back", out, m, nm)


if __name__ == "__main__":
    head_34_variants()
    head_front_variants()
    head_back()
    print("ok", sorted(p.name for p in PARTS.glob("head_*.png")))
