# Guia: como adotar uma referência artística e aplicá-la ao jogo inteiro

> Documento de processo, independente de jogo, engine ou estilo. Nasceu do projeto **Bota-Abaixo** (party game 2D em Godot), em que uma referência no espírito de *Ultimate Chicken Horse* (formas chapadas, tons pastel, papel recortado, personagens carismáticos) foi destilada num padrão visual aplicado a personagens, cenários, itens, efeitos, interface, logotipo e menus. Use-o como receita em outro projeto, com outra referência.

---

## 0. A ideia central em 5 frases
1. **Uma referência não se copia, se decompõe**: você extrai a *gramática* (forma, borda, cor, sombra, textura, proporção, composição), não o *conteúdo* (personagens, logos, cenários).
2. **A gramática vira regras com números** (espessura, raio, paleta, quantos tons de sombra, contraste entre camadas), escritas num documento único.
3. **As regras viram código**: uma pequena biblioteca de primitivas de desenho que *todos* os elementos usam. A consistência passa a ser garantida pela construção, não pela disciplina.
4. **Uma peça-âncora** (geralmente o personagem principal) é refeita até ficar indistinguível do estilo da referência, numa **comparação lado a lado**, e só então o estilo é propagado para o resto.
5. **Tudo é validado em contexto** (captura da tela real do jogo, não peças soltas sobre fundo neutro) e por um **revisor independente** que não produziu a arte.

---

## 1. Visão geral do processo

| Fase | O que acontece | Saída |
|---|---|---|
| 1. Coleta | Reunir e registrar as referências, com origem e uso | pasta `referencias/` + tabela de uso |
| 2. Decomposição | Separar o estilo em eixos visuais; decidir o que pegar de cada imagem | tabela “pegar / onde usar / não copiar” |
| 3. Regras | Transformar observações em regras mensuráveis e tokens de cor | documento de estilo (bíblia de arte) |
| 4. Ferramenta | Codificar as regras em primitivas reutilizáveis + pipeline de renderização | biblioteca de estilo + script de render |
| 5. Peça-âncora | Produzir o elemento mais importante e iterar contra a referência | comparação lado a lado aprovada |
| 6. Propagação | Aplicar a mesma gramática a cada família de elementos, numa ordem definida | kits de personagens, cenário, itens, efeitos, UI |
| 7. Validação | Captura da tela real, legibilidade, revisão independente | capturas + lista de ajustes |
| 8. Governança | Skill, agentes, posse de pastas, registro de decisões | estilo estável ao longo do projeto |

As fases 5 → 7 são um laço: cada família nova passa por “produzir → comparar → corrigir (até 3 rodadas) → validar em contexto”.

---

## 2. Fase 1: Coletar e registrar as referências

**Procedimento**
1. Guarde as imagens no repositório (`docs/referencias/refN_<nome>.png`). A IA precisa conseguir **abrir e olhar** as imagens a cada tarefa de arte; descrições em texto não bastam.
2. Crie `docs/referencias/LEIA.md` com uma tabela: arquivo · origem · **usar para** (que parte do jogo essa imagem orienta).
3. Escreva no topo a regra de originalidade: *copiar traço, formas, cores e efeitos; nunca personagens, emblemas, logotipos, nomes ou cenários exatos.*

**Lição importante do Bota-Abaixo**
- O projeto começou com **quatro referências de jogos diferentes**, uma por aspecto (blocos de um, explosões de outro, céu de um terceiro, carisma dos personagens de *Ultimate Chicken Horse*). O resultado ficou coerente só em parte: cada aspecto “puxava” para um jogo.
- O estilo **estabilizou** quando o usuário enviou **duas imagens próprias e coesas** (um cenário e uma prancha de personagens, ambos no mesmo estilo chapado e pastel). Elas viraram a **referência canônica**, e as outras passaram a ser secundárias.
- **Recomendação:** quanto antes houver **uma referência canônica** (uma imagem, ou um pequeno conjunto do *mesmo* estilo), melhor. Se o usuário só tem referências de vários jogos, proponha montar (ou pedir) uma “prancha-alvo”: um mock de como o próprio jogo deveria parecer.

