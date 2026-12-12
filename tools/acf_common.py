"""Utilidades compartilhadas pelas CLIs ACF (níveis, PRNG, I/O determinístico).

O PRNG xorshift32 aqui é espelhado bit a bit em game/systems/rng.gd para paridade
Python <-> Godot (dungeon_forge e replays).
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOOLS_VERSION = "1.0.0"

SOLID_CHARS = {"#", "T", "R", "W", "H"}  # parede, mata/árvores, rocha, muro, casa
WATER_CHARS = {"~"}
DIRS = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


def read_json(p: Path | str) -> Any:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write_json(p: Path | str, data: Any) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def stable_hash(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def env_info() -> dict:
    return {"tools_version": TOOLS_VERSION, "python": platform.python_version(), "platform": sys.platform}


def rel(p: Path | str) -> str:
    p = Path(p).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


class XorShift32:
    """PRNG determinístico (Marsaglia xorshift32). Espelhado em game/systems/rng.gd."""

    def __init__(self, seed: int):
        s = (int(seed) * 2654435761 + 0x9E3779B9) & 0xFFFFFFFF
        self.state = s if s != 0 else 0x6D2B79F5

    def next_u32(self) -> int:
        x = self.state
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        self.state = x & 0xFFFFFFFF
        return self.state

    def randi(self, n: int) -> int:
        if n <= 0:
            raise ValueError("n must be > 0")
        return self.next_u32() % n

    def shuffle(self, items: list) -> list:
        # Fisher-Yates determinístico (mesma ordem de chamadas no GDScript)
        for i in range(len(items) - 1, 0, -1):
            j = self.randi(i + 1)
            items[i], items[j] = items[j], items[i]
        return items


class Level:
    """Leitura de .lvl.json (schema J5) com acesso por célula."""

    def __init__(self, data: dict, path: str = "<mem>"):
        self.data = data
        self.path = path
        self.id = data["id"]
        self.w = data["size_tiles"]["w"]
        self.h = data["size_tiles"]["h"]
        self.grid = data["grid"]
        self.entities = data["entities"]
        self.by_id = {e["id"]: e for e in self.entities}
        legend = data.get("legend", {})
        self.solid_chars = set(SOLID_CHARS) | {k for k, v in legend.items() if v in ("solid", "wall", "tree", "rock", "house")}
        self.water_chars = set(WATER_CHARS) | {k for k, v in legend.items() if v == "water"}

    @classmethod
    def load(cls, path: Path | str) -> "Level":
        return cls(read_json(path), rel(path))

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def ch(self, x: int, y: int) -> str:
        return self.grid[y][x]

    def static_solid(self, x: int, y: int) -> bool:
        if not self.in_bounds(x, y):
            return True
        return self.ch(x, y) in self.solid_chars

    def is_water(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.ch(x, y) in self.water_chars

    def ents(self, *types: str) -> list[dict]:
        return [e for e in self.entities if e["type"] in types]


# ------------------------------------------------------------------ guarda perceptual de referências
# Detecta concept art / referência em runtime mesmo re-encodada, convertida (RGB->RGBA), redimensionada
# em qualquer das 8 simetrias, recortada (90/75/50%) ou colada numa janela de 1/2 ou 1/3 do candidato:
# dHash 16x16 (256 bits) sobre luminância composta em fundo neutro (G1c). Limite conhecido: recortes menores que
# 50% da referência, colagem em janela fora da grade 1/2–1/3 e alterações de cor/estilo (auditoria humana G5).
REF_IMAGE_DIRS = ("references/CA", "references/BRV01")
DHASH_MAX_DIST = 40  # de 256 bits; re-encode/resize ficam < 10, imagens distintas > 90 (ver testes)


def dhash(img, size: int = 16) -> int:
    from PIL import Image
    im = img
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        im = bg
    g = im.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = g.tobytes()
    bits = 0
    for y in range(size):
        row = px[y * (size + 1):(y + 1) * (size + 1)]
        for x in range(size):
            bits = (bits << 1) | (1 if row[x] > row[x + 1] else 0)
    return bits


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


_REF_CACHE: list | None = None

# G1c (D8/D9): a guarda cobre as 8 simetrias do quadrado (espelhos H/V, rotações 90/180/270 e transposições),
# recortes da referência (centro 90% e 75%; janelas de 50% numa grade 3x3) e, no candidato, janelas de 1/2 e
# 1/3 (referência colada dentro de atlas sem sidecar). Janelas quase uniformes (desvio de luminância < MIN_STD)
# não entram: dois planos chapados teriam dHash parecido sem serem cópia.
MIN_STD = 8.0
_DIHEDRAL = ("identidade", "espelho H", "espelho V", "rot90", "rot180", "rot270", "transposta", "transversa")


def _dihedral(im):
    from PIL import Image
    T = Image.Transpose
    ops = (None, T.FLIP_LEFT_RIGHT, T.FLIP_TOP_BOTTOM, T.ROTATE_90, T.ROTATE_180, T.ROTATE_270, T.TRANSPOSE, T.TRANSVERSE)
    for name, op in zip(_DIHEDRAL, ops):
        yield name, (im if op is None else im.transpose(op))


def _windows(w: int, h: int, ref: bool) -> list[tuple[str, tuple[int, int, int, int]]]:
    out = [("inteira", (0, 0, w, h))]
    if ref:
        for f in (0.9, 0.75):
            cw, ch = int(w * f), int(h * f)
            x, y = (w - cw) // 2, (h - ch) // 2
            out.append((f"centro {int(f * 100)}%", (x, y, x + cw, y + ch)))
        cw, ch = w // 2, h // 2
        for i in range(3):
            for j in range(3):
                x, y = i * (w - cw) // 2, j * (h - ch) // 2
                out.append((f"janela 50% ({i},{j})", (x, y, x + cw, y + ch)))
    elif w >= 96 and h >= 96:
        for k in (2, 3):
            cw, ch = w // k, h // k
            steps = 2 * k - 1  # passo de meia janela
            for i in range(steps):
                for j in range(steps):
                    x, y = i * (w - cw) // max(1, steps - 1), j * (h - ch) // max(1, steps - 1)
                    out.append((f"janela 1/{k} ({i},{j})", (x, y, x + cw, y + ch)))
    return out


def _lum_std(im) -> float:
    from PIL import ImageStat
    from PIL import Image
    g = im
    if g.mode in ("RGBA", "LA", "P"):
        g = g.convert("RGBA")
        bg = Image.new("RGBA", g.size, (128, 128, 128, 255))
        bg.alpha_composite(g)
        g = bg
    return ImageStat.Stat(g.convert("L").resize((64, 64))).stddev[0]


def reference_fingerprints() -> list[tuple[str, int]]:
    """(rótulo, dhash) de toda imagem em references/CA e references/BRV01: 8 simetrias x recortes."""
    global _REF_CACHE
    if _REF_CACHE is not None:
        return _REF_CACHE
    from PIL import Image
    out = []
    for d in REF_IMAGE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                with Image.open(p) as im0:
                    im0.load()
                    im0 = im0.convert("RGBA")
                    if max(im0.size) > 1024:  # os hashes usam 17x16: reduzir antes acelera sem mudar o resultado útil
                        im0.thumbnail((1024, 1024), Image.LANCZOS)
                    for wname, (x0, y0, x1, y1) in _windows(im0.width, im0.height, ref=True):
                        crop = im0.crop((x0, y0, x1, y1))
                        if _lum_std(crop) < MIN_STD:
                            continue
                        for tname, tim in _dihedral(crop):
                            out.append((f"{rel(p)} [{tname}, {wname}]", dhash(tim)))
    _REF_CACHE = out
    return out


def reference_match(img) -> tuple[str, int] | None:
    """Retorna (referência, distância) se a imagem — ou uma janela dela — for perceptualmente uma referência."""
    best = None
    refs = reference_fingerprints()
    im = img.convert("RGBA") if img.mode not in ("RGBA", "RGB", "L") else img
    for wname, box in _windows(im.width, im.height, ref=False):
        crop = im if wname == "inteira" else im.crop(box)
        if wname != "inteira" and _lum_std(crop) < MIN_STD:
            continue
        h = dhash(crop)
        for name, rh in refs:
            dist = hamming(h, rh)
            if dist <= DHASH_MAX_DIST and (best is None or dist < best[1]):
                best = (name + ("" if wname == "inteira" else f" <- candidato {wname}"), dist)
    return best


def godot_bin() -> str | None:
    """Executável Godot: $GODOT (caminho ou nome) ou `godot` no PATH. Ver docs/pcm/AMBIENTE.md."""
    import os
    import shutil
    g = os.environ.get("GODOT", "").strip()
    if g:
        return shutil.which(g) or (g if Path(g).is_file() else None)
    return shutil.which("godot")
