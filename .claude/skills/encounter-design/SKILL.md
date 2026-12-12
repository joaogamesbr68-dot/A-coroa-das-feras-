---
name: encounter-design
description: "Compor combate no bosque ou templo em A Coroa das Feras (ACF)."
---
# encounter-design — A Coroa das Feras
## Quando usar
Compor combate no bosque ou templo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Definir função de cada inimigo, área de esquiva medida, aviso, intensidade, fuga ou condição de porta; testar estratégias básicas; incorporar mini-chefe como ensino de timing.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/enemies/; docs/level_plan.md. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não empilhar quatro inimigos idênticos sem espaço. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Compor combate no bosque ou templo" → javali pressiona, mariposa zoneia. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
