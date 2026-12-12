# QA-G2 — Revisão técnica independente (qa-regressao)

**Status: CONCLUÍDA — veredito técnico: FAIL (remediável).** Reprodução: PASS. Cobertura/oráculo da suíte: FAIL. O feel fica para revisão humana (NEEDS_HUMAN_REVIEW).
Revisor novo, relançamento de 2026-12-12, commit do contrato `2729776`. Contrato: `data/tasks/QA-G2.json`. Posse: somente `reports/qa/independent/G2/`.

Objeto: laboratório de movimento e combate do G2 (simulação float64 na engine e modelo Python de referência).
Não corrigi produção. Toda mutação foi feita em cópias descartáveis `tmp/clean_raw/m_*` (ignoradas pelo git).

## 0. Setup e cópia limpa
- `git archive 2729776` → `tmp/clean/` (ignorado pelo git). Segunda cópia intocada em `tmp/clean_raw/pristine/`, para diffs e como origem das mutações. O `.venv` da cópia é um symlink para `/home/user/acf/.venv` (Python 3.13.18). Godot 4.4.1.stable.official.49a5bc7b6. Log: `logs/00_setup.log` (exit 0).
- No início da revisão, os arquivos do G2 em HEAD (`5444b6e`) eram idênticos aos do commit do contrato. Durante a revisão o orquestrador passou a ter alterações não commitadas em `game/` e `tools/` (fora da minha posse). **Este parecer vale para `2729776`.**
- A tentativa anterior (interrompida) foi arquivada sem uso como evidência: `logs/tentativa_anterior/` e `tmp/clean_raw/tentativa_anterior/`. Tudo abaixo foi reexecutado por mim.

## 1. Reexecução: paridade/medição (g2_movement_run.sh)
- `tools/g2_movement_run.sh` na cópia limpa → **exit 0**: 11/11 `REPLAY PASS`, 11/11 `parity PASS max_diff=0.000000`, `G2 movement fails=0`, em 38 s. Log: `logs/01_movement_run.log`.

## 2. Reexecução: combat_lab
- `.venv/bin/python tools/combat_lab.py run` na cópia limpa → **exit 0**, 14/14 PASS, em 41 s. Log: `logs/03_combat_run.log`.
- `combat_lab.py scenarios`, regenerado numa pasta separada, deu os mesmos 14 replays versionados (`diff -r` exit 0). Log: `logs/04_combat_vs_oficial.log`.

## 3. Comparação com logs oficiais e mechanics_profile.json
- Os replays de `tests/routes/lab` regenerados são iguais aos versionados.
- Os 22 traces (`reports/mechanics/traces/*.csv`) são **idênticos byte a byte** aos do commit.
- O `data/mechanics_profile.json` regravado pelo `measure` é idêntico ao versionado. Log: `logs/02_movement_vs_oficial.log`.
- Linhas de resultado: idênticas às de `reports/mechanics/g2_movement.log`, com uma exceção.
  - Aqui sai `PASS sync: 26 arquivos`; no oficial, `18 arquivos`.
  - Conclusão: o log oficial foi gerado numa árvore anterior ao commit (antes dos 8 templates do G3). Ver A10.
- combat_lab: linhas PASS idênticas às de `g2_combat.log`. A pasta `reports/mechanics/combat/` inteira, inclusive `combat_lab.json`, é idêntica à do commit.
- Capturas: `tools/g2_captures.sh` → exit 0, `G2 captures fails=0`, em 36 s. As 4 pranchas regeneradas são **idênticas byte a byte** às oficiais (0 pixels diferentes). Log: `logs/07_captures_run.log`.
- Determinismo reproduzido na mesma máquina e build (Linux, Godot 4.4.1). Determinismo entre plataformas: **não testado** (e não é alegado).

## 4. Testes de mutação
Harness: `logs/mut_run.sh <ID>` copia o commit intocado e aplica a mutação com `logs/mut_apply.py`. O aplicador aborta se o trecho original não ocorrer exatamente o número esperado de vezes. Em seguida roda as **duas suítes oficiais** e grava `logs/10_mut_<ID>.log`. Resumo: `logs/10_mut_resumo.txt`.

