# Teste de viabilidade — arte por geração de imagens (caminho B, manual)

Decisão do proprietário em 13/12/2026: o proprietário gera as imagens numa ferramenta que já assina (ChatGPT ou
Gemini) a partir dos pedidos abaixo e as envia na conversa; a instância limpa, padroniza, recorta, anima e integra.
Nenhuma chave de API fica no ambiente (o formulário de chave foi recusado; caminho A descartado).

Regras:
- não anexar imagens de The Swords of Ditto à ferramenta nem pedir "estilo Ditto": o estilo vai descrito por escrito;
- anexar só imagens do projeto: `REF_heroi_CA01_identidade.png` (identidade) e `REF_heroi_V31_proporcao.png` (proporção);
- fundo magenta chapado (#FF00FF) em personagens e objetos, para a remoção de fundo; as texturas de chão ocupam a imagem toda.

Uso: pedidos 1 e 2 na **mesma conversa** da ferramenta (mantém o personagem); pedido 3 numa conversa nova.
Baixar na maior resolução oferecida e enviar os arquivos na conversa com o Claude Code. Se um resultado vier errado
(roupa diferente, personagem a mais, fundo com degradê), pedir de novo; enviar até 3 variações de cada.

## Pedido 1 — herói em quatro vistas (anexar as duas imagens de referência)

```
Use the attached images only as the character design reference: same boy, same outfit, same colors.
Create a 2D game character sprite model sheet of this boy for a top-down action-adventure game.

Show the SAME character 4 times, side by side in one row, all at the same size, with the feet on the same
horizontal baseline:
1) facing the viewer (front view), 2) facing away from the viewer (back view),
3) facing right (side view, turned very slightly toward the viewer), 4) three-quarter view facing down-right.
Neutral standing pose, short sword held in one hand, pointing down at his side.

Camera: slightly from above (about 30 degrees), like a top-down adventure game, so a little of the top of the
head and the shoulders is visible.

Style: hand-drawn cartoon game art. Bold, thick, dark brown-black outlines with slight natural variation in
thickness, like a brush pen. Flat, bright, cheerful colors, slightly pastel. Simple cel shading: one darker tone
per material, no gradients, no textures, no realistic lighting. Soft, rounded, chunky shapes. Chibi proportions:
big round head about 40% of the total height, small body, short stubby arms and legs, big boots.
Simple expressive eyes.

Character: young adventurer boy, voluminous messy brown hair, green cape fastened with a round gold brooch,
light cream tunic, brown leather belt, diagonal leather strap across the chest, small brown satchel on the hip,
round gold medallion, brown gloves, brown trousers, brown boots, short straight sword with a gold crossguard and
a gold pommel.

Background: one solid flat magenta color (#FF00FF) everywhere. No ground, no shadow, no text, no labels, no frame.
```

## Pedido 2 — corrida de lado (mesma conversa, depois do pedido 1)

```
Using exactly the same character and style as the previous image (same proportions, colors, outlines, sword,
satchel and cape), create a running animation sprite sheet: the boy running to the right, seen from the side
with the same slightly-from-above camera.

6 frames in one horizontal row, equal spacing, all at the same size, feet on the same baseline:
1) right foot touches the ground, 2) body goes down and pushes, 3) legs pass each other with the body lifted,
4) left foot touches the ground, 5) body goes down and pushes, 6) legs pass each other with the body lifted.
Frame 6 must lead smoothly back to frame 1 (a loop).

Energetic run: knees clearly bent, arms swinging opposite to the legs, cape flowing backwards, slight forward
lean, sword held in the hand pointing forward and down.

Background: one solid flat magenta color (#FF00FF). No ground, no shadow, no motion lines, no text.
```

## Pedido 3 — trecho do Bosque (conversa nova)

3a, grama:
```
A seamless, tileable top-down grass texture for a 2D adventure game, square, seen from directly above.
Hand-drawn cartoon game art: flat bright greens in two or three tones, small simple grass tufts and a few tiny
flowers drawn with thick dark outlines. No gradients, no realistic texture, no shadows of objects.
The left edge must continue into the right edge and the top edge into the bottom edge.
```

3b, caminho de terra:
```
Same style as before. A seamless, tileable top-down dirt path texture for a 2D adventure game, square, seen from
directly above: warm light-brown earth, a few small pebbles drawn with thick dark outlines, flat colors in two or
three tones, no gradients. The edges must tile seamlessly.
```

3c, objetos:
```
Same style as before. A 2D game asset sheet for a top-down adventure game, seen slightly from above (about 30
degrees). Bold, thick, dark brown-black outlines with slight variation, flat bright colors, one shadow tone per
material, soft rounded chunky shapes, no gradients, no textures.
Objects, well separated from each other, all on the same sheet:
1 big round leafy tree with the trunk visible at the bottom, 1 small round bush, 1 big rock, 1 small rock,
1 small cluster of flowers.
Background: one solid flat magenta color (#FF00FF). No ground, no shadows, no text.
```

## O que a instância faz com cada envio
- remove o fundo magenta, recorta e alinha cada figura pelo pé (pivô de chão da célula 208×176 do atlas);
- reduz para a escala de jogo (herói com cerca de 120 px de altura a 1920×1080, grade de 64 px);
- compara as vistas entre si (mesmo personagem?) e com a CA01;
- integra a corrida e o trecho do Bosque numa cópia jogável e mostra capturas reais do jogo;
- registra em `reports/visual_audit/` o que veio da ferramenta e o que foi retocado.
