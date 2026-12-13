"""Gera a máscara de recorte da CA01 (art/specs/AP01_V3/ca01_alpha.png) com segmentação local (rembg, modelo isnet-anime).
Só separa a figura do fundo da CA01; não gera imagem. A máscara já está versionada: rode só para refazê-la.
    .venv-art/bin/python art/src/ap01_v3/segment.py
"""
from pathlib import Path
from PIL import Image
from rembg import remove, new_session

ROOT = Path(__file__).resolve().parents[3]
im = Image.open(ROOT / "references/CA/CA01.png").convert("RGB")
cut = remove(im, session=new_session("isnet-anime"))
cut.getchannel("A").save(ROOT / "art/specs/AP01_V3/ca01_alpha.png", optimize=True)
print(cut.size)
