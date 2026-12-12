#!/usr/bin/env bash
# setup_env.sh — reconstrói o ambiente do estúdio ACF a partir de um clone limpo (Linux x86_64). Idempotente.
# Uso: tools/setup_env.sh [--check] [--with-templates]
#   --check           só verifica, não instala nada (exit 0 = ambiente completo para G0–G6)
#   --with-templates  também instala os export templates Godot 4.4.1 (só necessários no G7; download grande)
# Variáveis: PYTHON (padrão python3), GODOT (binário Godot já instalado), GODOT_HOME (destino do download,
#            padrão ~/.local/opt/godot-4.4.1). Dependências de sistema (apt) são só verificadas — ver docs/pcm/AMBIENTE.md.
# Exit: 0 OK, 1 falta algo, 2 uso.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GV="4.4.1-stable"
GV_DOT="4.4.1.stable"
REL="https://github.com/godotengine/godot/releases/download/$GV"
ZIP="Godot_v${GV}_linux.x86_64.zip"
BIN_NAME="Godot_v${GV}_linux.x86_64"
BIN_SHA256="54215149d52efb1d653a3dec39d0993587bdf5daa2c56e787b5ee88417fb1339"  # binário oficial validado no projeto
TPZ="Godot_v${GV}_export_templates.tpz"
TPL_DIR="$HOME/.local/share/godot/export_templates/$GV_DOT"
GODOT_HOME="${GODOT_HOME:-$HOME/.local/opt/godot-4.4.1}"
PY="${PYTHON:-python3}"
CHECK=0
TEMPL=0
for a in "$@"; do
  case "$a" in
    --check) CHECK=1 ;;
    --with-templates) TEMPL=1 ;;
    -h|--help) sed -n 2,9p "$0"; exit 0 ;;
    *) echo "uso: $0 [--check] [--with-templates]"; exit 2 ;;
  esac
done
fail=0
ok()   { echo "OK     $*"; }
bad()  { echo "FALTA  $*"; fail=1; }
warn() { echo "AVISO  $*"; }

verify_sha512() {  # arquivo, nome no SHA512-SUMS.txt
  local f="$1" n="$2" sums
  sums=$(curl -fsSL "$REL/SHA512-SUMS.txt") || { echo "não foi possível baixar SHA512-SUMS.txt"; return 1; }
  local want
  want=$(echo "$sums" | awk -v n="$n" '$2==n || $2=="*"n {print $1}')
  [ -n "$want" ] || { echo "hash de $n ausente em SHA512-SUMS.txt"; return 1; }
  [ "$(sha512sum "$f" | cut -d' ' -f1)" = "$want" ]
}

# ---------------------------------------------------------------- 1. Python + venv
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  bad "Python >= 3.11 (atual: $("$PY" --version 2>&1)); defina PYTHON=/caminho/python3.13"
else
  ok "Python $("$PY" --version 2>&1 | cut -d' ' -f2)"
fi
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  if [ "$CHECK" = 1 ]; then bad ".venv ausente (rode tools/setup_env.sh)"; else "$PY" -m venv "$ROOT/.venv" || bad "criação do .venv"; fi
fi
if [ "$CHECK" = 0 ] && [ -x "$ROOT/.venv/bin/python" ]; then
  if ! "$ROOT/.venv/bin/pip" install -q --disable-pip-version-check -r "$ROOT/requirements.lock.txt"; then
    warn "requirements.lock.txt falhou nesta versão de Python; tentando requirements.txt (dependências diretas fixadas)"
    "$ROOT/.venv/bin/pip" install -q --disable-pip-version-check -r "$ROOT/requirements.txt" || bad "pip install"
  fi
fi
if [ -x "$ROOT/.venv/bin/python" ] && "$ROOT/.venv/bin/python" -c "import jsonschema, yaml, cairosvg, PIL, numpy" 2>/dev/null; then
  ok "bibliotecas Python ($("$ROOT/.venv/bin/python" -c 'import PIL,numpy,cairosvg,jsonschema;print(f"pillow {PIL.__version__}, numpy {numpy.__version__}, cairosvg {cairosvg.__version__}")'))"
else
  bad "bibliotecas Python no .venv (jsonschema, PyYAML, CairoSVG, pillow, numpy)"
fi

