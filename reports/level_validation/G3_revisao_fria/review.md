# REV-G3 — Revisão fria de design do G3 (A Coroa das Feras, VS01)

**Status: CONCLUÍDO. Veredito G3 (design): FAIL.** Há 2 achados BLOQUEANTE G3. Ambos se corrigem com decisão e dados, sem sala nova e sem ampliar o escopo. Os demais achados ficam para o G4 ou são notas.

- Revisor: validador-de-fases, em sessão separada, sem autoria de nenhum artefato revisado. Contrato: `data/tasks/REV-G3.json`.
- Skills aplicadas: level-composition-pacing e core-loop-design.
- Versão lida: o contrato cita a9bd300 e o HEAD é d273bc5, que só acrescenta o contrato. `git diff 3fae3f6..HEAD -- levels/temple` está vazio, então a evidência de solve (`temple_solve.log`, commit 3fae3f6) vale para os templates atuais. Não há mudança local em `levels/`, `data/`, `docs/` ou `tools/`.
- Esta revisão não alterou nada de produção. Tudo o que foi escrito está nesta pasta.

---

## 0. Método e evidência aberta

| O quê | Comando / arquivo | Resultado |
|---|---|---|
| Pranchas abertas e inspecionadas | `reports/level_validation/temple/temple_templates.png`, `temple_templates_flip.png` | lidas sala a sala (ver §3) |
| Escala real 1920 px (64 px/tile) | `tools/level_lab.py preview levels/temple/T0{2,3,7}.lvl.json --scale 64 --out reports/level_validation/G3_revisao_fria/T0x_escala_real.png` | exit 0 ×3; imagens nesta pasta, abertas |
| Check estrutural | `tools/level_lab.py check levels/temple/T0X.lvl.json` (X=1..8) | exit 0 ×8, PASS |
| Métricas | `tools/level_metrics.py measure levels/temple/T0*.lvl.json` | exit 0 |
| Fuga por ataque | `tools/enemy_catalog.py table` | exit 0 |
| Distribuição de ordens e lados de entrada (200 seeds) | `scripts/entries.py`, que chama `dungeon_forge.generate` sem validar salas e não roda o forge de 200 | exit 0; reproduz exatamente as 12 ordens e as contagens de `dungeon_200_rooms.json` |
| Passos por socket de entrada | `scripts/steps.py` (BFS 4-vizinhos, com e sem flip) | exit 0 |
| Aggro × entradas reais | `scripts/aggro.py` | exit 0 |
| Sensibilidade de fuga (esquiva real, reação 15/18/20 q) | `scripts/sens.py`, usando o trace `reports/mechanics/traces/dodge_open.engine.csv` (esquiva linear de 6,67 px/q por 24 q) | exit 0 |
| Log consolidado | `reports/level_validation/G3_revisao_fria/revisao_comandos.log` | 14 comandos, todos com exit 0 |
| Evidência do autor lida | `temple/solve/temple_solve.log` e `T0x.json`, `dungeon_200_rooms.log/.json`, `enemy_catalog_lint.json`, `challenges_check.json`, `world.json` | todos PASS; leitura crítica abaixo |

Não executado: dungeon_forge 200 seeds (o contrato manda usar a evidência existente), engine, combat_lab e playtest. Por isso, combate e sensação continuam como hipótese (G4/G7).

---

## 1. Veredito

**FAIL no G3 de design.** A estrutura está sólida:
- 8/8 salas passam no check e no solver em todos os pares de sockets, com e sem flip.
- 200/200 seeds passam, com negativos que reprovam.
- O grafo do mundo passa, e a Insígnia só sai na libertação.
- Há uma ideia por sala em 6 das 8 salas.
- A Cerva segue o GDD.
- Os papéis dos inimigos são distintos e as telegrafias têm sinal visual e sonoro.
- Nada fora do escopo da VS01.

O G3, porém, também entrega a **ordem e o ritmo** do templo e o **catálogo de desafios**, e nesses dois pontos há dois buracos que o G4 herdaria:

