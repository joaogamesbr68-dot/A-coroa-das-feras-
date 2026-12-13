# AP01 V3.1 — refinamento final do protagonista (pose estática de gameplay)

**Estado:** NEEDS_HUMAN_REVIEW (homologação do proprietário).
- A V3.0 foi **aprovada como direção base** (aprovação parcial, 2026-12-13) e esta versão a refina.
- **Não integrado à Godot.** Sem animação e sem spritesheet. Nenhum outro recurso alterado. O MP01 segue intacto.

## Arquivos
| Pedido | Arquivo |
|---|---|
| Versão refinada (render, 1x e vetor) | `art/specs/AP01_V31/hero_v31_full.png` (736×859), `hero_v31_1x.png` (**103×120 px** em 1920×1080, pivô nos pés em (51,118)), `hero_v31.svg` |
| Isolado | `reports/visual_audit/AP01_V31/AP01_V31_isolado.png` |
| Escala real de gameplay | `AP01_V31_escala_jogo_1920x1080.png`, `AP01_V31_escala_jogo_recorte_2x.png` |
| Comparação V3.0 × V3.1 | `AP01_V31_vs_V30.png` |
| Fonte editável | `art/src/ap01_v3/compose_v31.py` (a V3.0 continua reproduzível por `compose.py`) |

Para regenerar, com o ambiente de arte descrito em `reports/visual_audit/AP01_V3/AP01_V3_relatorio.md` §2:
`.venv-art/bin/python art/src/ap01_v3/compose_v31.py art/specs/AP01_V31`

## Ajustes pedidos → o que foi feito
1. **Cabeça levemente menor:** a cabeça ficou a ×0,90 e o tronco subiu de ×0,68×0,56 para ×0,70×0,62. A cabeça passou de **≈44% para ≈41%** da altura, medida do topo do cabelo ao queixo sobre a altura sem o contorno externo.
2. **Olhos integrados:** aro de tinta fechado em volta do branco, que agora é um branco levemente quente. Na V3.0 o branco encostava direto na pele e "saltava" em 1x. Pupila e sobrancelha da CA01 mantidas.
3. **Mãos, luvas e antebraços:** luvas em dois tons chapados (base + uma sombra), sem as linhas internas de dedos que viravam ruído em 1x.
4. **Espada:** redesenhada em vetor no mesmo lugar e ângulo da CA01.
   - Lâmina reta de dois tons, como as lâminas de Ditto: metade clara e metade de bisel. Mesma largura da CA01, um pouco mais longa, com bordas retas e paralelas e ponta afilada.
   - Guarda e pomo dourados.
   - O punho passa por baixo da mão fechada.
   - Contra o fundo, só o contorno externo, para o traço não engolir o aço.
5. **Pernas e botas:** as pernas ganharam camada própria (×0,62×0,52): ficaram mais juntas e mais curtas. A bota esquerda ficou inteira (na V3.0 havia uma emenda) e as costuras em "x" dos canos sumiram.
6. **Detalhes internos:**
   - medalhão liso e de volta ao dourado (o emblema da árvore é invisível em 1x);
   - túnica e calça em dois tons, sem as manchas de sujeira da pintura;
   - marcas pequenas do corpo removidas (costuras em "x", rasgos miúdos).
7. **Leitura top-down:** pernas em escorço, mais curtas que o tronco, como vistas de cima, com os pés na mesma linha do chão. A ponta da capa acompanha esse escorço. Nas pranchas, a sombra de contato sob os pés é a mesma elipse que o jogo já usa.

**Preservados da V3.0:** identidade do rosto, cabelo, capa, pose, silhueta geral, proporção-base e acabamento.

## Verificação
- `compose_v31.py` gera o resultado apresentado, e a V3.0 segue reproduzível pelo script anterior.
- Revisei visualmente em 1x e ampliado. Corrigi durante o trabalho:
  - lâmina fina e escura demais;
  - pedaço de capa aparecendo abaixo da bota;
  - emenda vertical na bota esquerda;
  - linha escura na junção entre tronco e pernas;
  - anel duplo no medalhão.

## Limitações conhecidas (honestas)
- Ampliada, a figura ainda mostra pequenas irregularidades de posterização no cabelo e na capa. Em 1x não aparecem.
- A perspectiva continua essencialmente a da CA01. O escorço das pernas aproxima a leitura top-down, mas não é um redesenho da pose vista de cima.
- O turnaround (frente, costas, lado e 3/4) da etapa V4.0 não pode ser derivado da CA01, que só tem esta vista. Vai exigir ilustrações-base dessas vistas ou um redesenho apoiado nesta V3.1. Registrado para a próxima etapa, sem executá-la.
