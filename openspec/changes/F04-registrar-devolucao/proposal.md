# Proposta: F04 — Registrar Devolução

## Por quê
A ausência de controle formal na entrega gera risco de devolver o item à pessoa errada e impede rastrear quem retirou o pertence[cite: 3, 4].

## O que muda
- Adiciona capacidade `registro-devolucao` para que o administrador do SADI registre a entrega de um item vinculando a matrícula do retirante, criando a solicitação de retirada concluída para o usuário cadastrado e atualizando o status do item para `RETIRADO`[cite: 9, 10].
- Referências: `F04`, `RN03`, `RN11`, `RN12`, `RN16` e `tests/e2e/features/F04-registrar-devolucao.feature`[cite: 9, 10].

## Fora de escopo
- Decisão automatizada sobre quem é o dono real do objeto (permanece conferência humana do servidor do SADI)[cite: 8, 9].
