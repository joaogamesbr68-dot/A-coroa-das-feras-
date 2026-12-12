#!/usr/bin/env bash
# G1 — evidência integral das CLIs (sem truncar): cada comando com saída COMPLETA e exit real.
# Uso: tools/g1_evidence.sh > reports/qa/g1b_cli.log
set -u
cd "$(dirname "$0")/.."
P=.venv/bin/python
n=0; bad=0
r() {  # esperado comando...
  local exp=$1; shift
  n=$((n+1))
  echo "=== [$n] \$ $* (esperado exit=$exp)"
  "$@" 2>&1
  local c=$?
  local verdict=OK; [ "$c" -ne "$exp" ] && { verdict=DIVERGENTE; bad=$((bad+1)); }
  echo "=== [$n] exit=$c esperado=$exp -> $verdict"
  echo
}
echo "# G1b evidência CLI — $(date -u +%FT%TZ) — commit $(git rev-parse --short HEAD) (+ árvore de trabalho)"
r 0 $P tools/kit.py validate
r 0 $P tools/kit.py challenges lint
r 0 $P tools/kit.py task check
for f in examples/FIX01.lvl.json tests/fixtures/levels/POS_*.lvl.json; do
  case $f in *POS_SCALE_3BLOCKS*) continue;; esac
  r 0 $P tools/level_lab.py solve "$f" --budget 60
done
r 1 $P tools/level_lab.py solve tests/fixtures/levels/POS_SCALE_3BLOCKS.lvl.json --budget 20
for f in tests/fixtures/levels/NEG_*.lvl.json; do r 1 $P tools/level_lab.py solve "$f" --budget 30; done
r 1 $P tools/level_lab.py replay-all
r 2 $P tools/level_lab.py bogus
r 0 $P tools/dungeon_forge.py validate --count 200 --start-seed 0 --out reports/level_validation/dungeon_200_g1b.json
r 1 $P tools/dungeon_forge.py validate --count 200 --blueprint tests/fixtures/dungeon/BAD_shuffle_T05.json --no-rooms
r 2 $P tools/dungeon_forge.py validate --count 0 --no-rooms
r 0 $P tools/world_validator.py check data/world_graph.json --out reports/level_validation/world.json
for f in tests/fixtures/world/*.json; do r 1 $P tools/world_validator.py check "$f"; done
r 0 $P tools/asset_forge.py render tests/fixtures/art/blob.svg --out reports/level_validation/blob_g1b.png
r 1 $P tools/asset_forge.py render references/CA/CA01.png --out /tmp/acf_x.png
r 2 $P tools/asset_forge.py verify /nao/existe
r 0 $P tools/asset_sync.py verify
r 0 tools/godot_test.sh
r 1 tools/godot_test.sh --only nao_existe_xyz
echo "# RESUMO: $n comandos, $bad divergentes do esperado"
[ "$bad" -eq 0 ]