| ID | Mutação | movement | combat | Resultado |
|---|---|---|---|---|
| P2_iframes6 | `dodge_iframes` 12→6 | 0 | **1** (spikes_dodge_iframes hurts=1) | **DETECTADA** |
| P3_kb36 | `slash1.knockback_px` 20→36 (reverte a decisão) | 0 | **1** (combo_edge 1 hit) | **DETECTADA** |
| E1_engine_nudge3 | quina 4→3 px/tick só na engine | **1** (paridade corner/corridor) | 0 | **DETECTADA** |
| E2_engine_nolatch | latch de hitstop desligado | 0 | **1** (combo_hits 1 hit) | **DETECTADA** |
| E3b_hitstop0 | hitstop 3→0 | 0 | **1** (single_hit frozen=0) | **DETECTADA** |
| E6_engine_lunge26 | avanço do slash1 2,4→2,6 só na engine | **1** (paridade attack_*) | 0 | **DETECTADA** |
| M1_model_nudge3 | quina 4→3 só no modelo | **1** (paridade) | 0 | **DETECTADA** |
| P1_speed300 | `speed` 320→300 | 0 | 1 (combo_edge) | detectada **por acaso**: o replay versionado foi posicionado com 320 px/s. Com os cenários regenerados (fluxo normal de ajuste): **14/14, exit 0** (`logs/11_P1_regen_cenarios.log`) |
| P5_rootcd420 | `root_cooldown_frames` 360→420 | 0 | 1 (power_cooldown) | detectada **por acaso**: o replay deriva de 360. Regenerado: **14/14, exit 0** (`logs/11_P5_regen_cenarios.log`) |
| P6_reach200 | `slash1.reach_px` 100→200 | 0 | 1 (single_hit **2 alvos**) | detectada **por acaso**: `out_of_reach` passou |
| **P4_collider70** | `collider` [36,28]→[70,28] | 0 | 0 | **SOBREVIVEU**: `corridor_1tile_passed: False`, `PASS measure` |
| **B1_both_no_corner** | quina assistida desligada na engine **e** no modelo | 0 | 0 | **SOBREVIVEU**: `corner_slide_passed: False`, `corridor_1tile_passed: False`, `PASS measure` |
| **B2_both_dodge_latency1** | esquiva perde o 1º quadro no aperto (engine e modelo) | 0 | 0 | **SOBREVIVEU**: `dodge_input_latency: 1` |
| E3_hitstop2 | hitstop 3→2 | 0 | 0 | **SOBREVIVEU** (`hitstop_frames: 2`, asserção `>= 2`) |
| E4_dead150 | espera em DEAD 90→150 (+1 s) | 0 | 0 | **SOBREVIVEU** (`death_to_control_s: 2.58`) |
| E5_iframes_lt | i-frames `<=`→`<` (11 quadros) | 0 | 0 | **SOBREVIVEU** |
| E8_engine_dt_eps | DT 1/60→1/60,000001 só na engine | 0 | 0 | **SOBREVIVEU**: 12 linhas do corner_slide mudam na 4ª casa, `max_diff=0.000100` = tol (`logs/12_E8_precisao.log`) |
| E9_root_radius600 | raio da Insígnia 120→600 | 0 | 0 | **SOBREVIVEU**: `root_boss` enraíza dummy_a/dummy_b e passa |
| M2_model_facing | limiar de facing do modelo 0,2→0,6 | 0 | 0 | **SOBREVIVEU**: `facing8` diverge em 92/92 ticks de walk_half (`logs/13_M2_facing.log`) |
| P6b_reach150 | `slash1.reach_px` 100→150 (+50%) | 0 | 0 | **SOBREVIVEU** |
| P7_rootdur30 | `root_power_frames` 90→30 (1,5 s→0,5 s) | 0 | 0 | **SOBREVIVEU** |

**Totais (21):** 7 detectadas de forma robusta, 3 detectadas por acaso e **11 sobreviventes**, que são lacunas.
Para B1 e P4 rodei também o resto da pirâmide nas cópias mutadas: `tools/godot_test.sh` deu **6/6, exit 0** e `unittest discover tests/tools` deu **46/46 OK, exit 0**. Controle na cópia limpa: os mesmos resultados. Ou seja, nada no repositório detecta essas duas mutações (`logs/14_piramide_B1_P4.log`; o pytest não está instalado e os testes são unittest).

