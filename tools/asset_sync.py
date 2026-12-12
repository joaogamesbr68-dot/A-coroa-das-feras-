#!/usr/bin/env python3
"""asset_sync — sincroniza fontes autorizadas para o projeto Godot (idempotente, verificável).

Uso:
  sync [--manifest out/manifest.json] [--target game]   copia levels/, data/ (runtime) e out/ autorizado
  verify [--target game]                                 hashes iguais; nenhuma referência (CA/BRV) em game/
Exit 0 PASS, 1 FAIL, 2 uso.
"""
from __future__ import annotations
import argparse, hashlib, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, read_json, reference_match, rel  # noqa: E402

DATA_FILES = ["controller_params.json", "dungeon_blueprint.json", "world_graph.json", "mechanics_profile.json"]

def plan(target: Path, manifest: Path | None) -> list[tuple[Path, Path]]:
    pairs = []
    for p in sorted((ROOT / "levels").rglob("*.lvl.json")):
        pairs.append((p, target / "levels" / p.relative_to(ROOT / "levels")))
    # fixtures positivas de navegação: rodam no engine (tools/route_engine.py); excluídas do export
    for p in sorted(list((ROOT / "tests/fixtures/levels").glob("POS_*.lvl.json")) +
                    list((ROOT / "tests/fixtures/levels").glob("NEG_QA_*.lvl.json")) +
                    list((ROOT / "tests/fixtures/levels").glob("NEG_QC_*.lvl.json"))):
        pairs.append((p, target / "levels/fixtures" / p.name))
    if (ROOT / "examples/FIX01.lvl.json").exists():
        pairs.append((ROOT / "examples/FIX01.lvl.json", target / "levels/fixtures/FIX01.lvl.json"))
    for n in DATA_FILES:
        if (ROOT / "data" / n).exists():
            pairs.append((ROOT / "data" / n, target / "data" / n))
    for p in sorted((ROOT / "data/enemies").glob("*.json")) if (ROOT / "data/enemies").exists() else []:
        pairs.append((p, target / "data/enemies" / p.name))
    if manifest and manifest.exists():
        m = read_json(manifest)
        base = manifest.parent
        for item in m.get("files", []):
            src = base / item["src"]
            pairs.append((src, target / "assets" / item["dst"]))
    return pairs

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def forbidden() -> set[str]:
    m = ROOT / "references/CA/manifest.json"
    return {x["sha256"] for x in read_json(m)} if m.exists() else set()

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="asset_sync", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync"); s.add_argument("--manifest", default="out/manifest.json"); s.add_argument("--target", default="game")
    v = sub.add_parser("verify"); v.add_argument("--manifest", default="out/manifest.json"); v.add_argument("--target", default="game")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    target = ROOT / a.target
    man = ROOT / a.manifest
    pairs = plan(target, man)
    forb = forbidden()
    if a.cmd == "sync":
        changed = 0
        for src, dst in pairs:
            if "references" in src.resolve().parts and ROOT / "references" in src.resolve().parents:
                print(f"FAIL: referência não pode ir para runtime: {rel(src)}"); return 1
            if dst.exists() and sha(dst) == sha(src):
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            changed += 1
        print(f"PASS sync: {len(pairs)} arquivos, {changed} alterados")
        return 0
    bad = []
    for src, dst in pairs:
        if not dst.exists() or sha(dst) != sha(src):
            bad.append(f"divergente: {rel(dst)}")
    from PIL import Image
    for p in sorted(target.rglob("*")):
        if ".godot" in p.parts or not p.is_file():
            continue
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            if sha(p) in forb:
                bad.append(f"referência em runtime: {rel(p)}")
                continue
            with Image.open(p) as im:
                im.load()
                m = reference_match(im)
            if m:
                bad.append(f"referência em runtime (perceptual, dist {m[1]} de {m[0]}): {rel(p)}")
    # órfãos: cópias geridas pelo sync sem fonte correspondente
    dsts = {dst.resolve() for _, dst in pairs}
    for sub in ("levels", "data"):
        base = target / sub
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.suffix in (".json",) and p.resolve() not in dsts:
                bad.append(f"órfão sem fonte (remova ou crie a fonte): {rel(p)}")
    print(f"{'FAIL' if bad else 'PASS'} verify: {len(pairs)} arquivos, {len(bad)} problemas")
    for b in bad[:20]:
        print("  - " + b)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