1. **B1. Não existe política de falha barata no templo.** O catálogo promete um retorno ("T05 ou entrada do templo") que a ordem e os dados não sustentam.
2. **B2. Não existe plano de introdução de inimigos e perigos.** As duas salas "combine" (T03/T07) são, em todas as seeds, a primeira aparição de pelo menos um elemento. Em cada seed, a VS01 mostra no máximo 3 dos 4 inimigos comuns do GDD.

A §8 lista o que basta para virar PASS.

---

## 2. Achados

| ID | Classe | Achado (uma linha) |
|---|---|---|
| B1 | **BLOQUEANTE G3** | Morrer em T03/T07 não volta para dentro do templo: não há checkpoint antes do combate, e o de T05 exige interação e pode ser pulado antes do chefe. O catálogo afirma o contrário. |
| B2 | **BLOQUEANTE G3** | Nenhum artefato introduz javali, broto, mariposa, guardião ou espinhos antes do templo. As salas "combine" são estreias, e T03/T07 exclusivas escondem 2 dos 4 inimigos do GDD por seed. |
| R1 | RECOMENDAÇÃO G4 | O lint de fuga soma a esquiva inteira ao andar da janela. Pisão da Cerva a partir do centro: "esquiva para fora" dá −50 px (o lint diz +62). A fuga real é só por i-frames, com janela de 7 q. |
| R2 | RECOMENDAÇÃO G4 | Reação de 15 q é otimista para público geral. Com 20 q, andar deixa de bastar contra broto, cadeia do Javali-Cerne e slam do guardião. |
| R3 | RECOMENDAÇÃO G4 | A mira que rastreia até travar (javali trava no quadro 30 de 36) não está modelada nos dados nem no lint. |
| R4 | RECOMENDAÇÃO G4 | `reach_px` não bate com velocidade × quadros ativos: Cerva 960 contra 512, Javali-Cerne 1152 contra 600, broto 128 contra 38. |
| R5 | RECOMENDAÇÃO G4 | Distância mínima de spawn (5) é menor que o aggro (6 e 7). Pela entrada S, boar_b em T03 e moth_b em T07 atacam na porta. |
| R6 | RECOMENDAÇÃO G4 | Ficha de agressão com projétil em voo está indefinida. Falta testar o pior caso de 2 fichas (investidas cruzadas, esporo + slam). |
| R7 | RECOMENDAÇÃO G4 | Guardião sem taxa de giro: "flanquear" não é garantido, e a janela vulnerável de 50 q mal comporta reaproximar + combo de 38 q. |
| R8 | RECOMENDAÇÃO G4 | Os espinhos de T03 são contornáveis sem custo. São ruído ou uma 2ª ideia. A interação inimigo × espinho não está definida. |
| R9 | RECOMENDAÇÃO G4 | T07: falta definir se as raízes bloqueiam o voo da mariposa. Os nichos em U (14–15,13), a 2 tiles da entrada S, e (14–15,3) são cantos onde o slam só se evita com i-frames. |
| R10 | RECOMENDAÇÃO G4 | Contrato de flags divergente: `insignia_passagem` no grafo, `insignia`/`guardian_freed` na engine, `@cerva_libertada` no catálogo. |
| R11 | RECOMENDAÇÃO G4 | `steps_from_entry` só mede a partir da entrada S, mas T02–T06 são entradas por E/W em 55–62% das seeds. |
| R12 | RECOMENDAÇÃO G4 | T08 não é segredo: a porta é idêntica e destrava junto com a saída real. A recompensa (`seeds`) não tem efeito. |
| R13 | RECOMENDAÇÃO G4 | Regra opcional "T03/T07 não logo após T01". No formato 1·3·2·2·1·4 (47 seeds) vêm 3 salas calmas antes do chefe. Medir no playtest. |
| R14 | RECOMENDAÇÃO G4 | O Javali-Cerne (1º chefe) tem a menor folga a pé do catálogo (+13 px). A investida da Cerva tem +81 px: a curva de leitura de investida está invertida. |
| N1 | NOTA | T02 está rotulada "reinforce", mas é a estreia de "empurrar". T04 antes de T02 é aceitável. |
| N2 | NOTA | Variantes do catálogo com semântica confusa (test = mastery = T04; mastery do guardião = M01, que é anterior). |
| N3 | NOTA | A regra "T01 antes de T02/T04" é redundante, porque T01 é fixa em 1º. |
| N4 | NOTA | A curva tem só 3 formatos e intensidade estimada, não medida. A estimativa de 10–13 min do templo parece alta (~8–10). |
| N5 | NOTA | Sala de 1088 px em viewport de 1080: a câmera rola 8 px, mas o template declara `camera.mode: fixed`. O HUD sobrepõe a linha 1. |
| N6 | NOTA | Os nomes divergem do GDD, e o guardião é "comum" no GDD mas "elite" não enraizável nos dados. |
| N7 | NOTA | A fase 2 da Cerva ("linhas em dobro, count 6") está só em `notes`, não em dado estruturado. |
| N8 | NOTA | As raízes de cenário (T07) podem se confundir com os portões de raízes da Insígnia na revisita (arte G5). |
| N9 | NOTA | O grafo do mundo não modela o portal T06→B01, que é o retorno real. |
| N10 | NOTA | `temple_solve.log` mostra 6 dos 12 pares por sala; os JSON estão completos. |
| N11 | NOTA | Processo: G1 está em FAIL aguardando re-revisão e G2 está sem aprovação humana de sensação. As hipóteses dos inimigos dependem desse perfil. |