## 5. Capturas abertas
Abri (Read) as 6 imagens de `reports/mechanics/captures/`, idênticas às do repo (sha256).
- As 4 pranchas foram regeneradas por mim com o mesmo resultado byte a byte (§3).
- As 2 telas cheias (`g2_lab01_*`) não têm comando de geração versionado. Nenhum script referencia esses nomes.

| Captura | O que mostra | Sustenta a legenda/perfil? |
|---|---|---|
| `g2_combo_sheet.png` (combo_hits, t10–43, passo 3) | arco do golpe 1 em t16 com flash no alvo; pose idêntica de t16 a t19 (hitstop); recuo do alvo em t22; startup em t28–31; arco do golpe 2 em t34–40 com flash; alvo empurrado em t43 | **Sim, coerente** com os hits em t16/t33 do combat_lab. O passo de 3 ticks não permite ver o hitstop de 3 quadros nem o tick exato t33; só o trace prova. |
| `g2_dodge_spikes_sheet.png` (spikes_dodge_iframes, t75–97, passo 2) | herói em esquiva (círculo da capa) sobre a coluna de espinhos em t75–81, já além em t83, de volta a NORMAL em t93; sem piscar nem recuo | **Parcial**: coerente com "sem dano", mas a prancha começa em t75. O início da esquiva (t70) e a entrada nos espinhos (t71) ficam de fora, e não há indicação visual de i-frames. A prova é o combat_lab (`hurts=0`). |
| `g2_root_sheet.png` (root_minor, t8–48, passo 4) | explosão a ~72 px à frente do herói (t12); anel crescendo até ~120 px (t24); raízes em `dummy_a` e `dummy_b` | **Sim** para "enraíza menores". O raio efetivo do código é 120 px **+ hurt_r (26)**, ou seja, 146 px até o centro; o anel desenhado mostra 120. O chefe não aparece nesta prancha. A duração da raiz (1,5 s) não é visível nem medida. |
| `g2_corner_sheet.png` (corner_slide, t276–296, passo 2) | herói correndo à direita e atravessando a abertura de 1 tile; avanço ~5,3 px/tick constante | **Parcial**: mostra a passagem, mas "invade 6 px" e o empurrão de 4 px/tick não são legíveis nesse zoom. Conferi no trace (§6). |
| `g2_lab01_layers.png` | LAB01 inteiro: 4 células de espinhos, saída (▶), 3 dummies, água, paredes | Sim. É a evidência da lição L7. |
| `g2_lab01_full_t16.png` | LAB01 inteiro em t16, com golpe acertando | **Desatualizada/enganosa**: **não mostra os espinhos nem a saída ▶** que existem no nível (compare com `layers`). É o "antes" do defeito L7, mas está na pasta de evidências do G2 sem rótulo de "antes". Ver A9. |

Não há vídeo. O plano de produção pede "vídeo/captura real" no G2; existem capturas reais (pranchas), não vídeo. O feel é revisão humana.

## 6. Conclusões do perfil × evidência
Legenda:
- **Medido**: há trace ou evento real da engine, reexecutado por mim.
- **Guardado**: alguma suíte sai com exit≠0 se o valor ou a propriedade regredir (§4).

Verificações próprias: nos traces, `logs/05_verificacoes_trace.log`; sonda de morte, `logs/06_probe_morte_controle.log`.