**Hierarquia de referências (registre na tabela)**
- **Canônica**: define o estilo; ganha em qualquer conflito.
- **Secundária**: orienta um aspecto que a canônica não mostra (ex.: explosões, noite, água).
- **Inspiração de carisma ou tom**: não dita formas nem cores, só “a sensação” (expressões exageradas, acessórios engraçados).

---

## 3. Fase 2: Decompor a referência em gramática visual

Olhe a referência canônica e descreva-a em cada eixo abaixo. Para cada eixo, responda **o que se vê**, com números estimados quando possível, e **onde isso vale no jogo**.

| Eixo | Perguntas |
|---|---|
| **Forma** | Geométrica ou orgânica? Cantos retos ou arredondados (raio relativo)? Formas “gordinhas” ou finas? Simetria? |
| **Borda / contorno** | Tem contorno? De que cor (preto, cor escura do próprio objeto, nenhum)? Espessura relativa ao tamanho? Borda limpa ou irregular (papel rasgado, traço tremido)? |
| **Cor** | Saturação geral, temperatura (quente/fria), quantas cores principais, cor de fundo, o que é a cor mais forte da tela |
| **Sombreamento** | Chapado (1 tom), em degraus ou degradê? Para onde puxa a sombra (escurecer com roxo, azul, marrom)? Há brilho/realce? De que forma? |
| **Textura** | Lisa, granulada, giz, aquarela, tinta, papel, ruído? Regular ou aleatória? |
| **Proporção de personagem** | Tamanho da cabeça em relação ao corpo, espessura de membros, olhos (tamanho, forma), mãos/pés |
| **Expressão e carisma** | Exagero, poses, acessórios, humor |
| **Composição e profundidade** | Quantas camadas de fundo? O fundo é mais claro e dessaturado? Elementos distantes viram silhueta? |
| **Efeitos** | Poeira, explosão, brilho, partículas: forma, cor, duração |
| **Tipografia** | Arredondada, manuscrita, serifada? Tem borda? É tratada como objeto do mundo (recorte, placa)? |
| **Materiais de interface** | Painéis parecem papel, madeira, metal, vidro? Botões têm volume? |
| **Movimento** | A animação é por quadros, por partes (cut-out) ou procedural? Squash & stretch? |

**Saída:** uma tabela “pegar / onde usar / **não** copiar”. Exemplo genérico:

| Referência | Pegar | Onde usar | Não copiar |
|---|---|---|---|
| canônica (cenário) | céu pastel liso, nuvens de base reta, blocos chapados com textura de giz, fundo em silhuetas claras | todos os mapas, menus | o layout exato do cenário |
| canônica (personagens) | corpos geométricos simples, membros finos, mãos de luva, olhos grandes, sem contorno | todos os personagens | os personagens em si |
| secundária (efeitos) | explosão em camadas, fumaça escura arredondada | efeitos de impacto | — |
| inspiração (carisma) | expressões exageradas, acessórios divertidos | acessórios, telas de vitória | personagens, logotipo |

---

## 4. Fase 3: Transformar a gramática em regras mensuráveis

Escreva `docs/estilo_visual.md` (a bíblia de arte). **Toda regra precisa ser verificável olhando uma imagem**. “Fofo” não é regra; “cantos com raio de 10–20% do lado” é.

**Seções obrigatórias**
1. **Meta em uma frase**, por exemplo: “quem olhar uma captura do jogo ao lado da referência deve achar que é da mesma família; os personagens e nomes são nossos”.
2. **Tabela das referências** (da fase 2).
3. **Regras gerais com números**: borda (sim/não, espessura em px na resolução do jogo), raio dos cantos, número de tons de sombra, se há degradê e onde, textura.
4. **Paleta como tokens**: cores com nome e função (fundo, chão, jogador 1–4, perigo, papel, tinta do texto), **não** cores soltas. Tons derivados por fórmula (ver fase 4).
5. **Hierarquia de contraste**: o que é jogável é mais saturado e mais escuro (ou mais definido) que o fundo; o fundo é mais claro e dessaturado; o perigo tem forma ou cor exclusiva.
6. **Cores e formas reservadas**: uma cor ou forma que só o perigo usa; a cor de cada jogador aparece onde a identificação importa. Escreva também o que é **proibido** fora dessas funções.
7. **Personagens**: proporções, olhos, partes animáveis, expressões, acessórios.
8. **Cenário**: tamanho de módulo, encaixe sem emenda, camadas de fundo.
9. **Efeitos e interface**: material dos painéis, tipografia (com licença livre), ícones.
10. **Processo de produção e de comparação** (fases 5 a 7).