---

## 3. Templates T01–T08

Coordenadas em tiles (x, y), sem flip. O flip espelha x' = 29 − x. Os lados de entrada e saída vêm de `scripts/entries.py`, sobre as 200 seeds. Nenhuma sala é entrada por N, porque o caminho só avança para N/E/W.

### T01 Vestíbulo — teach / switch_intro — intensidade 1
- **Função cumprida.** A entrada é sempre pelo S (200/200, por construção do gerador), então o desenho "alavanca no eixo da entrada" é garantido. A alavanca fica em (14,5), a 10 passos da entrada S, emoldurada pelas colunatas (9–10,3–4) e (19–20,3–4). Há uma ideia só, sem perigo e sem texto obrigatório. É ensino pelo design bem feito.
- **Riscos:** a saída é E/W em 124/200 seeds (N em 76), então o jogador precisa perceber que um socket lateral destravou. O catálogo já prevê som e brilho; no G4, verificar que o socket que abriu chama atenção mesmo com o olhar na alavanca. Não há risco de softlock.
- **Leitura a 1920×1080:** é boa. A sala é ampla e vazia (398 tiles de piso para 1 objeto), o que cabe num vestíbulo.

### T02 Câmara de pressão — "reinforce" / block_plate — intensidade 2
- **Na prática é a estreia de "empurrar"** (ver N1). O próprio catálogo diz `variants.intro = T02`, e nenhum outro desafio usa bloco.
- **Geometria:**
  - bolsão nas colunas 10–19 × linhas 4–11, com entrada em L pelo corredor (9–11,13) que vira em (11,12);
  - placa travante em (18,5);
  - blocos em (16,6) e (13,8);
  - resets em (10,11), dentro, e (7,13), fora.
- **Solução e dificuldade:** a solução mínima tem 3 empurrões com o bloco em (16,6): 2× para leste a partir de (15,6) e 1× para norte a partir de (18,7). Ou norte e depois 2× leste. Dois blocos para uma placa é redundância que perdoa, o que é bom para uma estreia. A placa fica visível de qualquer entrada (câmera da sala inteira).
- **Riscos:**
  - a boca do L fica escondida atrás do toco (9–12,14) para quem entra pelo S: é preciso contornar pelo oeste;
  - entrando pelo lado oposto ao L (E sem flip ou W com flip), a placa fica a 48 passos (R11);
  - um bloco empurrado para (11,13) entope o L, e `reset_out` cobre esse caso.

  Os negativos de T02 existem. Softlock coberto.