| Conclusão | Valor afirmado | Medido? | Guardado? | Parecer |
|---|---|---|---|---|
| Velocidade | 320 px/s (cardinal e diagonal), 160 px/s a 50% | Sim (walk_right/diag/half) | **Não** (P1 regenerado passa) | Sustentada pela medição; sem oráculo. |
| Aceleração | 8 quadros até 320 | Sim (+40 px/s por tick = 2400 px/s²) | Não | Sustentada. |
| Parada | 15,667 px / 7 quadros | Sim (320→0 em 7 ticks, −46,67/tick) | Não | Sustentada. |
| Diagonal normalizada | true | Sim | **Não**: um `false` ainda gera `PASS measure` | Sustentada. O booleano não é asserção. |
| Esquiva | 160 px, 24 quadros | Sim (6,667 px/tick × 24; os +3,3 px de deslize pós-esquiva não entram) | Não | Sustentada. Nota: `dodge_distance` é lido numa janela fixa (`índice 9 + P["dodge_frames"]`); em B2 informa 153,333 px, embora a esquiva percorra 160 (A12). |
| 1º quadro no aperto (decisão) | `dodge_input_latency` 0 | Sim | **Não** (B2: latência 1, exit 0 nas duas suítes) | Medida hoje, sem guarda (A2). |
| i-frames | 12 quadros (`source: code`) | Indireto: em `spikes_dodge_late` o dano ocorre em st_t 13 (= 12 + 1) | **Parcial**: os cenários só delimitam a faixa **[10, 20]** (pés sobre os espinhos em st_t 2–10 sem dano; no late, sobre os espinhos em st_t 8–21 com dano). P2 (6) é detectada; E5 (11) sobrevive | O valor 12 é consistente, mas o teste não o fixa (A6). |
| Cooldown da esquiva | 36 | Indireto: aperto em t31 recusado, em t51 aceito | Só a faixa (20, 40] | Coerente. |
| Combo | 2 golpes, 38 quadros; golpe 1 = 22 | Sim (traces sem alvo) e combat_lab (hits em t16/t33, dano 2 no finalizador) | Hits e janelas: sim (E2, E3b). Duração total: não | Sustentada. |
| Alcance | `attack_reach` 100 (`source: code`, "aplicado pela engine") | combo_edge acerta no alcance máximo (pés a 134–138 px; acerto só no último quadro ativo) | Limite inferior: sim (3,3 px a mais já erra). **Limite superior: não** (P6b +50% passa; `out_of_reach` está a ~228 px) | **`attack_reach` não é lido por nenhum código**; a engine usa `attacks[i].reach_px`. A frase "aplicado pela engine" é falsa (A5). |
| Hitstop | 3 quadros após acerto | Sim (single_hit: 3 quadros congelados) | Só `>= 2` (E3 sobrevive; E3b é detectada) | Medido, com asserção frouxa (A6). |
| Latch no hitstop (decisão) | aperto durante o hitstop não se perde | Sim (o 2º aperto do combo_hits cai em t17, dentro do hitstop t17–19) | **Sim** (E2) | Sustentada e guardada. |
| knockback slash1 (decisão) | 20 px | Sim (combo_edge) | **Sim** (P3) | Sustentada e guardada. Feel: humano. |
| Morte → controle | 95 quadros = 1,58 s (combat_lab) | **Mal medido**: 95 quadros vão da morte à *reentrada* (evento `enter`, ainda dentro da transição). Na sonda com direcional segurado, o 1º movimento só ocorre em t146, ou seja, **112 quadros = 1,87 s** (fade-in de 16 + 1) | **Não** (E4: +1 s passa) | O número publicado subestima em ~18% e não tem asserção (A3). |
| Raiz (Insígnia) | enraíza menores no raio de 120 px e não chefes; 1,5 s; cooldown de 6 s | Sim: root_minor (2 menores) e root_boss (chefe a ~54 px do ponto, não enraizado); bloqueio sem Insígnia; cooldown | Chefe e bloqueio: sim. **Raio e duração: não** (E9, P7). Cooldown só relativo ao parâmetro (P5 regenerado passa) | O raio efetivo é 146 px até o centro. A duração de 1,5 s **não tem medição** (A4). |
| Quina assistida (decisão) | ≤ 4 px/tick, impulso preservado, invasão 6–10 px | Sim: empurrão de 4,0 px/tick (corner em t283–284; corridor em t104–106); vx/vy = 320 mantidos; invasão de 6,333 / 9,511 px | Só pela paridade com o modelo (E1, M1). **Com os dois regredidos: não** (B1) | Sustentada hoje, guarda frágil (A1). Feel: o avanço no eixo do movimento é **nulo por 1 tick (corner, t284) e por 2 ticks (corridor, t105–106)** apesar de v preservado (A11). |
| Colisor em corredor de 1 tile | 36×28 atravessa abertura de 1 tile desalinhado | Sim (`corridor_1tile_passed: true`) | **Não** (P4: `False` com exit 0) | Sustentada hoje; **falso PASS possível** (A1). |
| Paridade "exata / bit a bit" (decisions.md) | engine × modelo idênticos | Só até 4 casas decimais (CSV `%.4f`, tol 1e-4), em x, y, vx, vy e state | Desvio < 5e-5 é invisível (E8); `facing8` não é comparado (M2) | "Bit a bit" é exagero (A8). O replay engine×engine, esse sim, é idêntico byte a byte. |

