# Relatório de integridade da transferência — PCM01 V1.0

Data: 2026-12-12 · executado por: instancia-A · checkpoint: commit **`830704c38f39aea1b3d7b43e3584061db7cbebeb`** (branch `desenvolvimento`; tag não publicada, ver limitação 8)

## 1. Destino
- Repositório oficial: **https://github.com/joaogamesbr68-dot/a-coroa-das-feras-**. É **público**, da conta "João Games BR".
- Foi identificado por busca pública (`coroa das feras`): único resultado, dono `joaogamesbr68-dot`. Estava **vazio** (0 commits) antes da publicação, então nada foi sobrescrito.
- O acesso de escrita foi concedido pelo usuário durante a sessão. A primeira tentativa foi negada pelo proxy git (403, repositório fora do escopo da sessão).
- Branches:
  - `desenvolvimento`: trabalho, com posse controlada por `docs/pcm/lock.json`.
  - `main`: estável, só recebe fast-forward.
- Nenhum force push e nenhuma reescrita de histórico. Todos os pushes foram fast-forward.

## 2. Conteúdo migrado (pedido → onde está)
| Item pedido | Local no repositório |
|---|---|
| Projeto Godot e código-fonte | `game/` (project.godot, scripts tipados, loader, sistemas, testes, autopiloto) |
| Agentes e skills do estúdio | `.claude/agents/` (15) e `.claude/skills/` (40, cada uma com SKILL.md válido); `.claude/settings.json` neutro; nenhum hook configurado |
| CLAUDE.md e configurações compartilháveis | `CLAUDE.md` (com a seção PCM01), `.claude/settings.json`, `.gitignore` |
| Ferramentas | `tools/` (22 CLIs e scripts, entre eles `setup_env.sh` e `pcm.py`) e `tools/TOOLS_SPEC.md` |
| Documentação técnica e criativa | `docs/` (GDD, art bible, brief, production_plan, level_plan, decisions, lessons, HANDOFF, CONTINUIDADE, `docs/pcm/*`) |
| Recursos artísticos e referências autorizadas | `references/CA/CA01–06` (concept arts do usuário, homologadas); `art/boards/`; BRV01 só como catálogo e direção, **sem imagens de terceiros** |
| Testes, fixtures, logs e evidências | `tests/` (46 testes unitários, fixtures positivas e negativas, rotas, replays), `reports/` (logs G0–G3, traces, capturas, pranchas) |
| Histórico Git | todos os commits desde `e3bb2cb` (kit original) |
| Decisões, hipóteses e lições | `docs/decisions.md`, `docs/lessons.md` (L1–L9), `data/controller_params.json` (hipóteses), CHECKPOINT §10 |
| Trabalhos em andamento | G3 parcial (templates `levels/temple/`, `game/levels/temple/`), contratos `data/tasks/QA-G1b.json` e `QA-G2.json` (blocked, com motivo) |
| Resultados das auditorias independentes | `reports/qa/independent/G1_review.md` (QA-G1 FAIL); parciais de QA-G1b (56 arquivos) e QA-G2; triagem `docs/pcm/achados_G1b_parciais.md` |
| Pendências técnicas e estado real dos gates | `data/gate_status.json`, `docs/pcm/CHECKPOINT.md`, `docs/pcm/state.json` |

**Excluído de propósito** (.gitignore):
- `.venv/` e `game/.godot/`: regeneráveis.
- `out/` e `exports/`.
- Cópias completas do repositório criadas pelos revisores (`reports/qa/independent/*/tmp/clean*`): cerca de 67 MB, regeneráveis com `git archive`.
- Variantes das concept arts feitas pelo revisor (`tmp/r5`).
- Imagens BRV01 (material de terceiros).

## 3. Segurança e dados pessoais
Feita uma varredura de **todo o histórico** (`git log --all -p`) atrás de:
- tokens GitHub, OpenAI, AWS, Slack e Google;
- chaves privadas e `password=`;
- `GH_TOKEN` e e-mails pessoais.

**Nada encontrado.** Os commits usam a identidade neutra `ACF Studio (Claude Code) <acf-studio@localhost>`. Nenhum `.env`, `settings.local.json` ou credencial está versionado. O maior arquivo tem 3,6 MB (CA02). `tools/pcm.py verify` repete a varredura nos arquivos versionados, e `pcm checkpoint` a repete nos arquivos de cada commit.

## 4. Portabilidade
- **Caminhos absolutos:** nenhum fora de `reports/` (evidência histórica). A checagem é automática em `pcm verify`.
- **Godot:** `$GODOT` em todas as ferramentas (`acf_common.godot_bin()` e `${GODOT:-godot}` nos .sh); log de import em `$TMPDIR`.
- **Dependências Python** fixadas: `requirements.txt` com as diretas e `requirements.lock.txt` com o freeze completo.
- **`tools/setup_env.sh`:** cria o `.venv`, verifica libcairo, xvfb e fontes, e baixa o Godot 4.4.1-stable oficial verificando o SHA-512 do release e o SHA-256 do binário.
  - O caminho de download foi **testado** com `HOME`, `PATH` e `GODOT_HOME` isolados: baixou, validou os dois hashes e instalou.
  - O download dos export templates (`--with-templates`) ficou **NOT_RUN**: é grande e só serve no G7.
- **Nada depende da memória da instância.** O conhecimento da sessão foi gravado no CHECKPOINT §6 e §10, em `achados_G1b_parciais.md`, em decisions e em lessons.