- **Leitura:** o corredor do L tem 1 tile e o herói tem 128 px (2 tiles de sprite). A colisão de 36×28 passa (medido no G2), mas a oclusão visual vai para o G5.

### T03 Galeria de espinhos — combine / mixed_encounter — intensidade 3 (105 seeds)
- **Função não comprovada como "combine"** (B2):
  - os espinhos (14 células) só existem aqui em toda a VS01;
  - o broto só aparece aqui (`used_in: [T03]`);
  - o javali comum só aparece aqui. M01 antecipa a investida, mas com o Javali-Cerne, o chefe.

  A sala combina elementos que o jogador nunca viu isolados.
- **Uma ideia?** Os espinhos ficam em (6,7–9) e (23,7–9), sobre a nave, e nos vãos (7–8,4), (21–22,4), (7–8,12) e (21–22,12). Todos são contornáveis sem custo:
  - a nave tem as linhas 5–11 livres, e as faixas de espinho cobrem só as linhas 7–9;
  - os vãos têm alternativas sempre livres nas colunas 1–2, 13–16 e 27–28.

  Na escala real (`T03_escala_real.png`), os espinhos se leem como decoração perigosa, não como parte da luta: ruído, ou 2ª ideia se ficarem relevantes (R8). O título promete uma "galeria de espinhos" que a jogabilidade não entrega.
- **Ensino pela entrada:** entrando por E/W (67/105), a faixa de espinhos fica no eixo do socket, a 6 tiles, com inimigos a 9–10 tiles. É um bom lugar para ver o ciclo, mas o boar_a (10,6) entra em aggro (6 tiles) quando o herói chega aos espinhos. Entrando pelo S (38/105), o boar_b (19,10) está a Chebyshev 5 da porta, dentro do aggro de 6 (R5).
- **Softlock:** nenhum. O socket de entrada continua aberto, e o solver supõe o combate (validar no G4).

### T04 Ponte do santuário — twist / switch_bridge — intensidade 2
- **Função cumprida.** A alavanca, que no T01 abria portas, aqui ergue a ponte; quem abre as portas é o selo. A torção é limpa e de uma ideia só.
- **Geometria:** fosso em anel (colunas 7–8 e 21–22, linhas 3–4 e 12–13), ilha nas colunas 9–20 × linhas 5–11, selo em (14,8), ponte nas células (14–15,3–4) e alavanca em (26,14), que vira (3,14) com flip.
- **Pontos fortes:**
  - alavanca não alternável (NEG_T04_TOGGLE_TRAP reprova a versão alternável), então não prende o jogador na ilha;
  - selo inalcançável com a ponte baixada (medido);
  - saída N em 89 seeds, logo ao lado da ponte: o retorno é natural.
- **Riscos:**
  - a ponte fica a cerca de 12 tiles da alavanca, fora do foco do jogador no momento do clique. O "cabo/corrente ligando alavanca e ponte" do catálogo é obrigatório, não enfeite; no G4, conferir se a mudança é percebida;
  - entrando pelo lado oposto à alavanca, ela fica a 32 passos (R11), o que é aceitável.

### T05 Recanto de repouso — rest / checkpoint — intensidade 1
- **Função cumprida.** A sala é calma, com espelho d'água (12–17,5–6), checkpoint em (14,8) e placa de humor em (11,8). O checkpoint fica no eixo dos trajetos S→N e W↔E; como é sólido, o jogador esbarra nele.
- **Risco (parte de B1):** o checkpoint exige interagir ("Descansar", `world_object.gd`), e a sala tem `clear: none`, com todos os sockets abertos. Quem passa direto e morre em T06 volta ao último checkpoint tocado, fora do templo. "Perto da entrada (7 passos)" só vale pela entrada S; por E/W, que são 113/200 seeds, são 14–15 passos (R11).

