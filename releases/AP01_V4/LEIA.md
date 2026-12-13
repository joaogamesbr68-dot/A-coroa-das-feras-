# A Coroa das Feras — versão de desenvolvimento AP01 V4.0 (herói animado)

Versão para avaliação do protagonista animado (AP01 V4.0). A aventura e os sistemas são os mesmos do MP01. Só o visual do herói mudou: parado, corrida, golpe e revés, esquiva, dano, poder da Insígnia e queda. **O resto da arte continua provisório** (ART PASS 01: AP02–AP06 ainda não feitos).

## Como abrir
- **Windows:** extraia `ACoroaDasFeras-AP01V4-windows.zip` e abra `ACoroaDasFeras.exe`. O executável não é assinado; se aparecer "O Windows protegeu o computador", clique em *Mais informações* → *Executar assim mesmo*. Requer OpenGL 3.3.
- **Linux:** gere com `godot --headless --path game --export-release "Linux" ../build/linux/ACoroaDasFeras.x86_64` (Godot 4.4.1 + modelos de exportação) e rode o binário. O SHA-256 do binário testado está em `SHA256SUMS.txt`.
- **Editor Godot 4.4.1:** branch `desenvolvimento`, importe `game/project.godot` e pressione F5. Para ver o herói provisório antigo, use `godot --path game -- --hero-mp01`.

## O que observar
Fique parado alguns segundos, corra nas 8 direções e mude de direção correndo. Ataque (J/Z) e aperte de novo durante o golpe para o revés. Esquive (K/X). Os inimigos do Bosque de Musgo ficam ao norte da vila.

Controles completos em `docs/MP01_COMO_JOGAR.md`.
