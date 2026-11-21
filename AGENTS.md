## AGENTS.md — Regras para agentes de IA

Vale para OpenCode, Cursor, Copilot e Claude Code.

## 1. Antes de escrever código

1. Leia a especificação da funcionalidade em `openspec/changes/<change>/`.
1. Leia as regras de negócio em `docs/01-escopo-e-regras.md`.
1. Leia as telas da funcionalidade em `docs/03-interface.md`.
4. Se alguma regra estiver ambígua, **pare e pergunte**.
5. Implemente uma funcionalidade por vez, na ordem F01 → F02 → F03 → F04 → F05
→ F06 → F07.

## 2. Como escrever

- Use nomes do domínio em português: `item`, `registro`, `retirada`, `devolucao`,
`historico`, `situacao`, `matricula`, `disponivel`, `solicitado`, `retirado`.
- Use nomes técnicos em inglês quando forem da linguagem ou da ferramenta.
- Use a linguagem e a versão definidas em docs/02-stack-tecnica.md, com tipos
quando a linguagem permitir (stack a definir).
- Cite a RN correspondente na lógica de domínio, por exemplo:
   `# RN11 - ver docs/01-escopo-e-regras.md`.
- Prefira nomes claros e funções pequenas.
- Não deixe `print()` ou log de depuração no código.

## 3. Organização do código

```text
src/
├── domain/          # regras do negócio
├── application/     # ações do sistema
├── infrastructure/  # banco de dados e acesso aos dados
├── presentation/    # telas, rotas e permissões
└── shared/          # código usado por várias partes
```

- As regras não devem d-epender das telas nem do banco.
- As telas não devem conter regras de negócio.
- Use nomes em snake_case para arquivos e funções e PascalCase para classes
  (conforme a stack).

## 4. Testes

Todo caso de uso deve ter teste unitário.
Toda tela ou rota deve ter teste de integração.
Todo `.feature` em `tests/e2e/features/` deve ter teste de ponta a ponta.
A cobertura mínima das regras e dos casos de uso é **80**%.
Rode os testes antes de dizer que a tarefa terminou.

## 5. Banco de dados

- O contrato fica em `docs/database-schema.sql`.
- Não altere o contrato sem aprovação humana.
- Toda mudança no banco precisa de migração.
- Toda alteração nos dados de objetos e de retiradas deve guardar quem mudou,
  quando e o que mudou (RN16).

## 6. Segurança

- Todas as telas protegidas exigem login, menos a tela de entrada (RN01).
- Cada perfil vê e faz apenas o que pode (RN02, RN03).
- Dados de objetos e retiradas ficam protegidos contra alteração e acesso não
  autorizado (RN17).
- Senhas são guardadas de forma protegida e nunca aparecem em log.
- Não mostre ações ou dados do SADI (histórico, matrículas das retiradas) para a
  comunidade acadêmica.
## 7. Fluxo OpenSpec

- Trabalhe em `openspec/changes/<change>/` com `proposal.md`,
  `specs/<capability>/spec.md`, `design.md` e `tasks.md`.
- Consulte o contexto com `openspec status --change <change>` e
  `openspec instructions apply --change <change>`.
- Valide com `openspec validate --all` antes de implementar e ao concluir.
- Marque as tarefas em `tasks.md` conforme forem concluídas.
Ao finalizar, arquive com `openspec archive <change>`.

## 8. Quando terminar

[ ] O código cita as RNs correspondentes.
[ ] `openspec validate --all` passa sem erros.
[ ] As tarefas de `tasks.md` estão concluídas.
[ ] Os cenários do `.feature` da funcionalidade passam.
[ ] Os testes unitários e de integração passam.
[ ] As telas e rotas necessárias foram criadas.
[ ] Não há `print()`
    ou log de depuração.

## 9. Comunicação
- RN ambígua → **pare e pergunte**.
- Diga qual artefato do OpenSpec embasou a resposta.
- Ao terminar, resuma: arquivos criados, testes executados e pendências.