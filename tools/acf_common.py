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
# ou espelhada: dHash 16x16 (256 bits) sobre luminância composta em fundo neutro. Recortes parciais
# dentro de imagens maiores NÃO são cobertos aqui (atlas: cada quadro é checado; arte: auditoria G5).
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


def reference_fingerprints() -> list[tuple[str, int]]:
    """(caminho, dhash) de toda imagem em references/CA e references/BRV01 (+ espelhadas)."""
    global _REF_CACHE
    if _REF_CACHE is not None:
        return _REF_CACHE
    from PIL import Image, ImageOps
    out = []
    for d in REF_IMAGE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                with Image.open(p) as im:
                    im.load()
                    out.append((rel(p), dhash(im)))
                    out.append((rel(p) + " (espelhada)", dhash(ImageOps.mirror(im.convert("RGBA")))))
    _REF_CACHE = out
    return out


def reference_match(img) -> tuple[str, int] | None:
    """Retorna (referência, distância) se a imagem for perceptualmente uma referência."""
    h = dhash(img)
    best = None
    for name, rh in reference_fingerprints():
        dist = hamming(h, rh)
        if dist <= DHASH_MAX_DIST and (best is None or dist < best[1]):
            best = (name, dist)
    return best


def godot_bin() -> str | None:
    """Executável Godot: $GODOT (caminho ou nome) ou `godot` no PATH. Ver docs/pcm/AMBIENTE.md."""
    import os
    import shutil
    g = os.environ.get("GODOT", "").strip()
    if g:
        return shutil.which(g) or (g if Path(g).is_file() else None)
    return shutil.which("godot")
