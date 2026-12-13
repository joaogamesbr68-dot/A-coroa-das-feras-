# A Coroa das Feras — MP01 (mínimo protótipo jogável)

Primeira experiência integrada do jogo: da vila ao portão de raízes, passando pelo bosque, pelo mini-chefe, pelo templo gerado por seed e pela libertação da Cerva Guardiã. A arte é **provisória, desenhada por código**, seguindo a paleta e a linguagem da bíblia artística. Não é a arte final do G5.

## Como iniciar

### Opção 1 — executável Windows
1. Baixe `ACoroaDasFeras-MP01-windows.zip`, anexado à entrega e indicado no relatório `reports/mp01/MP01_relatorio.md`.
2. Extraia e abra `ACoroaDasFeras.exe`. É um arquivo único, com os dados embutidos.
3. O Windows pode mostrar o aviso "O Windows protegeu o computador", porque o executável não é assinado. Clique em *Mais informações* → *Executar assim mesmo*.
4. Requisito: placa de vídeo com OpenGL 3.3 (renderizador de compatibilidade do Godot).

### Opção 2 — pelo editor Godot (Windows, macOS ou Linux)
1. Instale o **Godot 4.4.1-stable** (versão padrão, não .NET): <https://godotengine.org/download/archive/4.4.1-stable/>.
2. Clone o repositório e mude para a branch `desenvolvimento`:
   `git clone https://github.com/joaogamesbr68-dot/a-coroa-das-feras- acf && cd acf && git checkout desenvolvimento`
3. No Godot, use *Importar* e selecione `acf/game/project.godot`. Depois pressione **F5** (Executar projeto).
4. Pela linha de comando: `godot --path game` (título) ou `godot --path game -- --new-game` (direto na vila).

### Opção 3 — Linux
`ACoroaDasFeras.x86_64` (mesmo conteúdo, exportado com o preset "Linux" em `game/export_presets.cfg`).

## Controles
| Ação | Teclado | Gamepad |
|---|---|---|
| Mover | WASD ou setas | analógico esquerdo / D-pad |
| Atacar (combo de 2: golpe e revés) | J ou Z | X |
| Esquivar (invulnerável no início) | K ou X | B |
| Interagir / falar / avançar texto | E ou C | A |
| Poder da Insígnia (depois da libertação) | L ou V | Y / RB |
| Pausa (opções, acessibilidade, controles) | Esc ou P | Start |
| Tela cheia | F11 | — |

As teclas podem ser remapeadas em *Pausa → Controles*. Em *Opções*, há modo assistido, redução de tremor e de flashes.

## O percurso
1. **Vila do Musgo (V01).** Converse com os quatro moradores: eles explicam a história, a leitura dos inimigos e os puzzles. A pedra de descanso restaura a vida e salva o jogo.
2. **Bosque de Musgo (B01).** Javalis investem em linha: veja o rastro rosa e saia da linha. Os brotos saltam no círculo marcado. A toca a oeste tem um baú com o **Coração de Musgo** (+1 de vida). O portão de raízes ao norte fica fechado até o fim.
3. **Clareira do Javali-Cerne (M01).** Mini-chefe de investida tripla. Faça-o bater nas rochas para atordoá-lo e ataque. Na fase 2, ele adiciona uma chuva de pedras. Ao vencê-lo, a trilha norte se abre para o templo.
4. **Templo (6 salas, ordem por seed).** Alavanca e portas, bloco sobre placa de pressão, ponte levadiça com selo, galeria de espinhos com inimigos (ou sala de raízes com mariposas e guardião de pedra), recanto de descanso e o **Santuário da Cerva**.
5. **Cerva Guardiã (chefe).** Tem três padrões: investida, pisão em área (esquive através dele) e linhas de raízes (fique no vão). Na fase 2, as pausas ficam menores. Ao zerar a vida, a Cerva é **libertada**, não morta. Ela entrega a **Insígnia da Passagem** e o portal leva de volta ao bosque.
6. **Portão de raízes (P01).** Use o poder da Insígnia (L) perto do portão, atravesse e pise no arco: **fim da demonstração**.

## Vitória, derrota e reinício
- **Vitória:** chegar ao arco do portão de raízes depois de libertar a Cerva. A tela final mostra o tempo e as quedas. Depois, *Interagir* volta ao título.
- **Derrota:** com a vida zerada, aparece a tela **"Você caiu"**. *Interagir* faz o herói levantar com a vida cheia na última pedra de descanso, ou na entrada do templo ou da clareira. *Esc* volta ao título.
- **Reiniciar a partida:** no título, **Novo jogo** gera uma nova seed de templo e recomeça da vila. **Continuar** carrega o último descanso. Em jogo, *Pausa → Salvar e voltar ao título*.

## Limitações conhecidas (MP01)
Veja `reports/mp01/MP01_relatorio.md`. Em resumo:
- a arte é provisória, desenhada por código, e não passou pela auditoria do G5;
- os valores de combate e dos inimigos são hipóteses (G2/G4 ainda abertos);
- o executável Windows não foi aberto em Windows neste ambiente; o mesmo pacote foi validado no build Linux.
