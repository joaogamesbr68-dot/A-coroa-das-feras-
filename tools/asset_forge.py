#!/usr/bin/env python3
"""asset_forge — pipeline de arte autoral: SVG editável -> PNG local, atlas e verificação.

Comandos:
  render SOURCE.svg --out PNG [--scale 1.0] [--ss 2]   rasteriza (cairosvg) com supersampling
  build SRC.py --out DIR                               executa fonte paramétrica (art/src/*.py, função
                                                       build(ctx) -> {nome: svg}) e grava SVG+PNG+manifesto
  atlas MANIFEST --out DIR                             empacota quadros (manifesto J8) em atlas PNG+JSON
  verify DIR                                           rejeita referências (CA/BRV) como runtime; alpha; hashes
Exit: 0 PASS, 1 FAIL, 2 uso. Sem rede; nenhuma API de imagem.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, env_info, read_json, reference_match, rel, write_json  # noqa: E402

FORBIDDEN_DIRS = [ROOT / "references"]


def _forbidden_hashes() -> set[str]:
    hs = set()
    m = ROOT / "references/CA/manifest.json"
    if m.exists():
        hs |= {x["sha256"] for x in read_json(m)}
    return hs


def guard_source(p: Path) -> None:
    rp = p.resolve()
    for d in FORBIDDEN_DIRS:
        if d.resolve() in rp.parents:
            raise PermissionError(f"referência não pode ser fonte de runtime: {rel(p)}")


def svg_to_png_bytes(svg: str | bytes, scale: float = 1.0, ss: int = 2) -> bytes:
    """Rasteriza com supersampling ss e reduz com LANCZOS (bordas suaves estáveis)."""
    import cairosvg
    from PIL import Image
    data = svg.encode() if isinstance(svg, str) else svg
    big = cairosvg.svg2png(bytestring=data, scale=scale * ss)
    if ss == 1:
        return big
    im = Image.open(io.BytesIO(big)).convert("RGBA")
    w, h = im.size
    # premultiplica alpha para não escurecer bordas ao reduzir
    small = im.resize((max(1, w // ss), max(1, h // ss)), Image.Resampling.LANCZOS, reducing_gap=None)
    buf = io.BytesIO()
    small.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def cmd_render(a) -> int:
    src = Path(a.source)
    guard_source(src)
    try:
        b1 = svg_to_png_bytes(src.read_bytes(), a.scale, a.ss)
        b2 = svg_to_png_bytes(src.read_bytes(), a.scale, a.ss)
    except Exception as e:  # SVG malformado (ParseError do cairosvg/defusedxml etc.)
        print(f"FAIL: SVG inválido {rel(src)}: {type(e).__name__}: {e}")
        return 1
    if sha(b1) != sha(b2):
        print("FAIL: render não determinístico")
        return 1
    from PIL import Image
    im = Image.open(io.BytesIO(b1))
    if im.mode == "RGBA" and im.getchannel("A").getbbox() is None:
        print(f"FAIL: render vazio (100% transparente) — {rel(src)} (imagem externa não embutida?)")
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b1)
    print(f"PASS render {rel(out)} sha256={sha(b1)[:12]}")
    return 0


def load_src(path: Path):
    guard_source(path)
    spec = importlib.util.spec_from_file_location(f"artsrc_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(mod)
    return mod


def cmd_build(a) -> int:
    src = Path(a.source)
    mod = load_src(src)
    out = Path(a.out)
    (out / "svg").mkdir(parents=True, exist_ok=True)
    (out / "png").mkdir(parents=True, exist_ok=True)
    items = mod.build({"root": ROOT})
    manifest = {"source": rel(src), "items": {}, "env": env_info()}
    for name, item in sorted(items.items()):
        svg = item["svg"] if isinstance(item, dict) else item
        meta = item.get("meta", {}) if isinstance(item, dict) else {}
        (out / "svg" / f"{name}.svg").write_text(svg, encoding="utf-8")
        png = svg_to_png_bytes(svg, meta.get("scale", 1.0), meta.get("ss", 2))
        (out / "png" / f"{name}.png").write_bytes(png)
        manifest["items"][name] = {"png": f"png/{name}.png", "sha256": sha(png), **meta}
    write_json(out / "manifest.json", manifest)
    print(f"PASS build {rel(src)} -> {len(items)} itens em {rel(out)}")
    return 0


def pack(frames: list[tuple[str, "Image.Image"]], pad: int = 2, max_w: int = 4096):
    """Empacotamento em prateleiras (shelf), ordem estável por id."""
    from PIL import Image
    x = y = row_h = 0
    rects = {}
    for fid, im in frames:
        w, h = im.size
        if x + w + pad > max_w:
            x = 0
            y += row_h + pad
            row_h = 0
        rects[fid] = (x, y, w, h)
        x += w + pad
        row_h = max(row_h, h)
    W = max_w if y > 0 else max(1, x)
    H = y + row_h
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for fid, im in frames:
        rx, ry, _, _ = rects[fid]
        atlas.paste(im, (rx, ry))
    return atlas, rects


def cmd_atlas(a) -> int:
    from PIL import Image
    man = read_json(a.manifest)
    base = Path(a.manifest).parent
    frames = []
    for f in man["frames"]:
        p = base / f["file"]
        guard_source(p)
        im = Image.open(p).convert("RGBA")
        m = reference_match(im)
        if m:
            raise PermissionError(f"quadro {f['id']} ({rel(p)}) é perceptualmente {m[0]} (dist {m[1]})")
        frames.append((f["id"], im))
    atlas, rects = pack(frames)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    atlas.save(buf, format="PNG")
    (out / f"{man['name']}.png").write_bytes(buf.getvalue())
    meta = {"name": man["name"], "image": f"{man['name']}.png", "sha256": sha(buf.getvalue()),
            "frames": {fid: {"x": r[0], "y": r[1], "w": r[2], "h": r[3]} for fid, r in rects.items()},
            "pivot": man.get("pivot"), "animations": man.get("animations", {})}
    write_json(out / f"{man['name']}.atlas.json", meta)
    print(f"PASS atlas {man['name']} {atlas.size[0]}x{atlas.size[1]} frames={len(frames)}")
    return 0


def cmd_verify(a) -> int:
    from PIL import Image
    bad = []
    forb = _forbidden_hashes()
    n = 0
    root = Path(a.dir)
    if not root.is_dir():
        print(f"ERROR: pasta inexistente: {a.dir}", file=sys.stderr)
        return 2
    for p in sorted(root.rglob("*")):
        if p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        n += 1
        b = p.read_bytes()
        if sha(b) in forb:
            bad.append(f"{rel(p)}: é concept art de referência (proibido em runtime)")
            continue
        im = Image.open(io.BytesIO(b))
        im.load()
        m = reference_match(im)
        if m:
            bad.append(f"{rel(p)}: perceptualmente igual a {m[0]} (dHash dist {m[1]}) — referência proibida em runtime")
            continue
        meta = p.with_name(p.name[: -len(p.suffix)] + ".atlas.json")
        if meta.exists():
            for fid, r in read_json(meta).get("frames", {}).items():
                fr = im.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
                m2 = reference_match(fr)
                if m2:
                    bad.append(f"{rel(p)}#{fid}: quadro perceptualmente igual a {m2[0]} (dist {m2[1]})")
        if p.suffix.lower() == ".png" and im.mode not in ("RGBA", "LA", "P") and "tiles" not in p.name and "ground" not in p.name:
            bad.append(f"{rel(p)}: sem canal alpha ({im.mode})")
        if im.size[0] > 4096 or im.size[1] > 4096:
            bad.append(f"{rel(p)}: maior que 4096")
    if n == 0:
        print(f"NOT_RUN verify {a.dir}: 0 imagens (nada verificado)")
        return 1
    print(f"{'FAIL' if bad else 'PASS'} verify {a.dir}: {n} imagens, {len(bad)} problemas")
    for b in bad[:20]:
        print("  - " + b)
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="asset_forge", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render"); r.add_argument("source"); r.add_argument("--out", required=True)
    r.add_argument("--scale", type=float, default=1.0); r.add_argument("--ss", type=int, default=2)
    b = sub.add_parser("build"); b.add_argument("source"); b.add_argument("--out", required=True)
    t = sub.add_parser("atlas"); t.add_argument("manifest"); t.add_argument("--out", required=True)
    v = sub.add_parser("verify"); v.add_argument("dir")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        return {"render": cmd_render, "build": cmd_build, "atlas": cmd_atlas, "verify": cmd_verify}[a.cmd](a)
    except PermissionError as e:
        print(f"FAIL: {e}")
        return 1
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