# ---------------------------------------------------------------- 2. sistema (apenas verificação)
if [ -x "$ROOT/.venv/bin/python" ] && "$ROOT/.venv/bin/python" -c "import cairocffi" 2>/dev/null; then ok "libcairo2 (carregada por cairocffi)"
else bad "libcairo2 (sudo apt-get install -y libcairo2) — usado por CairoSVG"; fi
if command -v xvfb-run >/dev/null; then ok "xvfb-run"; else warn "xvfb-run ausente: capturas de engine em servidor sem tela indisponíveis (sudo apt-get install -y xvfb)"; fi
if [ -x "$ROOT/.venv/bin/python" ] && "$ROOT/.venv/bin/python" -c "from PIL import ImageFont; ImageFont.truetype('DejaVuSans-Bold.ttf', 12)" 2>/dev/null; then ok "fontes DejaVu"; else warn "fontes DejaVu ausentes: pranchas usam fonte padrão (sudo apt-get install -y fonts-dejavu-core)"; fi
for c in git curl unzip; do command -v "$c" >/dev/null && ok "$c" || bad "$c"; done

# ---------------------------------------------------------------- 3. Godot 4.4.1-stable
gbin=""
for cand in "${GODOT:-}" godot "$GODOT_HOME/$BIN_NAME"; do
  [ -n "$cand" ] || continue
  p=$(command -v "$cand" 2>/dev/null || true)
  [ -z "$p" ] && [ -x "$cand" ] && p="$cand"
  [ -n "$p" ] || continue
  if "$p" --version 2>/dev/null | grep -q "^$GV_DOT"; then gbin="$p"; break; fi
done
if [ -z "$gbin" ] && [ "$CHECK" = 0 ]; then
  echo "...    baixando Godot $GV oficial ($REL/$ZIP)"
  tmp=$(mktemp -d)
  if curl -fsSL -o "$tmp/$ZIP" "$REL/$ZIP" && verify_sha512 "$tmp/$ZIP" "$ZIP"; then
    mkdir -p "$GODOT_HOME" && unzip -oq "$tmp/$ZIP" -d "$GODOT_HOME" && chmod +x "$GODOT_HOME/$BIN_NAME"
    mkdir -p "$HOME/.local/bin" && ln -sf "$GODOT_HOME/$BIN_NAME" "$HOME/.local/bin/godot"
    gbin="$GODOT_HOME/$BIN_NAME"
  else
    bad "download/verificação SHA-512 do Godot"
  fi
  rm -rf "$tmp"
fi
if [ -n "$gbin" ]; then
  have=$(sha256sum "$(readlink -f "$gbin")" | cut -d' ' -f1)
  [ "$have" = "$BIN_SHA256" ] && ok "Godot $("$gbin" --version) ($gbin, SHA-256 confere)" \
    || warn "Godot $("$gbin" --version) em $gbin: SHA-256 difere do binário oficial validado ($have)"
  case ":$PATH:" in *":$(dirname "$gbin"):"*) ;; *) warn "adicione ao ambiente: export GODOT=$gbin" ;; esac
else
  bad "Godot $GV (rode sem --check para baixar, ou defina GODOT=/caminho/do/binário)"
fi

# ---------------------------------------------------------------- 4. export templates (G7)
if [ -f "$TPL_DIR/version.txt" ]; then
  ok "export templates $(cat "$TPL_DIR/version.txt") em $TPL_DIR"
elif [ "$TEMPL" = 1 ] && [ "$CHECK" = 0 ]; then
  echo "...    baixando export templates ($REL/$TPZ)"
  tmp=$(mktemp -d)
  if curl -fsSL -o "$tmp/$TPZ" "$REL/$TPZ" && verify_sha512 "$tmp/$TPZ" "$TPZ"; then
    mkdir -p "$TPL_DIR" && unzip -oq "$tmp/$TPZ" -d "$tmp/x" && cp -r "$tmp/x/templates/." "$TPL_DIR/" && ok "export templates instalados"
  else
    bad "download/verificação dos export templates"
  fi
  rm -rf "$tmp"
else
  warn "export templates $GV_DOT ausentes (só necessários no G7: tools/setup_env.sh --with-templates)"
fi

echo
if [ "$fail" = 0 ]; then echo "PASS ambiente ACF"; else echo "FAIL ambiente ACF (itens FALTA acima)"; fi
exit "$fail"
