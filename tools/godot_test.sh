#!/usr/bin/env bash
# Testes de engine reprodutíveis a partir de clone limpo:
#   1) importa o projeto (gera game/.godot, inclusive o cache de class_name) com timeout;
#   2) roda o runner com timeout (um autoload/script quebrado vira FAIL por timeout, nunca trava).
# Uso: tools/godot_test.sh [--only NOME]   Exit: 0 PASS, 1 FAIL/NOT_RUN, 124 timeout, 2 ambiente.
set -u
cd "$(dirname "$0")/.."
command -v "${GODOT:-godot}" >/dev/null || { echo "NOT_RUN: godot ausente (PATH ou \$GODOT)"; exit 2; }
IMPORT_TIMEOUT=${IMPORT_TIMEOUT:-300}
TEST_TIMEOUT=${TEST_TIMEOUT:-300}
timeout "$IMPORT_TIMEOUT" "${GODOT:-godot}" --headless --path game --audio-driver Dummy --import > "${TMPDIR:-/tmp}/acf_godot_import.log" 2>&1
ic=$?
if [ $ic -ne 0 ]; then echo "FAIL: import exit=$ic (ver "${TMPDIR:-/tmp}/acf_godot_import.log")"; tail -5 "${TMPDIR:-/tmp}/acf_godot_import.log"; exit 1; fi
if grep -E "SCRIPT ERROR|Parse Error" "${TMPDIR:-/tmp}/acf_godot_import.log"; then echo "FAIL: erro de script no import"; exit 1; fi
cd game && timeout "$TEST_TIMEOUT" "${GODOT:-godot}" --headless --path . --audio-driver Dummy -- --test "$@"
code=$?
[ $code -eq 124 ] && echo "FAIL: timeout de ${TEST_TIMEOUT}s (runner não terminou)"
exit $code
