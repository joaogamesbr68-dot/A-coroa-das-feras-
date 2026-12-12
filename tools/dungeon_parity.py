#!/usr/bin/env python3
"""dungeon_parity — exporta layouts Python (seeds 0..N-1) para o teste de paridade em Godot.

Uso: dump --count 200 --out reports/level_validation/dungeon_python_layouts.json
Depois: godot --headless --path game -- --test --only dungeon_parity
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acf_common import ROOT, read_json, write_json  # noqa: E402
import dungeon_forge  # noqa: E402

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dungeon_parity", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dump"); d.add_argument("--count", type=int, default=200)
    d.add_argument("--out", default="reports/level_validation/dungeon_python_layouts.json")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    bp = read_json(ROOT / "data/dungeon_blueprint.json")
    lays = [dungeon_forge.generate(s, bp) for s in range(a.count)]
    write_json(ROOT / a.out, {"generator_version": dungeon_forge.GEN_VERSION, "layouts": lays})
    print(f"PASS dump {a.count} layouts -> {a.out}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