### T06 Santuário da Cerva — boss / guardian — intensidade 4
- **Função cumprida e coerente com o GDD:** 3 padrões (investida, pisão, linhas de raízes), 2 fases (24→12 HP; pausas 70–90 q → 50 q), transição invulnerável de 90 q, libertação (`defeat: liberate`) que não se enraíza.
- **Arena:** octogonal, quadrado livre de 12, pilares em (7–8,4–5), (21–22,4–5), (7–8,11–12) e (21–22,11–12), Cerva em (14,7) e portal em (14–15,4) depois da libertação. Entrando por E/W (125/200), o herói chega a 13–14 tiles da Cerva, com tempo para ler a introdução.
- **Riscos:**
  - pisão em contato só se evita com i-frames, numa janela de 7 q (R1);
  - alcance da investida incoerente com os dados (R4);
  - pilar ocultando telegrafia (já listado no catálogo; G5);
  - a política de morte depende de B1.
- **Softlock:** o portal é provado pelo solver (4 entradas → portal) e há o negativo NEG_T06_PORTAL_WALLED.

### T07 Sala alternativa de raízes — combine / mixed_encounter — intensidade 3 (95 seeds)
- **Função não comprovada (B2):** mariposa e guardião estreiam juntos. O guardião é o único inimigo com regra própria (frente blindada de 120°, 2 fichas, flanco ou após o golpe) e nunca é apresentado isolado.
- **Geometria:** o texto fala em "três faixas de raízes", mas na escala real (`T07_escala_real.png`) são 6 tufos e 2 "copos" em U no eixo central, (13–16,3–5) e (13–16,11–13). Na prática funcionam como pilares de cobertura, e isso está bem para a ideia "cobertura contra o tiro".
- **Riscos:**
  - o nicho (14–15,13) abre para a entrada S, a 2 tiles do spawn (14,15). É um beco em que o slam do guardião (raio de 96 px) só se evita com i-frames, numa janela de 5 q (R9);
  - pela entrada S, a mariposa moth_b (20,11) está a 6,4 tiles, dentro do aggro de 7 (R5);
  - a mariposa "atravessa raízes baixas", e falta dizer se as raízes de T07 são baixas (R9).
- **Softlock:** o solver trata voadores como alcançáveis. A sala depende de a mariposa poder ser encurralada; hoje é factível (todo tile de raiz é vizinho de piso, e a espada alcança 100 px), mas a IA de manter distância de 4–6 tiles precisa de limite. G4.

### T08 Câmara de oferendas — secret / optional_chest — intensidade 1
- **Função parcialmente cumprida.** A sala existe em 200/200 seeds, entrada por S (86), E (57) ou W (57). É oval, sem perigo, com o baú em (14,3) a 12–20 passos, e é retornável (solver objetivo+retorno; NEG_T08_CHEST_WALLED).
- **Riscos (R12):**
  - não é secreta: o socket do anfitrião destrava com o mesmo `room_clear` da saída real e tem a mesma forma, então o jogador vê duas portas iguais e pode tomar o desvio pelo caminho;
  - a recompensa (`item: seeds`) só gera um aviso na tela e uma flag ("agricultor *pode* reagir no G4"), o que é fraco diante do pilar "mundo persistente".

---

## 4. Ordem por seed e curva de intensidade

As regras estão em `data/dungeon_blueprint.json`:
- T01 é sempre a 1ª;
- T05 vem sempre logo antes de T06;
- as posições 2–4 são uma permutação de {T02, T04, T03|T07}.

Isso dá 6 × 2 = 12 ordens. Reproduzido (`scripts/entries.py`):

| Medida | Seeds |
|---|---|
| Combate na posição 2 (logo após T01) · curva 1·3·2·2·1·4 | 47 |
| Combate na posição 3 · curva 1·2·3·2·1·4 | 74 |
| Combate na posição 4 (logo antes do descanso) · curva 1·2·2·3·1·4 | 79 |
| T04 antes de T02 | 96 |
| T04 logo após T01 | 76 |
| T03 / T07 | 105 / 95 |
| T08 anfitriã: T04 / T02 / T07 / T03 | 69 / 63 / 36 / 32 |

