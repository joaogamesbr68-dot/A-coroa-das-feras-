#!/usr/bin/env bash
# QA-G2 (qa-regressao) — roda UMA mutação: copia o commit intocado, aplica, roda as duas suítes oficiais, grava log.
# Uso: logs/mut_run.sh <ID>   (a partir de reports/qa/independent/G2). Log: logs/10_mut_<ID>.log
set -u
G2=/home/user/acf/reports/qa/independent/G2
ID=$1
D=$G2/tmp/clean_raw/m_$ID
L=$G2/logs/10_mut_$ID.log
PY=/home/user/acf/.venv/bin/python
rm -rf "$D"
cp -a "$G2/tmp/clean_raw/pristine" "$D"
ln -s /home/user/acf/.venv "$D/.venv"
{
  echo "# $(date -Is) mutação $ID em $D (cópia de git archive 2729776)"
  echo "\$ logs/mut_apply.py $ID $D"
  $PY "$G2/logs/mut_apply.py" "$ID" "$D"; ra=$?
  echo "apply exit=$ra"
  if [ $ra -ne 0 ]; then echo "RESULTADO $ID: MUTAÇÃO INVÁLIDA"; exit 0; fi
  echo "\$ diff -ru pristine m_$ID (somente fontes)"
  diff -ru "$G2/tmp/clean_raw/pristine" "$D" -x .venv -x .godot | sed -n 1,40p
  echo "\$ tools/g2_movement_run.sh"
  ( cd "$D" && tools/g2_movement_run.sh ) 2>&1 | grep -v -E "ALSA|^\s*$"; rm_=${PIPESTATUS[0]}
  echo "movement exit=$rm_"
  echo "\$ .venv/bin/python tools/combat_lab.py run"
  ( cd "$D" && .venv/bin/python tools/combat_lab.py run ) 2>&1; rc=${PIPESTATUS[0]}
  echo "combat exit=$rc"
  if [ "$rm_" -ne 0 ] || [ "$rc" -ne 0 ]; then v=DETECTADA; else v=SOBREVIVEU; fi
  echo "RESULTADO $ID: movement_exit=$rm_ combat_exit=$rc -> $v"
} > "$L" 2>&1
rm -rf "$D/game/.godot"
tail -1 "$L"
