---
name: tileset-autotile
description: "Criar chão, borda, água ou pedra do templo em A Coroa das Feras (ACF)."
---
# tileset-autotile — A Coroa das Feras
## Quando usar
Criar chão, borda, água ou pedra do templo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Usar grade lógica 64; 47 blob ou 16 cardinais conforme necessidade; separar contorno orgânico e colisão; seed fixa para variantes; stress map e checagem de emendas; export terrain.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
art/tilesets/; out/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não permitir costura visível ou padrão de repetição óbvio. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar chão, borda, água ou pedra do templo" → ilha 1x1 e canto interno renderizados. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
