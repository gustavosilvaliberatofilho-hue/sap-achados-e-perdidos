# Design: F04 — Registrar Devolução

## Decisões
- **Atomicidade na devolução:** A gravação em `retirada`, a atualização de `objeto.status_atual = 'RETIRADO'` e a inserção em `historico_alteracao` devem ocorrer na mesma transação do SQLite (`RN05`, `RN06`, `RN12`)[cite: 10].
- **Rastreabilidade da matrícula:** Armazenar `matricula_retirante` diretamente na tabela `retirada` para garantir consulta rápida e auditável (`RN05`, `RN06`)[cite: 10].

## Riscos e Alternativas
- **Risco:** Registrar duas devoluções para o mesmo objeto em requisições simultâneas.
- **Mitigação:** Verificar o status atual do objeto dentro da transação antes de inserir na tabela `retirada`.