**T04 (twist) antes de T02 (reinforce): aceitável.** T04 só depende de T01 (a alavanca). T02 não reforça a alavanca: ela estreia outro verbo, empurrar (N1). A sequência T01→T04 é ensinar→torcer com uma única exposição. Isso basta aqui porque a torção é visível (selo brilhante na ilha, ponte recolhida à vista) e não pune: a alavanca não alterna e não há perigo. Uma regra "T02 antes de T04" daria o arco alavanca → placa (mesma família de interruptor) → torção, mas cortaria as ordens de 12 para 6. **Não recomendo agora.** Basta corrigir o rótulo de T02 e verificar no playtest do G4 se a torção é percebida como torção.

**Combate logo após T01 (47 seeds): aceitável só depois de B2.** O argumento do `level_plan §3` ("combate já foi ensinado no bosque e no M01") hoje não tem lastro em dado algum: nenhum inimigo comum está em B01, e M01 é um chefe. Com B2 resolvido, a ordem fica defensável. Ainda assim, o formato 1·3·2·2·1·4 deixa a sala de combate a 3 salas do chefe e encadeia 3 salas calmas antes dele, e o "descanso" após dois puzzles não alivia tensão nenhuma. **R13:** regra opcional "T03/T07 nas posições 3–4", que dá 8 ordens (4 permutações × 2 alternativas). Mantém o puzzle como identidade de abertura do templo, aproxima o último combate do chefe (o catálogo diz que a luta com a Cerva supõe telegrafias já exercitadas) e preserva variedade. Adotar se o playtest confirmar a calha plana. Não é bloqueante.

**Curva em geral:** termina sempre em descanso (1) e chefe (4), com uma única sala de combate por seed, e nunca há dois encontros iguais seguidos. A faixa é estreita (1–4) e só há 3 formatos (N4). Os valores são o campo `difficulty` do autor, não medida. Para a VS01 é suficiente.

---

## 5. Catálogo de desafios

**O que está bom:**
- 8 desafios presos às salas;
- `challenges_check.json` PASS, com a geometria medida igual à do template (o teste de deriva existe);
- os riscos estão nomeados e cada um tem mitigação e negativo;
- as pistas de leitura são concretas;
- o status é honesto (TEMPLATE_VALIDADO para navegação; engine e playtest NOT_RUN; root_gate PLANEJADO).

**Problemas:**
- `mixed_encounter`:
  - `checkpoint_policy` diz "T05 ou entrada do templo", mas T05 nunca precede T03/T07 (200/200) e não existe checkpoint de entrada (B1);
  - `prerequisites: []` numa sala "combine" (B2);
  - as variantes intro T03 / test T07 estão em salas que nunca coexistem (B2).
- `guardian`: `checkpoint_policy` "morte volta a T05" não está garantido (B1). `variants.mastery = M01` aponta para uma sala anterior, ou seja, invertida (N2).
- `block_plate`: catálogo e plano o tratam como estreia, e o blueprint como "reinforce" (N1).
- `switch_intro`: test e mastery são ambos T04 (N2).
- `checkpoint`: "perto da entrada" só vale pelo S (R11).
- `optional_chest`: a recompensa não tem efeito (R12).
- `root_gate`: as variantes ("isolado / com obstáculo / combinado") são genéricas, mas o status é PLANEJADO e a sala é do G4, então está aceitável.

---

## 6. Inimigos e regras de encontro

**O que está bom:**
- Papéis distintos:
  - investidor (javali);
  - pressão curta (broto);
  - zoneadora à distância (mariposa);
  - tanque blindado (guardião);
  - mini-chefe de investida encadeada (Javali-Cerne);
  - chefe com 3 padrões (Cerva).
- Silhuetas e telegrafias têm sinal visual e sonoro.
- `contact_damage 0`.
- Fichas: T03 custa 3 e T07 custa 4, com no máximo 2 atacando ao mesmo tempo.
- Inimigos básicos caem com 1 combo (combo = 1 + 2 de dano); guardião com 2; Javali-Cerne com ~5; Cerva com 8.
- Raiz: 90 q de efeito e 360 q de recarga (1,5 s / 6 s, como no GDD). Só pega básicos; chefe e mini-chefe são imunes, como o GDD pede.
- Lint PASS. O único aviso é que M01 ainda não existe.

