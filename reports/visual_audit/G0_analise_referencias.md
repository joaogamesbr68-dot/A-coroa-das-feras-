# G0 — Análise de referências (CA01–06 + BRV01)
Data: 2026-12-12 · Autor: orquestrador (papel diretor-de-arte) · Método: abertura das 6 PNGs locais (hashes conferidos por `kit.py validate`), k-means de cor (`/tmp` script, saída reproduzida abaixo), leitura de BRV01 (CATALOGO, DIRECAO_ARTISTICA, reference_spec).

Classificação: **O** observado · **E** estimado · **N** não observável · **T** precisa teste em engine.

## CA01 — Protagonista
- O: cabelo castanho volumoso em mechas pontiagudas, olhos grandes ovais pretos, sobrancelhas grossas, capa verde rasgada na ponta com costuras em "x", broche dourado de folha, túnica creme com cinto de couro e fivela clara, bolsa de couro com tira transversal, medalhão de madeira com árvore, luvas e botas marrons largas com dobra, calça marrom bufante, espada curta de lâmina larga com guarda dourada.
- E: proporção ~3 cabeças de altura (cabeça ≈ 1/3), silhueta compacta com massa da capa à esquerda/atrás.
- Princípios de gameplay: em 128 px manter 5 marcadores — cabelo pontiagudo, capa verde, túnica creme, bolsa, espada. Simplificar: costuras viram 1–2 traços; medalhão vira disco 6–8 px; broche some no perfil traseiro.
- T: leitura do herói sobre grama clara e pedra escura (G5 CP01–03).

## CA02 — Vila
- O: telhados de telha terracota arredondados, paredes de pedra clara irregular, chaminés, vasos com flores, praça de pedras arredondadas (cobblestone), fonte circular com árvore/runa ciano, bandeirolas vermelho-vinho com folha, ferraria com forno, barraca listrada, cercas de madeira, cogumelos vermelhos, gatos/galinhas.
- Princípios: casas como blocos com telhado visto de cima-frente (oblíquo), fachada frontal com porta e janela; praça como clareira de pedra; fonte é marco central. NPCs: ferreiro (forno/bigorna), mercadora (barraca), anciã (regador/flores), agricultor (caixote), aprendiz.
- Proibido: horizonte com moinho/morro como fundo de gameplay.

## CA03 — Bosque
- O: raízes enormes com espinhos magenta e veios luminosos, água turquesa com cascatas, rochas com musgo amarelo-oliva, ruínas com arcos e runas ciano, baú dourado, javalis com espinhos magenta e espiral no flanco, mariposas/criaturas voadoras pequenas, cogumelos rosa e azul brilhantes, trilha de terra clara.
- Princípios: clareira de combate livre e de cor calma (terra/grama), perigo restrito às raízes/inimigos com magenta + espinho; interativos seguros com ciano; recompensa com ouro.
- E: grama/musgo puxam para amarelo-oliva (#AAA336) — paleta ajustada.

## CA04 — Templo
- O: piso de lajotas de pedra quente, colunas com runas, canais de água com pontes, bloco com runa sobre placa dourada, alavanca com linha luminosa até mecanismo circular, portão de raízes entre pilares com runas, braseiros dourados, altar com imagem da cerva.
- Princípios: mecânica legível por "linha de energia" do acionador ao efeito (alavanca→porta/ponte); placa de pressão com moldura dourada; portão de raízes = obstáculo magenta entre 2 pilares com runa da Insígnia.
- Adaptar: CA04 é quase isométrico — reconstruir em oblíqua ortogonal (eixo X horizontal).

## CA05 — Cerva de Musgo
- O: corpo creme, crina e dorso cobertos de musgo pendente, galhada de madeira grande e ramificada com espinhos magenta e flores brancas, patas de madeira com anéis de raízes espinhosas, cascos escuros, marca magenta em forma de folha no peito, espirais no flanco, olho magenta com lágrima (corrupção).
- Princípios: silhueta = galhada larga (≈ 1,3× largura do corpo) + corpo nobre; corrupção = veios e olhos magenta, removidos após libertação (versão restaurada com olhos calmos e flores).
- T: legibilidade da área de ataque (pisão radial, investida) a 320 px.

## CA06 — Combate
- O: arco de espada dourado curto, raízes magenta irrompendo do chão em linhas, arena circular de pedra com glifo ciano central, poeira no deslocamento, impacto magenta no chão.
- Princípios: telegraph = marca no chão antes do golpe (linha/círculo magenta translúcido), dano só após o aviso; arco de espada com 1 cor quente; reduzir partículas a ≤ 1/4 da CA06.

## BRV01 (Swords of Ditto) — autoridade de linguagem
- N (imagens): download das 10 capturas FALHOU (proxy 403, ver `reports/qa/brv01_download_report.json`). Comparação direta = **NOT_RUN**. Nada foi medido.
- O (texto da pesquisa): oblíqua top-down; árvores de silhuetas variadas e sombras; caminhos curvos; escala monumental de chefe; herói compacto; arcos de golpe curtos; UI com painéis ilustrados.
- Princípios adotados: (1) chão visível, fachadas frontais; (2) grandes massas + clareiras; (3) sombras de contato em tudo que toca o chão; (4) contorno escuro colorido, não preto puro; (5) copas ocultam com transparência; (6) UI ilustrada própria (madeira/pergaminho).

## Paleta — amostragem (k-means 12, imagens reduzidas)
| CA | cores dominantes (top-4) | desvio relevante |
|---|---|---|
| CA02 | #D6B6A2 #654F3D #F0DBC8 #A39284 | pedra é quente/rosada, não cinza neutro |
| CA03 | #4B5249 #AAA336 #8A544F #E1D04D | verde amarelo-oliva (musgo) |
| CA04 | #5E544B #7F616A #D7AC87 #A88678 | sombras quentes marrom-acinzentadas |
| CA05 | #514349 #766A4A #262C36 #918185 | casca marrom-oliva |
Proposta v1.1 (`art/palette.txt`): grass, grass_light, forest, stone, stone_light ajustados; novos moss, moss_light, bark, path, stone_dark, foliage_deep. v1.0 preservada no commit e3bb2cb. **Status: PROPOSTA — NEEDS_HUMAN_REVIEW.**