## 7. Achados
| ID | Sev. | Achado | Reprodução (1 linha) | Comportamento esperado |
|---|---|---|---|---|
| A1 | **ALTA** | **Falso PASS na suíte de movimento.** `movement_lab measure` não tem nenhuma asserção, e `g2_movement_run.sh` aprova com os requisitos centrais do G2 (corredor de 1 tile, quina assistida) em `false`. A lição L6 ("asserção de invasão (overlap) no trace. Verificado") não corresponde ao código. | `logs/mut_run.sh B1_both_no_corner` (ou `P4_collider70`) → `corner_slide_passed: False` / `corridor_1tile_passed: False`, `PASS measure`, `G2 movement fails=0`, exit 0. Pirâmide inteira também verde (`logs/14_piramide_B1_P4.log`). | Exit≠0 quando um booleano de requisito é false ou quando invasão, velocidade etc. saem da tolerância registrada. |
| A2 | MÉDIA | A decisão "1º quadro no tick do aperto" (decisions.md, que cita `dodge_input_latency=0` como prova) não tem guarda. | `logs/mut_run.sh B2_both_dodge_latency1` → `dodge_input_latency: 1`, exit 0/0. | Latência ≠ 0 deve reprovar. |
| A3 | MÉDIA | **A métrica de morte→controle está errada** e não tem guarda: 95 quadros (1,58 s) medem morte→`enter`. O controle real volta em 112 quadros (1,87 s). | Replay death_respawn com ESQUERDA segurada a partir do tick 100 → 1º movimento em t146, morte em t34 (`logs/06_probe_morte_controle.log`); `E4_dead150` passa com 2,58 s. | Medir até o 1º tick com controle e verificar contra um limite registrado. |
| A4 | MÉDIA | Insígnia: raio (120 px) e duração (1,5 s, GDD) sem medição nem asserção; `root_boss` não confere menores fora do raio. | `E9_root_radius600` → root_boss enraíza dummy_a/dummy_b a ~335–394 px e passa; `P7_rootdur30` passa. | Um alvo menor fora do raio não é enraizado; duração medida em ticks. |
| A5 | BAIXA | O alcance não tem teste negativo perto do limite, e `attack_reach` (100) é um parâmetro morto que o perfil diz "aplicado pela engine". | `P6b_reach150` → 14/14 e 11/11; `grep -rn --include=*.gd attack_reach game/` → exit 1, nenhuma ocorrência (`logs/15_attack_reach_grep.log`). | Alvo logo além do alcance → 0 hits; remover o campo morto ou passar a usá-lo. |
| A6 | BAIXA | Asserções frouxas: hitstop `>= 2` (o valor é 3); i-frames delimitados só em [10, 20] (o valor é 12). | `E3_hitstop2` e `E5_iframes_lt` → exit 0/0. | Igualdade (ou faixa estreita registrada) para hitstop e i-frames. |
| A7 | BAIXA | Valores de locomoção e de cooldown sem oráculo de valor. As detecções de P1/P5 vêm de replays congelados; com os cenários regenerados, tudo passa. | `logs/11_P1_regen_cenarios.log`, `logs/11_P5_regen_cenarios.log` → 14/14, exit 0. | Registrar valores-alvo e tolerância do G2 e comparar o perfil medido com eles. |
| A8 | BAIXA | A paridade é a 1e-4, não "exata/bit a bit"; `compare` ignora `facing8`. | `E8_engine_dt_eps` (12 linhas diferentes, `max_diff=0.000100`, PASS); `M2_model_facing` (92/92 ticks divergentes, PASS). | Comparar em precisão total (`%.17g` ou hex) e incluir `facing8`, ou corrigir a alegação. |
| A9 | BAIXA | `captures/g2_lab01_full_t16.png` está desatualizada (sem espinhos nem saída), sem rótulo e sem gerador; pode enganar a revisão humana. | Abrir ao lado de `g2_lab01_layers.png`. | Regenerar, ou rotular como "antes (L7)". |
| A10 | INFO | `reports/mechanics/g2_movement.log` oficial não é do commit (`sync: 18` contra `26 arquivos`). | `logs/02_movement_vs_oficial.log`. | Regenerar o log no commit do gate. |
| A11 | INFO (feel) | Na quina, v é preservado, mas o avanço fica nulo por 1–2 ticks; as pranchas não mostram isso. | `logs/05_verificacoes_trace.log` (corner t283–284; corridor t104–106). | Decisão humana de feel. |
| A12 | INFO | `dodge_distance` depende do parâmetro que pretende medir (janela fixa a partir do aperto). | B2 → 153,333 px com esquiva real de 160. | Medir pelo evento de fim da esquiva. |
| A13 | INFO | `tools/TOOLS_SPEC.md` descreve `combat_lab measure/replay`; o implementado é `scenarios/run`. | Ler a linha 6 do TOOLS_SPEC. | Alinhar a especificação. |