**Regra de ouro:** se a referência canônica contradiz uma regra antiga, **a referência ganha** e a regra é reescrita, com registro em `decisoes.md`. No Bota-Abaixo, a regra inicial “contorno escuro grosso em tudo” foi abandonada quando a referência canônica mostrou que **não havia contorno**. Pelo mesmo motivo, o “vermelho de perigo” deu lugar a espinhos cinza, como na referência.

---

## 5. Fase 4: Transformar o estilo em ferramenta (o passo que mais faz diferença)

A consistência do projeto inteiro veio daqui: **as regras viraram funções**, e todos os elementos do jogo foram desenhados com elas.

**5.1 Fonte editável e gerada por código**
- Cada arte tem uma **fonte em texto** (no Bota-Abaixo: SVG escrito por scripts Python). PNG é só saída gerada.
- O script de um elemento gera todas as variações (4 cores de jogador, expressões, estados), e as diferenças ficam **paramétricas**.

**5.2 Biblioteca de primitivas de estilo (um módulo compartilhado)**
Codifique cada traço característico da referência como uma função. No Bota-Abaixo eram estas, mas o princípio vale para qualquer estilo:

| Traço da referência | Primitiva | Generalização |
|---|---|---|
| bordas de papel recortado, levemente irregulares | `rough()`: filtro de deslocamento por ruído | “borda do estilo” (limpa, tremida, pincelada…) |
| textura de giz em tracinhos | `hatch()`: tracinhos curtos recortados dentro da forma, com semente | “textura do estilo” (granulado, aquarela, hachura, ruído) |
| forma chapada + textura | `shape()`: preenchimento + textura recortada | “forma padrão”, que todo objeto usa |
| sombra que puxa para um matiz | `shade(cor, k)`: escurece misturando com um matiz fixo e clareia com branco | **derivar todos os tons** das cores-base por fórmula |
| volume simples | “faixa de sombra lateral” recortada na forma; bisel de 1 tom (topo claro, base escura) | volume no número de tons que a referência usa |

**Regras para a biblioteca**
- **Semente fixa por objeto** em tudo que é aleatório (textura, irregularidade): o mesmo objeto sai idêntico a cada geração e não “treme” entre quadros de animação.
- **Escala da textura proporcional ao tamanho do objeto** (`k`): assim um ícone de 64 px e um fundo de 1920 px têm o mesmo “grão” visual na tela.
- **Paleta importada de um lugar só** (tokens). Ninguém digita hexadecimal solto num script de elemento.

**5.3 Pipeline de renderização**
- Desenhe em **3–4× a resolução de uso** e deixe o motor reduzir (antisserrilhado limpo).
- Use um renderizador que suporte **todos** os recursos da fonte (no Bota-Abaixo, filtros SVG só saíam corretos no Chromium, via Playwright). Por isso existe um script de render em lote: uma lista de tarefas `{fonte, saída, largura, altura, escala}`.
- Metadados que a engine precisa (pivôs, pontos de encaixe de acessório, ombros/quadris para animação) são **exportados junto**, em JSON gerado pelo mesmo script. Assim a arte e o código não se desencontram.

---

## 6. Fase 5: A peça-âncora e a comparação lado a lado