**Justiça: "nenhum ataque inevitável" se sustenta, mas a evidência é otimista em alguns pontos** (`scripts/sens.py`, sobre o herói medido no G2):

| Ataque | Folga a pé (reação 15 / 20 q) | Esquiva para fora, real (lint) | Por i-frames |
|---|---|---|---|
| Javali: investida | +49 / +22 px | +98 (+209) | — |
| Javali-Cerne: 2ª/3ª investida (30 q) | **+13 / −14** | +54 (+173) | — |
| Cerva: investida | +81 / +54 | +114 (+241) | — |
| Cerva: pisão, herói no centro | — | **−50 (+62)** | janela de 7 q |
| Cerva: linhas de raízes | +115 / +89 | — | — |
| Mariposa: esporo | +61 / +34 | +110 (+221) | — |
| Broto: salto | **+17 / −10** | +62 (+177) | janela de 7 q |
| Guardião: slam | **+25 / −2** | — | janela de 5 q |

- **R1:** o lint conta andar durante toda a janela *e* os 160 px da esquiva, mas a esquiva leva 24 q. O pisão a partir do centro não se escapa "para fora". A partir do contato com o corpo da Cerva (≥ 54 px do centro), a fuga para fora fica em cerca de +4 px. Na prática, o pisão é um teste de i-frames com janela de 7 q (~117 ms): o único uso obrigatório da esquiva na VS01, sem ensino garantido antes. É justo para um chefe, mas a decisão registrada se apoiou numa folga de +62 px que não existe. Mudança esperada no G4: corrigir o modelo e escolher conscientemente uma de duas saídas:
  - dar ao pisão uma folga para fora de ≥ ~30 px (telegrafia de 46–48 q ou raio de ~160 px);
  - manter o teste de timing e oferecer i-frames maiores na assistência opcional (o brief prevê "assistência opcional").
- **R2:** 15 q (~250 ms) é tempo de reação simples. Escolher a direção de fuga custa mais. Com 20 q, broto, cadeia do Javali-Cerne e slam do guardião passam a exigir esquiva. Sugestão: análise de sensibilidade no lint e telegrafias de 36 q para broto e cadeia, ainda dentro da faixa básica de 18–36 q.
- **R3, R4, R5, R6, R7:** ver a tabela da §2. São dados a completar ou corrigir antes do combat_lab.
- **R14:** a investida encadeada do Javali-Cerne, que é o *primeiro* chefe, é a mais apertada do catálogo. A leitura de investida fica mais difícil antes do templo do que no chefe final.
- **Coerência com o GDD:**
  - Cerva: 3 padrões, 2 fases e libertação, OK;
  - "raiz só em menores", OK para chefes. O guardião é "comum" no GDD e "elite" não enraizável nos dados, coberto pela decisão "raiz só em básicos" (N6);
  - os nomes divergem do GDD (N6).
- **As hipóteses numéricas são plausíveis para o herói medido?** Em ordem de grandeza, sim:
  - herói a 320 px/s, investidas de 520–640 px/s;
  - telegrafias de 0,5–0,8 s em chefes;
  - 5 de HP contra 1 de dano por golpe.

  As margens finas (broto, cadeia do Javali-Cerne e slam do guardião, todas abaixo de 25 px) e o pisão dependem de reação otimista ou de timing. Medir no combat_lab e em playtest humano antes de fixar.

---

## 7. Coerência com brief, GDD e escopo VS01

