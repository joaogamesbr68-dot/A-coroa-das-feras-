---
name: asset-import-pipeline
description: "Importar sprites, terreno e áudio para Godot em A Coroa das Feras (ACF)."
---
# asset-import-pipeline — A Coroa das Feras
## Quando usar
Importar sprites, terreno e áudio para Godot. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Sincronizar exclusivamente out/ autorizado; criar atlas/SpriteFrames e pivôs via manifesto; filtro linear e loop correto; rodar duas vezes e comparar hashes; verificar import real.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/assets/; reports/qa/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não importar references/ ou arquivos de origem não licenciada. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Importar sprites, terreno e áudio para Godot" → atlas CA-derived autoral, não CA01.png. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