1. Escolha **a peça mais visível** (normalmente o protagonista; num jogo sem personagem, o bloco ou a carta principal).
2. Produza com a biblioteca. **Abra a imagem e olhe.**
3. Monte uma **imagem de comparação**: referência à esquerda, nosso à direita, **mesma altura, mesmo fundo**, com títulos. Gere isso por script (no Bota-Abaixo, `prancha.py`), porque a comparação vai se repetir dezenas de vezes.
4. Escreva **3–5 diferenças concretas** em traço, forma, cor, textura e proporção. Exemplos: “membros mais grossos que na referência”, “textura densa demais”, “olho pequeno”.
5. Corrija e repita, **no máximo 3 rodadas** por ciclo. Se não convergir, o problema está nas regras ou nas primitivas: volte à fase 3 ou 4.
6. **Aprovação do usuário** da peça-âncora. A partir daí a identidade fica **travada**: proporções, cores-chave e silhueta não mudam quando surgirem animações e variações.

Teste da silhueta: preencha a peça de preto. Se ela continua reconhecível e distinguível das outras, a forma está boa.

---

## 7. Fase 6: Propagar o estilo para todas as famílias de elementos

Siga esta **ordem**. Cada família reaproveita as decisões da anterior:

| # | Família | O que transportar da peça-âncora | Verificação específica |
|---|---|---|---|
| 1 | **Personagens e variações** | mesmas primitivas, proporção, olhos, textura; variações por parâmetro (cor, modelo, expressão) | todos lado a lado: distinguíveis em 1 s? |
| 2 | **Partes para animação** | cortar o personagem em partes com pivôs e pontos de encaixe (JSON) | animação não “desmonta”; acessório acompanha |
| 3 | **Blocos e chão (tiles)** | mesma forma padrão, textura e bisel; módulos do tamanho da grade | encaixe sem emenda numa área grande e num “L” |
| 4 | **Fundo** | mesmas formas, **menos contraste, mais claro, menos saturado**, 2–4 camadas | o jogável salta do fundo? |
| 5 | **Objetos, perigos e itens** | mesma linguagem de forma; o perigo usa a forma ou cor reservada | o perigo é óbvio em 1 s? |
| 6 | **Ícones** (itens, miniaturas) | mesma peça desenhada em tamanho pequeno, textura reescalada | lê-se em 64 px? |
| 7 | **Efeitos** | poeira, estrelas e explosões com as mesmas cores e bordas; poucos quadros | não esconde perigo nem personagem |
| 8 | **Interface / HUD** | materiais tirados do mundo do jogo (papel, madeira, placa), mesma textura e borda; tipografia combinando | legível sobre qualquer fundo; não cobre o jogável |
| 9 | **Logotipo e menus** | o logo feito com as mesmas primitivas (no Bota-Abaixo, cada letra virou um recorte de papel com giz); os menus usam os próprios blocos e personagens do jogo como cenário | parece o mesmo jogo da partida |

**Truques que ajudaram muito**
- **Interface com material do mundo do jogo**: os painéis foram desenhados como papel (com 9-fatias), as placas como madeira, as etiquetas como recortes. A UI parecia parte do jogo, não uma camada genérica por cima.
- **Captura “maquete”** (cenário real sem HUD, personagens recortados) como base para desenhar **propostas de interface** e mostrá-las ao usuário antes de implementar. Ele escolheu entre a proposta A e a B.
- **Personalização sem quebrar o estilo**: corpo desenhado em tom neutro e pintado pela engine na cor escolhida; padrões e detalhes em camadas separadas. A textura e a sombra continuam do estilo para qualquer cor.

---

## 8. Fase 7: Validar em contexto

1. **Capture a tela real do jogo** (todos os elementos juntos, na resolução final) a cada família nova. Peça solta em fundo neutro engana.
2. Perguntas fixas:
   - O que é jogável **salta** do fundo?
   - O **perigo** é inconfundível?
   - Dá para saber **de quem** é cada coisa (cor ou símbolo do jogador)?
   - Algum elemento **destoa** (mais detalhado, mais saturado, com borda diferente)?
   - Em escala de cinza ainda se lê?
3. **Coloque a captura ao lado da referência canônica** e repita o exercício das 3–5 diferenças.
4. **Revisor independente** no fim de cada marco: um agente que **não** produziu a arte. Ele recebe só o documento de estilo, as referências e as capturas, sem as justificativas do produtor, e devolve até 15 itens priorizados (bloqueia / melhora / detalhe), inclusive “parece cópia da referência”.
5. Gere também **GIFs** curtos das animações (corrida, ações, vitória) para avaliar movimento e estilo juntos.

