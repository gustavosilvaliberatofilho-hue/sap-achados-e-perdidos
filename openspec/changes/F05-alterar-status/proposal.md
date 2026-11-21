# Proposta: F05 — Alterar Status do Objeto

## Por quê
Os itens passam por etapas desde o achado até a solicitação e retirada[cite: 10]. Atualizar a situação permite que o SADI controle o estoque e a comunidade acompanhe o andamento[cite: 5, 10].

## O que muda
- Adiciona capacidade `alteracao-status` para que o `ADMIN_SADI` valide registros pendentes e atualize a situação do objeto (`PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO`, `RETIRADO`) com auditoria[cite: 9, 10].
- Referências: `F05`, `RN04`, `RN07`, `RN09`, `RN12` e `tests/e2e/features/F05-alterar-status.feature`[cite: 9, 10].

## Fora de escopo
- Mudança automática de status sem intervenção do servidor do SADI[cite: 8, 9].