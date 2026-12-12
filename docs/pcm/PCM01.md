# PCM01 V1.0 — Protocolo de Continuidade Multinstância

O desenvolvimento de **A Coroa das Feras** alterna entre instâncias independentes do Claude Code. O repositório
GitHub é a **única fonte oficial** de conhecimento, código, evidência e estado. Nada pode depender da memória
privada de uma instância. O que não está no repositório não existe para a próxima.

- Repositório: https://github.com/joaogamesbr68-dot/a-coroa-das-feras- (público: nunca versionar segredo, dado pessoal ou material de terceiros)
- Branch de desenvolvimento: **`desenvolvimento`**. Todo trabalho acontece nela.
- `main`: linha estável. Recebe só fast-forward de `desenvolvimento` ao fechar um gate (ou por pedido do usuário). Nunca recebe commit direto.
- Instâncias: `instancia-A` (sessão que implantou o PCM01) e `instancia-B` (segunda). Use nomes estáveis; não reutilize o nome de outra.

## 1. Fontes de verdade (ordem de leitura na retomada)
1. `docs/pcm/CHECKPOINT.md`: estado exato, feito / em andamento / pendente, problemas, tentativas, próximo passo.
2. `docs/pcm/state.json`: o mesmo em forma de máquina (`tools/pcm.py status` lê daqui).
3. `docs/pcm/lock.json`: quem detém a posse da branch.
4. `CLAUDE.md`, `docs/HANDOFF.md`, `data/gate_status.json`, `docs/decisions.md`, `docs/lessons.md`, `data/tasks/*.json`.
5. `docs/pcm/AMBIENTE.md`: como reconstruir o ambiente.

## 2. Posse da branch (uma instância por vez)
A posse é uma trava otimista em `docs/pcm/lock.json`, publicada por push fast-forward. Quem publica primeiro vence.
```bash
.venv/bin/python tools/pcm.py status                       # 1) ver posse, gates e próximo passo
.venv/bin/python tools/pcm.py claim --instance instancia-B --task "QA-G1b + G3" --paths tools/ levels/ docs/ --hours 8
```
- `claim` exige árvore limpa e branch sincronizada (fast-forward). Exit 3 = outra instância detém a posse: **não trabalhe**; aguarde ou peça ao usuário. Exit 4 = corrida (push rejeitado): a trava local foi descartada; rode `status` de novo.
- A posse vale por `--hours` (padrão 8 h) e é renovada a cada `checkpoint`. Posse **expirada** só pode ser tomada com `--take-expired`, e isso fica registrado no histórico da trava. Antes de tomar, confira no GitHub se não há commits recentes da outra instância.
- Sem posse, a instância pode apenas ler, rodar verificações e escrever na sua pasta de rascunho fora do repositório.
- `--paths` declara os caminhos que a instância pretende editar. Subagentes continuam obrigados a contratos J3 (`data/tasks/*.json`) com caminhos exclusivos (`tools/kit.py task check`).

## 3. Checkpoints (sincronização preventiva)
Faça commit pequeno por etapa (regra do CLAUDE.md) e publique com:
```bash
.venv/bin/python tools/pcm.py checkpoint --instance instancia-B -m "G3: catálogo de inimigos" [--add-all]
```
`checkpoint` roda `verify --quick` nos arquivos do commit (segredos, e-mails, caminhos absolutos, JSON, > 20 MB), renova a posse e dá push.
**Publique obrigatoriamente**:
- após cada alteração significativa (ferramenta nova, sala nova, sistema novo);
- após cada auditoria ou revisão independente, inclusive se interrompida (salve a evidência parcial);
- após cada correção de achado e ao concluir uma tarefa ou gate;
- antes de qualquer operação longa (> 20 min), como download, solver longo ou subagente;
- no mínimo a cada ~45 min de trabalho contínuo, e sempre antes de encerrar a sessão.

Trabalho inacabado é publicado como **WIP** ("G3 (WIP): ..."), com o estado real no CHECKPOINT. Nunca é declarado concluído.

## 4. Encerramento de sessão (obrigatório)
1. Atualizar `docs/pcm/CHECKPOINT.md` e `docs/pcm/state.json`: o que foi feito, o que ficou pela metade, próximo comando executável, achados novos. Atualizar também `docs/HANDOFF.md` e `data/gate_status.json` se algum gate mudou.
2. `tools/pcm.py checkpoint ... -m "encerramento: <resumo>"`.
3. `tools/pcm.py release --instance <nome> --note "<próximo passo>"`.
Se a sessão cair sem liberar, a posse expira sozinha. A próxima instância usa `--take-expired` depois de conferir o GitHub.

## 5. Regras invioláveis
- **Nunca** `git push --force`, `--force-with-lease`, rebase de commits já publicados nem reescrita de histórico. Divergência se resolve com merge preservando os dois lados.
- **Nunca** versionar `.env`, tokens, credenciais, `.claude/settings.local.json`, `.venv/`, `game/.godot/`, cópias temporárias de revisores (`reports/qa/independent/*/tmp/clean*`) ou imagens de terceiros (BRV01).
- Status de gate só muda com evidência (comando + exit + log/captura). Revisão independente nunca é feita pelo autor. Aprovação humana nunca é simulada. Tudo isso continua valendo do CLAUDE.md.
- Decisões criativas homologadas (CA01–06, escopo VS01, Ditto como autoridade visual) não mudam por troca de instância.
- Conhecimento novo vai para o repositório na mesma sessão: decisão → `docs/decisions.md`, lição verificada → `docs/lessons.md`, estado → CHECKPOINT.

## 6. Verificação de integridade
`tools/pcm.py verify` confere:
- arquivos obrigatórios, 15 agentes, 40 skills com SKILL.md válido e a seção PCM01 no CLAUDE.md;
- .gitignore, ausência de segredos, e-mails pessoais e caminhos absolutos fora de `reports/`, e JSON válidos;
- `kit.py validate` e os testes unitários.

O teste de recuperação em clone limpo e seus resultados estão em `docs/pcm/transfer_report.md`.