---

## 9. Fase 8: Governança (como o estilo sobrevive ao projeto todo)

- **Um documento de estilo** (`estilo_visual.md`) e **uma skill curta** que manda abri-lo e olhar as referências antes de qualquer arte. A skill é o “gatilho”; o documento é a “lei”.
- **Agentes de arte por família** (ex.: personagens; cenário e efeitos), com **pastas que só eles editam**. Cada um sempre: produz, abre a imagem, compara lado a lado, corrige até 3 rodadas, testa em contexto e entrega em até 10 linhas com o caminho das comparações.
- **Revisor independente**, que só reporta.
- **Registro de decisões de estilo** (`decisoes.md`, uma linha cada, com data e quem decidiu): troca de referência canônica, regras abandonadas, cores novas.
- **Mudança de referência = atualizar o documento antes de produzir.** Nunca deixe duas versões de estilo convivendo sem decisão registrada.
- **Registro dos trabalhos de render** (lista de tarefas em JSON), para refazer toda a arte de uma vez quando uma primitiva muda. Isso é consequência direta da fase 4: mudar a textura numa função atualiza o jogo inteiro.

---

## 10. Linha do tempo real do Bota-Abaixo (para calibrar expectativas)

| Versão | O que aconteceu | Lição |
|---|---|---|
| v1 | Estilo pixel art definido antes de ver referências | Não defina o estilo sem a referência na mesa |
| v2 | Quatro referências de jogos diferentes; regras como “contorno grosso”, “bisel”, “vermelho de perigo” | Várias referências de jogos distintos produzem um estilo médio, coerente só em parte |
| v2.1 | Feedback do usuário: traço de mão, tinta, blocos em massa; render passa para o Chromium (filtros) | O renderizador precisa suportar o estilo |
| **final** | Usuário envia imagens próprias de cenário e personagens (chapado, pastel, giz, papel recortado, **sem contorno**) e elas viram canônicas; primitivas `rough`/`hatch`/`shade` recriadas sobre elas; todos os elementos regenerados | **Uma referência canônica coesa + primitivas compartilhadas = jogo inteiro coerente** |
| depois | Logo, UI, menus, itens, temas de arena, acessórios e personalização gerados com as mesmas primitivas | Elemento novo já nasce no estilo, sem retrabalho |

---

## 11. Checklists

**Antes de produzir qualquer arte**
- [ ] Referência canônica definida e registrada (e as secundárias com papel claro)
- [ ] Tabela “pegar / onde usar / não copiar”
- [ ] Regras com números e paleta em tokens no documento de estilo
- [ ] Primitivas do estilo implementadas e testadas numa peça simples
- [ ] Pipeline de render (escala 3–4×) funcionando e imagem aberta e olhada

**A cada elemento**
- [ ] Usa só as primitivas e os tokens (nada de cor ou textura solta)
- [ ] Comparação lado a lado gerada; 3–5 diferenças anotadas; até 3 rodadas
- [ ] Testado em contexto (captura real)
- [ ] Silhueta e escala de cinza OK; perigo e dono legíveis

**A cada marco**
- [ ] Captura completa ao lado da referência
- [ ] Revisão independente (até 15 itens)
- [ ] Decisões de estilo registradas

---

## 12. Modelos prontos para copiar

### 12.1 `docs/referencias/LEIA.md`
```markdown
Imagens de referência de ESTILO (uso interno). Copie traço, formas, cores, texturas e efeitos;
NÃO copie personagens, emblemas, logotipos, nomes nem cenários exatos.

| Arquivo | Origem | Papel | Usar para |
|---|---|---|---|
| ref1_<nome>.png | <jogo/artista/usuário> | canônica | estilo geral: <…> |
| ref2_<nome>.png | <…> | secundária | <aspecto que a canônica não mostra> |
| ref3_<nome>.png | <…> | inspiração | carisma/tom: <…> |
```

