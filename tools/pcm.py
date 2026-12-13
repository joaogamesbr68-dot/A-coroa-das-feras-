#!/usr/bin/env python3
"""pcm — Protocolo de Continuidade Multinstância PCM01 V1.0 (ver docs/pcm/PCM01.md).

Comandos:
  status   [--offline]                                   estado da branch, posse, gates e próximo passo
  claim    --instance NOME --task TEXTO [--paths P ...] [--hours 8] [--take-expired]
                                                         reivindica a posse da branch de desenvolvimento (commit + push)
  checkpoint --instance NOME -m MSG [--add-all] [--hours 8]
                                                         commit de checkpoint + renovação da posse + push
  release  --instance NOME --note TEXTO                  libera a posse (commit + push)
  verify   [--quick]                                     integridade do estúdio (arquivos, agentes, skills, segredos,
                                                         caminhos absolutos, JSON, tamanho); sem --quick roda também
                                                         kit validate e os testes unitários das ferramentas
Exit: 0 OK, 1 falha de verificação, 2 uso, 3 posse de outra instância/negada, 4 corrida/push rejeitado.

Posse = docs/pcm/lock.json na branch de desenvolvimento. A trava é otimista: quem publica primeiro (push
fast-forward) vence; um push rejeitado descarta só o commit de trava local (a árvore precisa estar limpa).
Nunca usa force push.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Limite de tamanho por arquivo versionado. Exceção única: builds jogáveis entregues ao
# proprietário em releases/<marco>/ (sem GitHub Release disponível no ambiente), até 95 MB
# (o GitHub recusa > 100 MB). Decisão registrada em docs/decisions.md (MP01).
MAX_FILE = 20 * 1024 * 1024
MAX_RELEASE = 95 * 1024 * 1024


def too_big(rel: str, size: int) -> bool:
    return size > (MAX_RELEASE if rel.startswith("releases/") else MAX_FILE)
LOCK = ROOT / "docs/pcm/lock.json"
STATE = ROOT / "docs/pcm/state.json"
PROTOCOL = "PCM01/1.0"


def now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s: str | None) -> datetime | None:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if s else None


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r


def read_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, d: dict) -> None:
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def dev_branch() -> str:
    return read_json(STATE).get("dev_branch", "desenvolvimento") if STATE.exists() else "desenvolvimento"


def load_lock() -> dict:
    if LOCK.exists():
        return read_json(LOCK)
    return {"protocol": PROTOCOL, "branch": dev_branch(), "state": "livre", "holder": None, "history": []}


def lock_is_held(lk: dict) -> bool:
    exp = parse(lk.get("expires_at"))
    return lk.get("state") == "em_uso" and lk.get("holder") and exp is not None and exp > now()


def tree_dirty() -> list[str]:
    return [l for l in git("status", "--porcelain").stdout.splitlines() if l.strip()]


def push(branch: str) -> tuple[bool, str]:
    last = ""
    for _ in range(3):
        r = git("push", "origin", branch, check=False)
        if r.returncode == 0:
            return True, r.stderr.strip()
        last = (r.stderr or r.stdout).strip()
        if "rejected" in last or "non-fast-forward" in last or "fetch first" in last:
            return False, last
    return False, last


def sync_ff(branch: str) -> tuple[bool, str]:
    r = git("fetch", "origin", branch, check=False)
    if r.returncode != 0:
        return False, f"fetch falhou: {r.stderr.strip()}"
    ahead = int(git("rev-list", "--count", f"origin/{branch}..HEAD").stdout.strip() or 0)
    behind = int(git("rev-list", "--count", f"HEAD..origin/{branch}").stdout.strip() or 0)
    if behind and ahead:
        return False, f"divergência: {ahead} commit(s) locais e {behind} remotos — integre manualmente (merge, nunca force)"
    if behind:
        git("merge", "--ff-only", f"origin/{branch}")
    return True, f"ahead={ahead} behind={behind}"


def append_history(lk: dict, event: str, instance: str, note: str = "") -> None:
    h = lk.setdefault("history", [])
    h.append({"at": iso(now()), "event": event, "instance": instance, "note": note})
    del h[:-30]


# --------------------------------------------------------------------------- comandos
def cmd_status(a) -> int:
    br = git("branch", "--show-current").stdout.strip()
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    print(f"branch atual: {br}  HEAD {head}  (branch de desenvolvimento: {dev_branch()})")
    if not a.offline:
        ok, msg = True, ""
        r = git("fetch", "origin", check=False)
        if r.returncode == 0 and br:
            ahead = git("rev-list", "--count", f"origin/{br}..HEAD", check=False).stdout.strip() or "?"
            behind = git("rev-list", "--count", f"HEAD..origin/{br}", check=False).stdout.strip() or "?"
            print(f"origin/{br}: ahead={ahead} behind={behind}")
        else:
            print(f"AVISO fetch falhou: {r.stderr.strip()[:200]}")
    dirty = tree_dirty()
    print(f"árvore: {'limpa' if not dirty else f'{len(dirty)} alteração(ões) não commitadas'}")
    lk = load_lock()
    if lock_is_held(lk):
        print(f"posse: EM USO por {lk['holder']} até {lk['expires_at']} — tarefa: {lk.get('task')}")
        if lk.get("paths"):
            print(f"       caminhos: {', '.join(lk['paths'])}")
    elif lk.get("state") == "em_uso":
        print(f"posse: EXPIRADA (era de {lk.get('holder')}, expirou {lk.get('expires_at')}) — retomar com claim --take-expired")
    else:
        print(f"posse: LIVRE (última liberação: {lk.get('released_at', '-')}; nota: {lk.get('note', '-')})")
    gs = ROOT / "data/gate_status.json"
    if gs.exists():
        g = read_json(gs)["gates"]
        print("gates: " + "  ".join(f"{k}={v['status']}" for k, v in g.items()))
    if STATE.exists():
        st = read_json(STATE)
        print(f"checkpoint: {st.get('checkpoint_label')} ({st.get('updated_at')})")
        nxt = st.get("next_steps", [])
        if nxt:
            print("próximo passo: " + nxt[0].get("title", ""))
            for c in nxt[0].get("commands", [])[:6]:
                print(f"   $ {c}")
    return 0


def cmd_claim(a) -> int:
    br = dev_branch()
    if git("branch", "--show-current").stdout.strip() != br:
        print(f"NEGADO: faça checkout de {br} antes (git checkout {br})")
        return 3
    if tree_dirty():
        print("NEGADO: árvore com alterações não commitadas; commit/stash antes de reivindicar")
        return 3
    ok, msg = sync_ff(br)
    if not ok:
        print(f"NEGADO: {msg}")
        return 3
    lk = load_lock()
    if lock_is_held(lk) and lk.get("holder") != a.instance:
        print(f"NEGADO: posse de {lk['holder']} até {lk['expires_at']} (tarefa: {lk.get('task')}). Aguarde a liberação.")
        return 3
    if lk.get("state") == "em_uso" and not lock_is_held(lk) and lk.get("holder") not in (None, a.instance) and not a.take_expired:
        print(f"NEGADO: posse expirada de {lk['holder']}; confirme com --take-expired (registrado no histórico)")
        return 3
    prev = lk.get("holder")
    t = now()
    lk.update(protocol=PROTOCOL, branch=br, state="em_uso", holder=a.instance, task=a.task, paths=a.paths or [],
              claimed_at=iso(t), heartbeat_at=iso(t), expires_at=iso(t + timedelta(hours=a.hours)))
    append_history(lk, "claim" if prev in (None, a.instance) else "take_expired", a.instance, a.task)
    write_json(LOCK, lk)
    git("add", str(LOCK.relative_to(ROOT)))
    git("commit", "-q", "-m", f"PCM01: posse — {a.instance}: {a.task}")
    okp, msg = push(br)
    if not okp:
        git("reset", "-q", "--hard", f"origin/{br}")
        print(f"CORRIDA: push rejeitado (outra instância publicou primeiro). Trava local descartada.\n{msg[:300]}")
        return 4
    print(f"OK posse de {br} para {a.instance} até {lk['expires_at']}")
    return 0


def _require_holder(instance: str) -> dict | None:
    lk = load_lock()
    if lk.get("holder") != instance or lk.get("state") != "em_uso":
        print(f"NEGADO: {instance} não detém a posse (detentor: {lk.get('holder')}, estado: {lk.get('state')})")
        return None
    return lk


def cmd_checkpoint(a) -> int:
    br = dev_branch()
    lk = _require_holder(a.instance)
    if lk is None:
        return 3
    if a.add_all:
        git("add", "-A")
    staged = [l for l in git("diff", "--cached", "--name-only").stdout.splitlines() if l]
    big = [f for f in staged if (ROOT / f).is_file() and too_big(f, (ROOT / f).stat().st_size)]
    if big:
        print(f"NEGADO: arquivos acima do limite (20 MB; releases/ 95 MB) no commit: {big}")
        return 1
    v = verify(quick=True, files=staged)
    if v:
        print("FAIL verify --quick:\n  - " + "\n  - ".join(v))
        return 1
    t = now()
    lk.update(heartbeat_at=iso(t), expires_at=iso(t + timedelta(hours=a.hours)), last_checkpoint=a.message)
    append_history(lk, "checkpoint", a.instance, a.message)
    write_json(LOCK, lk)
    git("add", str(LOCK.relative_to(ROOT)))
    git("commit", "-q", "-m", f"checkpoint: {a.message}")
    okp, msg = push(br)
    if not okp:
        print(f"FALHA push (nada foi descartado; commits locais preservados): {msg[:300]}")
        return 4
    print(f"OK checkpoint publicado em {br} ({git('rev-parse', '--short', 'HEAD').stdout.strip()}); {len(staged)} arquivo(s)")
    return 0


def cmd_release(a) -> int:
    br = dev_branch()
    lk = _require_holder(a.instance)
    if lk is None:
        return 3
    if tree_dirty():
        print("NEGADO: árvore com alterações não commitadas; faça checkpoint antes de liberar")
        return 3
    t = now()
    lk.update(state="livre", holder=None, released_at=iso(t), note=a.note, expires_at=None, paths=[], task=None)
    append_history(lk, "release", a.instance, a.note)
    write_json(LOCK, lk)
    git("add", str(LOCK.relative_to(ROOT)))
    git("commit", "-q", "-m", f"PCM01: libera posse — {a.instance}: {a.note}")
    okp, msg = push(br)
    if not okp:
        print(f"FALHA push: {msg[:300]}")
        return 4
    print(f"OK posse liberada ({git('rev-parse', '--short', 'HEAD').stdout.strip()})")
    return 0


# --------------------------------------------------------------------------- verificação
SECRET_RE = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
                       r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@(gmail|hotmail|outlook|yahoo|icloud)\.[a-z.]+")
ABS_RE = re.compile(r"(/home/[a-z_][a-z0-9_-]*/|/root/|/tmp/claude-|C:\\\\Users\\\\)")
TEXT_EXT = {".py", ".gd", ".sh", ".md", ".json", ".txt", ".cfg", ".godot", ".tscn", ".yml", ".yaml", ".toml", ".svg", ".html"}
REQUIRED = ["CLAUDE.md", "README_DO_PACOTE.md", "PROMPT_INICIAL.md", "requirements.txt", "requirements.lock.txt",
            "tools/setup_env.sh", "tools/pcm.py", "tools/kit.py", "tools/TOOLS_SPEC.md", "game/project.godot",
            "docs/HANDOFF.md", "docs/decisions.md", "docs/lessons.md", "docs/GDD.md", "docs/pcm/PCM01.md",
            "docs/pcm/CHECKPOINT.md", "docs/pcm/AMBIENTE.md", "docs/pcm/state.json", "docs/pcm/lock.json",
            "docs/pcm/PROMPT_SEGUNDA_INSTANCIA.md", "data/gate_status.json", ".claude/settings.json", ".gitignore"]
# relatórios e logs são evidência histórica (podem citar caminhos da máquina que os gerou)
ABS_EXEMPT = ("reports/", "tests/routes/", "docs/pcm/transfer_report.md")


def verify(quick: bool = False, files: list[str] | None = None) -> list[str]:
    errs: list[str] = []
    tracked = [l for l in git("ls-files").stdout.splitlines() if l]
    targets = files if files is not None else tracked
    if files is None:
        for r in REQUIRED:
            if not (ROOT / r).exists():
                errs.append(f"arquivo obrigatório ausente: {r}")
        agents = sorted((ROOT / ".claude/agents").glob("*.md"))
        if len(agents) < 15:
            errs.append(f"agentes: {len(agents)} (< 15)")
        skills = sorted(p for p in (ROOT / ".claude/skills").iterdir() if p.is_dir())
        bad_sk = [p.name for p in skills if not (p / "SKILL.md").exists()
                  or f"name: {p.name}" not in (p / "SKILL.md").read_text(encoding="utf-8")]
        if len(skills) < 40 or bad_sk:
            errs.append(f"skills: {len(skills)} (< 40) ou SKILL.md inválido: {bad_sk[:5]}")
        gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pat in (".venv/", ".godot/", "__pycache__/", ".env"):
            if pat not in gi:
                errs.append(f".gitignore sem '{pat}'")
        if "PCM01" not in (ROOT / "CLAUDE.md").read_text(encoding="utf-8"):
            errs.append("CLAUDE.md sem seção PCM01")
        for leak in (".venv", "game/.godot", ".claude/settings.local.json", ".env"):
            if any(t == leak or t.startswith(leak + "/") for t in tracked):
                errs.append(f"versionado indevidamente: {leak}")
    for f in targets:
        p = ROOT / f
        if not p.is_file():
            continue
        if too_big(f, p.stat().st_size):
            errs.append(f"arquivo acima do limite (20 MB; releases/ 95 MB): {f}")
        if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 2 * 1024 * 1024:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if SECRET_RE.search(txt):
            errs.append(f"possível segredo: {f}")
        m = EMAIL_RE.search(txt)
        if m:
            errs.append(f"e-mail pessoal em {f}: {m.group(0)[:3]}…")
        if not f.startswith(ABS_EXEMPT) and f != "tools/pcm.py" and ABS_RE.search(txt):
            errs.append(f"caminho absoluto de máquina em {f}")
        if p.suffix == ".json":
            try:
                json.loads(txt)
            except json.JSONDecodeError as e:
                errs.append(f"JSON inválido {f}: {e}")
    if not quick and files is None:
        py = ROOT / ".venv/bin/python"
        py = str(py) if py.exists() else sys.executable
        for cmd in ([py, "tools/kit.py", "validate"], [py, "-m", "unittest", "discover", "-s", "tests/tools", "-q"]):
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if r.returncode != 0:
                errs.append(f"{' '.join(cmd[1:])} exit={r.returncode}: {(r.stdout + r.stderr).strip().splitlines()[-1:]}")
    return errs


def cmd_verify(a) -> int:
    errs = verify(quick=a.quick)
    if errs:
        print("FAIL pcm verify:\n  - " + "\n  - ".join(errs))
        return 1
    n = len(git("ls-files").stdout.splitlines())
    print(f"PASS pcm verify{' --quick' if a.quick else ''}: {n} arquivos versionados, agentes/skills/documentos PCM presentes, "
          f"sem segredos/e-mails/caminhos absolutos, JSON válidos")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pcm", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("--offline", action="store_true")
    c = sub.add_parser("claim"); c.add_argument("--instance", required=True); c.add_argument("--task", required=True)
    c.add_argument("--paths", nargs="*"); c.add_argument("--hours", type=float, default=8.0); c.add_argument("--take-expired", action="store_true")
    k = sub.add_parser("checkpoint"); k.add_argument("--instance", required=True); k.add_argument("-m", "--message", required=True)
    k.add_argument("--add-all", action="store_true"); k.add_argument("--hours", type=float, default=8.0)
    r = sub.add_parser("release"); r.add_argument("--instance", required=True); r.add_argument("--note", required=True)
    v = sub.add_parser("verify"); v.add_argument("--quick", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        return {"status": cmd_status, "claim": cmd_claim, "checkpoint": cmd_checkpoint,
                "release": cmd_release, "verify": cmd_verify}[a.cmd](a)
    except RuntimeError as e:
        print(f"ERRO: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
