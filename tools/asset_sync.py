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
from acf_common import ROOT, read_json, rel  # noqa: E402

DATA_FILES = ["controller_params.json", "dungeon_blueprint.json", "world_graph.json", "mechanics_profile.json"]

def plan(target: Path, manifest: Path | None) -> list[tuple[Path, Path]]:
    pairs = []
    for p in sorted((ROOT / "levels").rglob("*.lvl.json")):
        pairs.append((p, target / "levels" / p.relative_to(ROOT / "levels")))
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
    for p in (target).rglob("*"):
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and sha(p) in forb:
            bad.append(f"referência em runtime: {rel(p)}")
    print(f"{'FAIL' if bad else 'PASS'} verify: {len(pairs)} arquivos, {len(bad)} problemas")
    for b in bad[:20]:
        print("  - " + b)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