### 12.2 `docs/estilo_visual.md` (esqueleto)
```markdown
# Estilo visual — <JOGO>
**Meta:** <uma frase: “mesma família da referência X; conteúdo nosso”>.

## Referências (o que pegar de cada uma)
| Referência | Pegar | Onde usar | Não copiar |

## Regras gerais (verificáveis)
- Borda: <sim/não; cor; espessura em px na resolução do jogo; limpa/irregular>
- Cantos: <raio relativo>
- Sombra: <n tons; para que matiz puxa; brilho sim/não>
- Textura: <tipo; densidade; escala relativa ao tamanho>
- Degradê: <onde é permitido>
- Contraste: jogável > fundo; fundo mais claro e dessaturado
- Reservado: <cor/forma do perigo>; <cores dos jogadores>; proibido usá-las em outro lugar

## Paleta (tokens)
| Token | Hex | Função |

## Personagens · Cenário · Itens · Efeitos · Interface · Tipografia
<proporções, módulos, camadas, materiais, fonte com licença>

## Processo
fonte editável → render 3–4× → abrir e olhar → comparação lado a lado (3–5 diferenças, até 3 rodadas) → teste em contexto
```

### 12.3 Skill `estilo-visual`
```markdown
---
name: estilo-visual
description: "Direção de arte de <JOGO>: estilo <resumo> baseado em docs/referencias/. Use antes de criar ou revisar qualquer arte (personagem, cenário, item, efeito, interface, logo)."
---
1. Abra as imagens de docs/referencias/ e leia docs/estilo_visual.md.
2. Desenhe só com as primitivas de <pasta da biblioteca> e os tokens da paleta.
3. Renderize em 3–4× e ABRA a imagem.
4. Gere a comparação lado a lado com a referência canônica; anote 3–5 diferenças; corrija (até 3 rodadas).
5. Teste numa captura real do jogo: o jogável salta do fundo? perigo óbvio? dono identificável?
6. Estilo sim, cópia não.
```

### 12.4 Agente artista (por família)
```markdown
---
name: artista-<familia>
description: "Desenha <família> de <JOGO> no estilo de docs/estilo_visual.md e compara lado a lado com docs/referencias/."
tools: Read, Write, Edit, Bash, Glob, Grep
skills: [estilo-visual]
---
Pode mexer: <pastas da família> e <pasta de saídas>. Não mexe: código do jogo, mapas, dados.
Método: primitivas → render → abrir → comparação lado a lado (3–5 diferenças, até 3 rodadas) → teste em contexto.
Entrega em até 10 linhas: arquivos, caminho das comparações, o que ainda não está próximo da referência.
Nunca: copiar conteúdo da referência; usar cor reservada fora da função; mudar identidade aprovada.
```

### 12.5 Revisor independente
```markdown
---
name: revisor
description: "Revisa no fim de cada marco: compara capturas do jogo com docs/referencias/ e aponta o que está fora do estilo, o que confunde e o que parece cópia. Não edita nada."
tools: Read, Glob, Grep, Bash
---
Até 15 itens, cada um com prioridade (bloqueia/melhora/detalhe), onde e por quê.
```

---

## 13. Prompt pronto para outro projeto

> Vamos adotar uma referência visual e aplicá-la ao jogo inteiro seguindo `docs/guia_referencia_visual.md`.
> 1. As imagens estão em `docs/referencias/`. Abra cada uma, preencha `LEIA.md` e me diga qual deve ser a **canônica**; se nenhuma for coesa o bastante, proponha uma prancha-alvo.
> 2. Decomponha a canônica nos eixos da seção 3 e escreva `docs/estilo_visual.md` com regras numéricas e paleta em tokens.
> 3. Implemente a biblioteca de primitivas do estilo (borda, textura, forma padrão, derivação de tons) e o pipeline de render em 3–4×.
> 4. Produza a peça-âncora, gere a comparação lado a lado e itere (até 3 rodadas). Mostre-me para aprovação antes de propagar.
> 5. Propague na ordem da seção 7, validando cada família numa captura real do jogo.
> 6. Registre toda decisão de estilo em `docs/decisoes.md`. Nunca copie personagens, logos ou cenários da referência.
