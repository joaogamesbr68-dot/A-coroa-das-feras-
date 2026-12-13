"""AP01 V4.0 — cabeça 3/4 extraída do pipeline da V3.1 (mesma estilização, mesmas linhas internas).

Roda art/src/ap01_v3/compose_v31.py sem alterá-lo (runpy, saída em pasta temporária) e refaz o pós-processo
de tinta só na camada da cabeça. Sai em bordas duras (sem contorno externo nem antisserrilhado): o contorno
de cada parte e o contorno da silhueta são aplicados no quadro final (art/src/ap01_v4/rig.py).
Saída: art/specs/AP01_V4/master/parts/head_34.png (escala nativa da V3.1 full) + head_34.json (âncora do pescoço).
Uso:  .venv-art/bin/python art/src/ap01_v4/v31_head.py
"""
import json
import runpy
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from skimage.morphology import remove_small_objects, skeletonize

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "art/specs/AP01_V4/master/parts"


def run_v31():
    argv = sys.argv[:]
    with tempfile.TemporaryDirectory() as td:
        sys.argv = ["compose_v31.py", td]
        try:
            g = runpy.run_path(str(ROOT / "art/src/ap01_v3/compose_v31.py"), run_name="__v31__")
        finally:
            sys.argv = argv
    return g


def head_layer(g):
    ch, ih = g["ch"], g["ih"]
    IN_R, OUT_R, INK = g["IN_R"], g["OUT_R"], g["INK"]
    mk = (ch[..., 3] > 127).astype(np.uint8)
    comp = g["snap"](ch[..., :3].copy(), mk)
    inkm = (ih > 100) & (mk > 0)
    sk = remove_small_objects(skeletonize(inkm), max_size=60, connectivity=2)
    inkw = cv2.dilate(sk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R, IN_R)))
    solid = cv2.morphologyEx(inkm.astype(np.uint8), cv2.MORPH_OPEN,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (IN_R + 6, IN_R + 6)))
    NECK, NECK_C, KH = g["NECK"], g["NECK_C"], g["KH"]
    ex0, ey0 = NECK_C + (np.array([480, 300]) - NECK) * KH
    ex1, ey1 = NECK_C + (np.array([700, 420]) - NECK) * KH
    eyeb = np.zeros_like(solid); eyeb[int(ey0):int(ey1), int(ex0):int(ex1)] = 1
    hairdark = (solid > 0) & (eyeb == 0)
    solid = solid * eyeb
    inkw[cv2.erode(hairdark.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0
    inkall = ((inkw > 0) | (solid > 0)) & (mk > 0)
    out = comp.copy()
    out[hairdark & ~(inkw > 0)] = (92, 52, 40)
    out[inkall] = INK
    # pixels da gola (verde) que entraram no recorte da cabeça saem
    green = (np.abs(out.astype(int) - (91, 116, 87)).sum(2) < 60) | (np.abs(out.astype(int) - (64, 74, 64)).sum(2) < 40)
    mk = mk & ~green
    mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    # contorno do recorte do pescoço não é desenhado (fica sob a gola): registrado como linha de corte
    ys = np.nonzero(mk.any(1))[0]; ycut = int(ys.max())
    rgba = np.dstack([out, mk * 255])
    im = Image.fromarray(rgba, "RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    neck = (float(NECK_C[0] - bb[0]), float(NECK_C[1] - bb[1]))
    eyes = {"cut_y": ycut - bb[1], "box": [float(ex0 - bb[0]), float(ey0 - bb[1]), float(ex1 - bb[0]), float(ey1 - bb[1])]}
    return im, neck, eyes, bb


if __name__ == "__main__":
    g = run_v31()
    im, neck, eyes, bb = head_layer(g)
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / "head_34.png")
    # deslocamento entre a tela da V3.1 (CW×CH) e o recorte final hero_v31_full.png, para alinhar o corpo
    full = Image.fromarray(np.dstack([g["comp"], np.zeros(g["comp"].shape[:2], np.uint8)]))
    alpha = np.maximum.reduce([g["cc"][..., 3], g["cl"][..., 3], g["ct"][..., 3], g["ch"][..., 3]])
    ring = cv2.dilate((alpha > 127).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g["OUT_R"], g["OUT_R"])))
    ys, xs = np.nonzero(ring)
    full_off = (int(xs.min()), int(ys.min()))
    meta = {"size": im.size, "neck": neck, "eyes": eyes, "canvas_bbox": bb,
            "v31_full_offset": full_off,
            "neck_in_v31_full": (neck[0] + bb[0] - full_off[0], neck[1] + bb[1] - full_off[1])}
    (OUT / "head_34.json").write_text(json.dumps(meta, indent=1))
    print(meta)