## 5. Teste de recuperação em clone limpo
**Rodada 1** (clone do GitHub em 865c0ba) achou **2 defeitos reais**, já corrigidos em 30e9c56, e 1 erro de uso meu:
- `asset_sync verify` falhava: os templates T01–T08 nunca tinham sido sincronizados para `game/levels/temple/`. Depois da correção, os 8 carregam na engine (fumaça de 60 ticks, 8/8 REPLAY PASS).
- `pcm verify` acusava os literais de vazamento falsos do próprio teste. Agora eles são montados em tempo de execução.
- `world_validator` foi chamado sem o subcomando `check`. Era erro de uso meu, não defeito.

Log: `reports/qa/pcm01_recuperacao_rodada1.log`.

**Rodada 2**: clone **novo** do GitHub em `30e9c56d55e798f9b84dc761951d1793005bef30`, com 624 arquivos, 15 agentes, 40 skills e `.git` de 20 MB. Log: `reports/qa/pcm01_recuperacao_clone_limpo.log`.
| Comando | Exit | Tempo | Resultado |
|---|---|---|---|
| `git clone` + `checkout desenvolvimento` | 0 | 1 s | árvore idêntica ao publicado |
| `tools/setup_env.sh` (.venv novo) | 0 | 5 s | PASS ambiente (Godot com SHA-256 conferido) |
| `tools/pcm.py verify` (inclui kit validate e 46 testes) | 0 | 20 s | PASS |
| `tools/pcm.py status --offline` | 0 | 0 s | gates, posse e próximo passo legíveis |
| `kit validate` / `challenges lint` / `task check` | 0 | 0 s | PASS |
| `asset_sync.py verify` | 0 | 0 s | 26 arquivos, 0 problemas |
| `world_validator.py check data/world_graph.json` | 0 | 1 s | PASS |
| `tools/godot_test.sh` | 0 | 7 s | 6/6 (paridade do dungeon 200/200, PRNG, save) |
| `level_lab.py check levels/temple/T0*` | 0 | 0 s | 8/8 PASS |
| `level_lab.py replay-all` | 1 | 0 s | **esperado**: NOT_RUN, não há `*.route.json` versionadas (L3: 0 itens ≠ PASS). É o mesmo resultado esperado registrado no log G1b |
| `route_engine.py` (5 fixtures) | 0 | 79 s | 5/5 rotas na engine com replay gravado |
| `tools/g2_movement_run.sh` | 0 | 39 s | paridade 11/11, perfil medido |
| `combat_lab.py run` | 0 | 41 s | 14/14 |
| `dungeon_forge.py validate --count 200` | 0 | 105 s | 200/200 com salas verificadas |
| `git status --porcelain` após tudo | 0 | 0 s | **vazio**: perfis e relatórios regenerados idênticos byte a byte (determinismo) |

**Retomada simulada** só com o repositório:
- `pcm status` mostrou posse, gates, checkpoint e o próximo comando.
- CHECKPOINT §9 dá a sequência executável. Foi seguida até a linha de base: setup, verify, status e testes.

## 6. Simulação do protocolo de posse (duas instâncias)
Foi feita em espelho local (`git clone --bare` com `receive.denyNonFastForwards=true`) para não poluir o GitHub. Log: `reports/qa/pcm01_simulacao_posse.log`. Resultado: **11/11 conforme o esperado**.
| Caso | Exit |
|---|---|
| B reivindica com A detentor | 3 (negado) |
| A libera | 0 |
| B reivindica | 0 |
| A reivindica com B detentor | 3 |
| A faz checkpoint sem posse | 3 |
| B faz checkpoint de 1 arquivo | 0 |
| B libera | 0 |
| **Corrida A×B simultânea** | A=0, B=4 (push rejeitado, trava local descartada, sem force) |
| B reivindica posse expirada sem `--take-expired` | 3 |
| B reivindica com `--take-expired` | 0 (registrado `take_expired` no histórico) |
| Reivindicação com árvore suja | 3 |

## 7. Limitações registradas
1. O teste rodou no mesmo container (Ubuntu 24.04, mesmos pacotes apt). Em outra máquina, os pacotes de sistema (`libcairo2`, `xvfb`, `fonts-dejavu-core`) são **verificados**, não instalados, pelo `setup_env.sh`.
2. O binário Godot do teste foi o já instalado, com o mesmo SHA-256 do oficial. O caminho de download foi validado à parte. Os export templates não foram baixados (NOT_RUN, só para o G7).
3. Agentes e skills estão presentes e válidos. Não dá para garantir que outra versão do Claude Code os carregue igual (frontmatter e suporte a agentes). A concorrência de no máximo 3 subagentes continua imposta pelo CLAUDE.md, não por configuração.
4. Subagentes compartilham a cota da conta. As revisões QA-G1b e QA-G2 caíram por HTTP 429 e precisam ser relançadas. O G1 segue **FAIL** e há 9 divergências a confirmar (`docs/pcm/achados_G1b_parciais.md`).
5. O repositório é **público**: tudo o que for versionado fica visível. Concept arts CA01–06 incluídas por pedido do usuário ("referências autorizadas").
6. A segunda sessão precisa do repositório anexado com permissão de escrita (app Claude GitHub instalado em `joaogamesbr68-dot/a-coroa-das-feras-`).
7. A trava de posse é cooperativa: protege contra corrida e esquecimento, mas não impede um push manual de quem ignorar o protocolo. O GitHub não tem proteção de branch configurada por esta sessão.
8. O push da tag anotada `pcm01-checkpoint-1` foi recusado pelo proxy git do ambiente: `git push origin refs/tags/pcm01-checkpoint-1` retornou `RPC failed; HTTP 403`, em 4 tentativas. Push de branches funciona. É política do ambiente, então não houve nova tentativa. O checkpoint é referenciado pelo hash `830704c38f39aea1b3d7b43e3584061db7cbebeb`. O PCM01 não depende de tags. Se o usuário quiser a tag, pode criá-la pela interface do GitHub (Releases → nova tag em `830704c`).
