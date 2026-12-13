# Recuperação dos trabalhos da instancia-B (2026-12-13)

## Situação verificada
- `git fetch origin` em 2026-12-13 ~04:00Z: `origin/desenvolvimento` = `6320f69`, `origin/main` = `f732c7d`; **nenhuma outra branch** e **nenhum commit da instancia-B** no GitHub.
- Segundo o proprietário, a instancia-B atingiu o limite de uso e recebeu **HTTP 403** ao publicar; seus commits ficaram apenas no contêiner dela.
- A posse (`docs/pcm/lock.json`) estava com a instancia-A (a B nunca publicou claim), então não houve conflito de trava.

## Relato da instancia-B (NÃO VERIFICADO; sem evidência recuperável)
G2b com paridade bit a bit em 11 cenários de movimento; 20/20 alvos de movimento; 17/17 cenários e 9/9 alvos de combate;
21/21 mutações detectadas; quatro inimigos básicos; LAB02; 19/19 testes de engine; B1/B2 do REV-G3 remediados; G1d iniciado;
revisões QA-G2b e REV-G3b iniciadas. **Nenhum desses itens conta como disponível ou homologado.**

## Como integrar depois (sem perder nada)
1. Na máquina/contêiner da B, se ainda existir: `git push origin HEAD:refs/heads/instancia-b/recuperacao` (branch própria, nunca na `desenvolvimento`).
   Se o push continuar recusado: `git bundle create instancia-b.bundle origin/desenvolvimento..HEAD` e entregar o arquivo ao proprietário.
2. A instância com a posse faz `git fetch origin instancia-b/recuperacao` (ou `git fetch instancia-b.bundle HEAD:instancia-b/recuperacao`) e integra por **merge** (nunca rebase/force) na `desenvolvimento`.
3. Áreas de conflito prováveis com o trabalho da A após `6320f69` (MP01): `game/enemies/*.gd` (A criou inimigos mínimos para o MP01),
   `game/tests/test_runner.gd`, `game/systems/world*.gd`, `levels/world/*`, `data/gate_status.json`, `docs/HANDOFF.md`, `docs/pcm/*`.
   Regra: preferir a versão da B para movimento/combate/labs (G2b, LAB02) quando vier com evidência reproduzível; manter os níveis e o fluxo jogável do MP01 da A; resolver inimigos comparando contra `data/enemies/*.json`.
4. Reexecutar `tools/godot_test.sh` e os testes unitários após o merge; nenhum resultado da B vira PASS sem rerun registrado.

## Decisão
Seguir da última base publicada (`6320f69`) com o MP01, sem reconstruir G2b/LAB02/G1d agora (diretriz do proprietário: suspender refinamentos e auditorias extensas).
