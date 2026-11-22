# Design: F04 — Registrar Devolução

## Decisões
- **Atomicidade na devolução:** A criação de `solicitacao_retirada` com `status_solicitacao = 'CONCLUIDA'`, a gravação em `retirada`, a atualização de `objeto.status_atual = 'RETIRADO'` e a inserção em `historico_alteracao` devem ocorrer na mesma transação do SQLite (`RN11`, `RN16`)[cite: 10].
- **Rastreabilidade da matrícula:** A matrícula informada deve pertencer a um usuário cadastrado. A `retirada` guarda `matricula_retirante` e fica ligada à `solicitacao_retirada` criada para esse usuário (`RN11`)[cite: 10].
- **Permissão e conferência:** Somente `ADMIN_SADI` pode registrar a devolução (`RN03`); a conferência do dono continua sendo decisão do servidor do SADI (`RN12`).

## Riscos e Alternativas
- **Risco:** Registrar duas devoluções para o mesmo objeto em requisições simultâneas.
- **Mitigação:** Verificar o status atual do objeto dentro da transação antes de inserir em `retirada`; somente itens `DISPONIVEL` ou `SOLICITADO` podem ser devolvidos.
