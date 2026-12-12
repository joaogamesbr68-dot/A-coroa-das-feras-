# Achados parciais da re-revisão QA-G1b — triagem do orquestrador (NÃO é parecer independente)

A revisão independente QA-G1b (contrato `data/tasks/QA-G1b.json`, base do commit 47e002a) foi **interrompida por
limite de uso da API (HTTP 429)** antes de escrever `review.md`. A evidência gravada pelo revisor está versionada e
intacta em `reports/qa/independent/G1b/`: 18 fixtures, 8 logs, rotas e JSONs do solver. As cópias limpas
(`tmp/clean*`) e as variantes de CA (`tmp/r5`) foram deixadas fora do repositório: as primeiras são regeneráveis
e as segundas são derivadas das concept arts.

Esta página só **lê os logs do revisor**. O orquestrador não confirmou os achados, não os corrigiu e não muda o status do
G1, que segue **FAIL** até haver parecer independente. Cabe ao próximo revisor confirmar cada item.

## Divergências registradas pelo revisor ("esperado" ≠ obtido)
| # | Fixture / caso | Log | Obtido | Esperado | Leitura do orquestrador (hipótese a confirmar) |
|---|---|---|---|---|---|
| D1 | NEG_QB_PLATE_ADJ_DOOR | 04, 06 | solver PASS; engine FAIL (preso em (3,2)) | FAIL | Porta de placa `latch:false` adjacente à placa fecha sobre o jogador ao sair da placa. O solver não modela; hoje é só regra de design em FORMAT.md. |
| D2 | NEG_QB_EXIT_ROOMCLEAR_FLAG (`clear.type=flag` + `exit.requires=room_clear`) | 04, 06 | solver PASS; engine FAIL (saída não dispara) | FAIL | A engine só **seta** a flag `room_clear` para clear enemies/boss (`world._update_room_clear`). Para clear flag/none, `is_clear()` funciona, mas `has_flag("room_clear")` nunca é verdadeiro. O solver produz room_clear para todos os tipos. **Divergência de semântica.** |
| D3 | NEG_QB_BRIDGE_ROOMCLEAR_NONE (`clear` ausente + ponte requer room_clear) | 04, 06 | solver PASS; engine FAIL | FAIL | Mesma causa de D2 (clear none). |
| D4 | NEG_QB_PORTAL_FLAG_NOLATCH (portal + clear por placa `by:any`, `latch:false`) | 04, 06 | solver PASS; engine FAIL (portal não dispara) | FAIL | O solver **trava** room_clear ao obtê-lo. Na engine, `is_clear()` para clear flag é `has_flag(p)`, que só vale com o jogador sobre a placa. **Divergência de trava.** |
| D5 | NEG_QB_FLYER_WALLED | 04, 06 | solver PASS (combate suposto); engine NOT_RUN (sem autopiloto de combate) | FAIL | `flyer` é tratado como sempre alcançável, mesmo emparedado (voa sobre água e espinhos, mas não atravessa paredes). |
| D6 | NEG_QB_SOCKET_SINGLE (sala com 1 socket; bloco pode trancar a volta) | 04 | solver PASS `states=-` | FAIL | **PASS vazio**: `solve_level` com 1 socket não gera nenhum par (nem ida nem volta) e devolve PASS. É a mesma classe da lição L3 (0 itens ≠ PASS). Ainda vale no `solve_level` atual (G3). |
| D7 | NEG_QB_KEY_2CELL_DOOR (chave atrás da própria porta de 2 células) | 04, 06 | solver FAIL (correto); engine **PASS** com rota manual | FAIL | Provável **bug da engine**: porta `requires_item` com `cells` deixa passar sem a chave, talvez pela 2ª célula ou pela coleta através da porta. Verificar `world_object.gd` `_gate_cells`/bloqueio. |
| D8 | R5 `v_flipv` (CA espelhada na vertical) | 08 | asset_forge verify PASS | FAIL | A guarda perceptual inclui só espelho **horizontal**. Falta o vertical. |
| D9 | R5 `v_crop90/75/50`, `v_rot90`, `v_atlas_nosidecar` | 08 | verify PASS | FAIL | O revisor anotou: "fora da cobertura declarada (risco aceito G5)". Registrar como limitação conhecida ou ampliar a guarda (recorte e rotação) antes do G5. |

## Confirmações registradas pelo revisor (sem divergência)
- `01_engine_clone_limpo.log`: `godot_test.sh` 6/6 em clone limpo; a sonda antiga sem `--import` trava (exit 124, esperado); `--only` inexistente → NOT_RUN exit 1.
- `02_kit_unittests.log`: kit validate/lint/task e os testes unitários passam.
- `03_level_lab_achados.log`: todos os negativos NEG_QA_* e NEG_* reprovam e todos os POS_* passam. As reconstruções QB_R57–R60 também reprovam (B1–B3 e R1 corrigidos).
- `05_asset_sync_engine_prep.log`: órfãos detectados (R13 corrigido).
- `07_route_engine_oficial.log`: route_engine 5/5 PASS e contraprova dos negativos na engine.
- `08_R5_referencias.log`: RGBA, JPEG, cinza, brilho e atlas com sidecar reprovam (R5 corrigido para essas transformações).

## Impacto nos templates do templo (G3)
- **D2/D3/D4 não afetam os templates atuais**. Nenhum T0x usa `requires: room_clear` em saída ou ponte. Os sockets trancados usam `room.is_clear()`. T01/T02/T04 usam clear por flag de **alavanca não alternável, placa travante e selo** (todas permanentes). T06 usa clear boss, que seta room_clear.
- **D6 afeta a validação de salas**: um template com 1 socket passaria vazio. Hoje todos têm 3–4 sockets.
- **D1 e D7** devem virar teste nas salas G4 que usarem portas de placa ou de chave.

## Próximos passos
1. Nova revisão independente QA-G1b, completa, partindo destes artefatos mas reproduzindo tudo.
2. Remediação **G1c**, com teste de regressão por item:
   - alinhar `room_clear` entre solver e engine (setar/travar na engine para clear flag/none, ou mudar o solver e documentar em FORMAT.md);
   - reprovar PASS vazio de `solve_level` com menos de 2 sockets e sem objetivo;
   - modelar a porta que fecha sobre o jogador (D1);
   - corrigir a porta de chave de 2 células na engine (D7);
   - tratar voador emparedado (D5);
   - adicionar o espelho vertical à guarda (D8) e decidir sobre recorte e rotação (D9).
3. Revisão independente da G1c, que é a condição para G1 = PASS.
