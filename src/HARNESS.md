# Harness da ponderada de navegação

Um conjunto leve de instruções, duas skills, dois papéis de subagente e um hook Git. Ele não contém a solução da ponderada e não instala dependências da solução: elas serão escolhidas depois da leitura do enunciado e das aulas.

## Uso

1. Copie o conteúdo deste diretório, inclusive `.agents` e `.githooks`, para a raiz do projeto. Para que o Codex descubra instruções de projeto e skills, abra uma nova sessão nesse diretório. Também é possível pedir explicitamente para ler cada `SKILL.md`.
2. Leia o enunciado e as aulas e combine com o estudante um plano e critérios de aceitação. O agente de desenvolvimento utiliza `papeis/desenvolvimento.md`; o avaliador utiliza `papeis/avaliacao.md`. Os arquivos são instruções: a criação de subagentes depende do suporte da sessão e de solicitação apropriada.
3. Em um repositório Git, ative o hook local com `git config --local core.hooksPath .githooks`. Antes, confira `git config --local --get core.hooksPath`: o comando substitui uma configuração anterior. Não rode se isso causar conflito com hooks existentes.
4. Antes de cada commit, o hook executa `git diff --cached --check` e bloqueia erros de whitespace e marcadores de conflito em alterações preparadas. Para testar manualmente, execute `.githooks/pre-commit` em um repositório Git. Ele não executa testes funcionais nem garante qualidade ou aderência ao enunciado; esses devem ser executados separadamente conforme o projeto.
5. Para desativar, execute `git config --local --unset core.hooksPath` (ou restaure o valor anterior, se houver).

O harness usa apenas shell e Git. Documente e instale as dependências específicas da solução quando a arquitetura estiver decidida. Não existe hook automático ativado fora de um repositório configurado.
