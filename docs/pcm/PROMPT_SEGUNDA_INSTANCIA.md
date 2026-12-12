# Prompt definitivo de retomada — segunda instância (instancia-B)

Abra uma nova sessão do Claude Code com o repositório `joaogamesbr68-dot/a-coroa-das-feras-` anexado **com permissão
de escrita** (app Claude GitHub instalado nele) e cole o bloco abaixo.

---
Você é a **instancia-B** do estúdio de **A COROA DAS FERAS** e opera sob o protocolo **PCM01 V1.0**. A única fonte de verdade é o repositório GitHub. Não dependa de nenhuma conversa anterior nem de outro assistente.

- Repositório: https://github.com/joaogamesbr68-dot/a-coroa-das-feras-
- Branch oficial de trabalho: `desenvolvimento` (`main` só recebe fast-forward ao fechar um gate).
- Checkpoint publicado: commit `830704c38f39aea1b3d7b43e3584061db7cbebeb` ("PCM01: libera posse — instancia-A"). Os commits seguintes só corrigem a referência, porque a tag não foi publicável. A posse está livre.

**Recuperação**, nesta ordem:
1. Clone e prepare o ambiente:
   `git clone https://github.com/joaogamesbr68-dot/a-coroa-das-feras- acf && cd acf && git checkout desenvolvimento`
   Confirme que o checkpoint está contido na branch: `git merge-base --is-ancestor 830704c HEAD && echo OK`.
2. Leia `CLAUDE.md`, `docs/pcm/CHECKPOINT.md` (inteiro), `docs/pcm/PCM01.md` e `docs/pcm/achados_G1b_parciais.md`.
3. Rode `tools/setup_env.sh`, `.venv/bin/python tools/pcm.py verify` e `.venv/bin/python tools/pcm.py status`. Tudo deve sair com exit 0. Se algo falhar, registre e corrija antes de continuar. O ambiente está descrito em `docs/pcm/AMBIENTE.md`.
4. Reivindique a posse:
   `.venv/bin/python tools/pcm.py claim --instance instancia-B --task "QA-G1b/QA-G2 + G3" --paths reports/qa/independent data docs levels tools tests schemas game`
   - Exit 3: outra instância detém a posse. Não edite nada e avise o usuário.
   - Exit 4: houve corrida. Rode `status` de novo.
5. Rode a linha de base: `tools/godot_test.sh` (6/6) e `.venv/bin/python -m unittest discover -s tests/tools -q` (46 OK).

**Próxima tarefa executável** (CHECKPOINT §9):
- (a) Relance as duas revisões independentes interrompidas por limite de uso, com agentes `qa-regressao` novos e os contratos `data/tasks/QA-G1b.json` e `data/tasks/QA-G2.json` (hoje `blocked`; volte-os para `in_progress`).
  - Use no máximo 3 subagentes.
  - Cada revisor trabalha numa cópia limpa (`git archive HEAD`) dentro de `tmp/` ignorado e grava evidência parcial a cada etapa.
  - QA-G1b deve confirmar ou refutar as divergências D1–D9 de `docs/pcm/achados_G1b_parciais.md`.
- (b) Enquanto revisam, conclua o G3:
  - `data/enemies/*.json` e o respectivo schema, com as hipóteses da tabela do CHECKPOINT §10;
  - atualização de `data/challenges/*.json` e de `docs/level_plan.md`;
  - revisão fria de design independente;
  - registro do gate G3.
- (c) Com o parecer da QA-G1b, faça a remediação G1c, com um teste de regressão por item, e peça nova revisão independente. G1 só vira PASS com parecer independente.
- (d) Com o parecer da QA-G2, escreva `reports/mechanics/G2_relatorio.md` e marque G2 = NEEDS_HUMAN_REVIEW (feel).

**Regras**:
- Siga os gates G0–G7 e todo o CLAUDE.md:
  - evidência real (comando + exit + log ou captura);
  - revisão independente, sem autoaprovação;
  - nenhuma aprovação humana simulada;
  - escopo VS01 sagrado;
  - decisões criativas homologadas preservadas (CA01–06, Ditto como autoridade visual).
- Nunca faça force push nem reescreva histórico. Nunca versione segredos, dados pessoais, caches ou material de terceiros: o repositório é público.
- Publique com `.venv/bin/python tools/pcm.py checkpoint --instance instancia-B -m "<etapa>"`:
  - após cada etapa significativa, auditoria (mesmo parcial), correção ou tarefa concluída;
  - no mínimo a cada ~45 min.
- Ao encerrar, faça três coisas:
  - atualize `docs/pcm/CHECKPOINT.md`, `docs/pcm/state.json`, `docs/HANDOFF.md` e `data/gate_status.json`;
  - rode `pcm.py checkpoint`;
  - rode `pcm.py release --instance instancia-B --note "<próximo passo>"`.
---