## 8. Veredito técnico
**FAIL técnico (remediável).** O feel fica para revisão humana.

- **Reprodução: PASS.** Paridade 11/11 (exit 0), combat_lab 14/14 (exit 0) e capturas (exit 0) foram reexecutados em cópia limpa do `2729776`. Traces, perfil, `combat_lab.json` e pranchas saíram idênticos byte a byte aos versionados.
- **Comportamento atual: correto.** Não encontrei defeito funcional de gameplay. As afirmações de velocidade, aceleração, parada, esquiva, combo, hitstop, latch, knockback, raiz (menor sim, chefe não) e corredor são verdadeiras no build atual, com uma exceção: a métrica de morte→controle está errada (A3).
- **Cobertura/oráculo: FAIL.**
  - O exit 0 da suíte do G2 não prova as conclusões do próprio G2. Demonstrei por mutação um **falso PASS** nos requisitos centrais (corredor de 1 tile e quina assistida, A1).
  - 11 de 21 mutações sobrevivem, inclusive contra uma decisão registrada (A2).
  - Pelas regras do estúdio (L1: falso PASS é o pior defeito de um validador; "PASS só com evidência"), o G2 não pode ser marcado PASS técnico.

Com A1–A4 corrigidos, reexecute as mutações sobreviventes com `logs/mut_run.sh <ID>`: B1, P4, B2, E4, E9, P7, E3, E5, P6b, E8 e M2. Elas devem passar a falhar. Depois disso, o status-alvo é NEEDS_HUMAN_REVIEW.

## 9. Pendências
- **Humano (feel):** knockback de 20 px; micro-parada na quina (A11); esquiva sem sinal visual de i-frames; hitstop de 3 quadros; morte→controle de 1,87 s. Esses pontos são NEEDS_HUMAN_REVIEW e não se resolvem com testes.
- **Não testado:** determinismo entre plataformas; entrada ao vivo de teclado e gamepad (só replay); vídeo; duração da raiz (sem cenário).
- A árvore do orquestrador tem alterações não commitadas em `game/systems/world.gd`, `game/loader/room.gd`, `tools/asset_sync.py` etc. Elas não foram revisadas; a suíte e as mutações devem ser repetidas no próximo commit do gate.
- Observação: os testes de engine gravam em `user://` (`test_save.json`), diretório compartilhado entre cópias e o repo. Execuções concorrentes de revisor e orquestrador podem interferir. Não causou falha aqui.
- O commit `2729776` versiona sobras da tentativa anterior em `reports/qa/independent/G2/tmp/official/` (89 arquivos) e `tmp/pristine/` (9, cópias de `game/`, `data/` e `tools/`), porque só `tmp/clean/` é ignorado. Mantive-os intactos (git status limpo); cabe ao orquestrador decidir se remove essas cópias de código de produção sob `reports/`.
- As cópias descartáveis `tmp/clean*` (~570 MB, ignoradas pelo git) podem ser apagadas; as que importam (`m_B1_both_no_corner`, `m_P4_collider70`) são recriadas com `logs/mut_run.sh`.

## Arquivos
- Relatório: `reports/qa/independent/G2/review.md`
- Logs (todos com comando e exit real): `logs/00_setup.log` … `logs/15_attack_reach_grep.log`, `logs/10_mut_*.log`, `logs/10_mut_resumo.txt`
- Harness de mutação: `logs/mut_run.sh`, `logs/mut_apply.py`
