"""TESTE01 — processa as imagens geradas pelo proprietário (caminho B) para a escala do jogo.

Entradas: art/generated/teste01/originais/*.jpg (como recebidas, sem retoque).
Saídas:   art/generated/teste01/recortes/  (figuras sem fundo, resolução original)
          game/assets/teste01/             (o que a engine usa: texturas de chão, objetos e atlas do herói)

Passos: chave do fundo magenta com desmistura da borda, separação das figuras por componentes conexos,
mesma escala para todos os quadros de uma folha (herói com 120 px de altura a 1920×1080), pivô no pé,
texturas de chão emendadas sem costura (offset de meia textura + mistura da junta) e reduzidas.
Uso: .venv-art/bin/python art/src/teste01/process.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "art/generated/teste01/originais"
CUT = ROOT / "art/generated/teste01/recortes"
ENG = ROOT / "game/assets/teste01"
MAG = np.array([253.0, 3.0, 251.0])
HERO_H = 120.0            # altura do herói em pé na escala do jogo
CELL = (208, 176)         # célula do atlas (igual à V4.0)
PIV = (104, 156)          # pivô (chão) na célula


def key_magenta(path: Path) -> np.ndarray:
    """RGBA float: fundo magenta → transparente; borda desmisturada (sem halo rosa)."""
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    d = np.sqrt(((rgb - MAG) ** 2).sum(-1))
    bg = d < 110.0
    # faixa de borda: até 3 px de distância do fundo
    near = ndimage.binary_dilation(bg, iterations=3) & ~bg
    a = np.where(bg, 0.0, 1.0)
    a_edge = np.clip((d - 110.0) / (230.0 - 110.0), 0.0, 1.0)
    a = np.where(near, np.maximum(a_edge, 0.0), a)
    a = np.where(bg, 0.0, a)
    # desmistura: P = a·F + (1-a)·M  →  F = (P - (1-a)·M) / a
    with np.errstate(divide="ignore", invalid="ignore"):
        f = (rgb - (1.0 - a[..., None]) * MAG) / np.maximum(a[..., None], 1e-3)
    f = np.where(near[..., None], np.clip(f, 0, 255), rgb)
    return np.dstack([f, a * 255.0])


def figures(rgba: np.ndarray, min_area=2500, merge=10):
    """caixas das figuras (componentes conexos do alfa, juntando pedaços a menos de `merge` px)."""
    m = rgba[..., 3] > 0
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=merge))
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        ys, xs = sl
        sub = m[ys, xs] & (lab[ys, xs] == i)
        if sub.sum() < min_area:
            continue
        yy, xx = np.nonzero(sub)
        boxes.append((xs.start + xx.min(), ys.start + yy.min(), xs.start + xx.max() + 1, ys.start + yy.max() + 1, i))
    return boxes, lab


def crop_fig(rgba, lab, b):
    """recorta só a figura b (o alfa dos vizinhos que invadem a caixa é zerado)."""
    x0, y0, x1, y1, i = b
    c = rgba[y0:y1, x0:x1].copy()
    c[..., 3] *= (lab[y0:y1, x0:x1] == i)
    return c


def to_img(a: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def resize_rgba(im: Image.Image, size) -> Image.Image:
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def head_center_x(alpha: np.ndarray) -> float:
    """centro horizontal da cabeça (40% de cima da figura): pivô estável, não oscila com pernas e espada."""
    ys = np.nonzero(alpha.any(axis=1))[0]
    top, bot = ys.min(), ys.max()
    band = alpha[top: top + int((bot - top) * 0.4)]
    xs = np.nonzero(band.any(axis=0))[0]
    return (xs.min() + xs.max()) / 2.0


def hero_sheet(name: str, scale: float):
    rgba = key_magenta(SRC / f"{name}.jpg")
    boxes, lab = figures(rgba)
    boxes.sort(key=lambda b: b[0])
    out = []
    for i, b in enumerate(boxes):
        crop = crop_fig(rgba, lab, b)
        to_img(crop).save(CUT / f"{name}_{i}.png")
        im = to_img(crop)
        w, h = im.size
        g = resize_rgba(im, (max(1, round(w * scale)), max(1, round(h * scale))))
        cx = head_center_x(np.asarray(g)[..., 3] > 60)
        cell = Image.new("RGBA", CELL, (0, 0, 0, 0))
        cell.alpha_composite(g, (int(round(PIV[0] - cx)), PIV[1] - g.size[1]))
        out.append(cell)
    return out, boxes


def seamless(path: Path, out_px: int) -> Image.Image:
    """textura de chão: confere a emenda; se houver costura, desloca meia textura e mistura a junta."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    h, w, _ = a.shape
    seam = (np.abs(a[:, 0] - a[:, -1]).mean() + np.abs(a[0] - a[-1]).mean()) / 2.0
    inner = (np.abs(a[:, w // 2] - a[:, w // 2 + 1]).mean() + np.abs(a[h // 2] - a[h // 2 + 1]).mean()) / 2.0
    info = {"costura_media": round(float(seam), 1), "vizinhos_internos": round(float(inner), 1)}
    if seam > 6.0 and seam > inner * 2.5:
        # mistura cruzada: a imagem e sua versão deslocada de meia textura, com peso que zera nas bordas
        s = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
        yy, xx = np.mgrid[0:h, 0:w]
        wy = 1.0 - np.abs((yy + 0.5) / h * 2 - 1)
        wx = 1.0 - np.abs((xx + 0.5) / w * 2 - 1)
        k = np.clip(np.minimum(wy, wx) * 4.0, 0.0, 1.0)[..., None]
        a = a * k + s * (1 - k)
        info["corrigida"] = True
    im = Image.fromarray(a.astype(np.uint8), "RGB").resize((out_px, out_px), Image.LANCZOS)
    return im, info


def main():
    CUT.mkdir(parents=True, exist_ok=True)
    ENG.mkdir(parents=True, exist_ok=True)
    report = {}

    # ---- herói: escala única por folha, altura em pé = 120 px
    views_rgba = key_magenta(SRC / "heroi_4_vistas.jpg")
    vb = sorted(figures(views_rgba)[0], key=lambda b: b[0])
    sv = HERO_H / float(np.median([b[3] - b[1] for b in vb]))
    run_rgba = key_magenta(SRC / "heroi_corrida_lado.jpg")
    rb = sorted(figures(run_rgba)[0], key=lambda b: b[0])
    # a corrida é mais baixa que a pose em pé (joelhos dobrados): 95% da altura, mesma escala nos 6 quadros
    sr = HERO_H * 0.95 / float(np.median([b[3] - b[1] for b in rb]))
    views, _ = hero_sheet("heroi_4_vistas", sv)
    runs, _ = hero_sheet("heroi_corrida_lado", sr)
    report["heroi"] = {"escala_vistas": round(sv, 4), "escala_corrida": round(sr, 4),
                       "figuras_vistas": len(views), "quadros_corrida": len(runs),
                       "alturas_vistas_px": [round((b[3] - b[1]) * sv) for b in vb],
                       "alturas_corrida_px": [round((b[3] - b[1]) * sr) for b in rb]}
    front, back, side = views[0], views[1], views[2]
    # atlas com as mesmas chaves do V4.0; o que não foi gerado usa a pose parada da vista (registrado como faltante)
    rows = {
        "idle_side": [side], "idle_front": [front], "idle_back": [back],
        "run_side": runs, "run_front": [front], "run_back": [back],
    }
    meta = {"cell": list(CELL), "pivot": list(PIV), "run_cycle_px": 72.0, "teste01": True,
            "faltantes": ["run_front", "run_back", "attack*", "hurt*", "dodge*", "cast*", "dead_side"], "anims": {}}
    order = list(rows.items())
    ticks_of = {"attack1": [5, 5, 12], "attack2": [6, 5, 14], "hurt": [14], "dodge": [24], "cast": [18]}
    for st, t in ticks_of.items():
        for v, im in (("side", side), ("front", front), ("back", back)):
            order.append((f"{st}_{v}", [im] * len(t)))
            meta["anims"][f"{st}_{v}"] = {"ticks": t}
    order.append(("dead_side", [side]))
    meta["anims"]["dead_side"] = {"ticks": [90]}
    cols = max(len(fr) for _, fr in order)
    atlas = Image.new("RGBA", (CELL[0] * cols, CELL[1] * len(order)), (0, 0, 0, 0))
    for r, (k, fr) in enumerate(order):
        for c, im in enumerate(fr):
            atlas.paste(im, (c * CELL[0], r * CELL[1]))
        e = meta["anims"].setdefault(k, {})
        e["row"] = r
        e["frames"] = len(fr)
        e.setdefault("ticks", [8] * len(fr))
    atlas.save(ENG / "hero_teste01.png", optimize=True)
    (ENG / "hero_teste01.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))

    # ---- chão: grama e terra (256 px por textura = 4×4 células de 64)
    for nm in ("grama", "terra"):
        im, info = seamless(SRC / f"{nm}.jpg", 256)
        im.save(ENG / f"{nm}.png", optimize=True)
        report[nm] = info

    # ---- objetos do bosque: árvore, arbusto, pedra grande, pedra pequena, flores (ordem de leitura)
    rgba = key_magenta(SRC / "objetos_bosque.jpg")
    boxes, lab = figures(rgba)
    boxes.sort(key=lambda b: (0 if b[1] < rgba.shape[0] * 0.55 else 1, b[0]))
    names = ["arvore", "arbusto", "pedra_grande", "pedra_pequena", "flores"]
    scale = {"arvore": 0.46, "arbusto": 0.36, "pedra_grande": 0.30, "pedra_pequena": 0.30, "flores": 0.26}
    report["objetos"] = {}
    for nm, b in zip(names, boxes):
        im = to_img(crop_fig(rgba, lab, b))
        im.save(CUT / f"{nm}.png")
        s = scale[nm]
        g = resize_rgba(im, (round(im.size[0] * s), round(im.size[1] * s)))
        g.save(ENG / f"{nm}.png", optimize=True)
        report["objetos"][nm] = list(g.size)
    (ENG / "processamento.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