- **Loop de sessão (core-loop-design):** vila → bosque → M01 → templo → libertação → Insígnia → portal para B01 → P01. O grafo cobre esse caminho, e `world.json` dá PASS: P01 bloqueado antes e alcançável depois, recompensa só na libertação. A promessa (P01 visível na 1ª passagem) e o pagamento (Insígnia abre P01; javalis enraizáveis no retorno) estão planejados. O portal T06→B01 não está no grafo (N9).
- **Loop de minutos:** explorar, combater, resolver e achar recompensa estão presentes no templo. A recompensa intermediária é fraca (T08, R12), e a única melhoria de HP está em B02, no bosque. Para a VS01 isso é aceitável.
- **Escopo:** 8 salas-base, 6 obrigatórias (T03/T07 alternativas) e T08 opcional, como no GDD. Mini-chefe, Cerva, 4 inimigos comuns no catálogo, nada de R2–R5, coop, crafting ou economia. Nada fora do escopo. **Falta para o G3:** o plano de introdução dos inimigos (B2) e a política de retorno do templo (B1). O resto do que falta (greybox do mundo, scripts de inimigos, replay na engine) é do G4 e está listado no `level_plan §6`.
- **Linguagem de leitura (referência The Swords of Ditto, só leitura):** salas de uma tela, estado das portas legível, objetivo visível já da entrada e telegrafias marcadas no chão. T01, T02, T04, T05 e T06 seguem essa linguagem. T03 a contradiz com espinhos que não importam (R8), e T08 com uma porta opcional idêntica à porta do caminho (R12). Nada foi copiado.

---

## 8. Condição para o G3 virar PASS

As duas correções são de decisão e dados. Nenhuma exige sala nova.

1. **B1. Decidir e registrar em `docs/decisions.md` o ponto de retorno do templo.** Uma proposta reversível:
   - checkpoint automático ao entrar no templo (entrada de T01, ou ao sair de M01 com `miniboss_clear`);
   - `cp_recanto` ativado automaticamente ao entrar em T05, ou entrada de T06 destravada só com o checkpoint ativo.

   Depois, corrigir `checkpoint_policy` em `mixed_encounter` e `guardian`. Se um template mudar (por exemplo, checkpoint em T01), rodar de novo `level_lab solve` nessa sala e o `dungeon_forge validate --count 200`.
2. **B2. Escrever no `level_plan`/mundo onde cada elemento é apresentado isolado antes do templo.** Por exemplo:
   - B01: encontros de um tipo só com javali, broto e mariposa;
   - guardião isolado num trecho de ruína do B01 ou na aproximação a M01;
   - espinhos num trecho seguro do B01, ou retirados de T03 (ver R8).

   Depois, atualizar `used_in`, fazer `mixed_encounter.prerequisites` apontar para esses encontros e corrigir as variantes. Se a escolha for outra (por exemplo, T03 e T07 ambas obrigatórias, ou aceitar estreias no templo), é decisão criativa e de escopo: registrar e ajustar a função das salas.
3. Rodar de novo `tools/level_metrics.py challenges`, `tools/enemy_catalog.py lint` e `tools/world_validator.py check`, e anexar os logs. Bastam o autor e uma checagem desta revisão (ou outra sessão independente) sobre o delta.

As recomendações R1–R14 não impedem o G3. Devem entrar como tarefas do G4, com R1, R5 e R9 primeiro, porque afetam a justiça na primeira passagem.

---

## 9. Reprodução

```
.venv/bin/python reports/level_validation/G3_revisao_fria/scripts/entries.py   # ordens, posição do combate, lados de entrada
python3 reports/level_validation/G3_revisao_fria/scripts/steps.py              # passos por socket (com e sem flip)
python3 reports/level_validation/G3_revisao_fria/scripts/aggro.py              # inimigos em aggro nas entradas reais
python3 reports/level_validation/G3_revisao_fria/scripts/sens.py               # fuga com esquiva real e reação 15/18/20 q
.venv/bin/python tools/enemy_catalog.py table
.venv/bin/python tools/level_lab.py check levels/temple/T0X.lvl.json
.venv/bin/python tools/level_metrics.py measure levels/temple/T0*.lvl.json
```

Saída completa com os exit codes em `reports/level_validation/G3_revisao_fria/revisao_comandos.log`.
