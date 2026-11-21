# Design: F07 — Editar Objeto

## Decisões
- **Comparação campo a campo:** Antes de atualizar a linha na tabela `objeto`, o serviço compara os valores antigos com os novos e grava apenas os campos realmente modificados em `historico_alteracao` (`RN12`)[cite: 10].
- **Permissão exclusiva:** Apenas `ADMIN_SADI` pode editar registros existentes (`F07`, `RN09`)[cite: 9, 10].

## Riscos e Alternativas
- **Risco:** Editar livremente um objeto que já foi `RETIRADO` distorcer o registro histórico da entrega.
- **Mitigação:** Bloquear edição de dados principais após o status `RETIRADO` ou exigir observação justificada registrada no histórico.