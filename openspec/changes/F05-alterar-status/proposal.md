# Proposta: F05 — Alterar Situação do Objeto

## Por quê
Os itens passam por etapas desde o achado até a solicitação e retirada[cite: 10]. Ajustar a situação permite que o SADI controle o estoque e que a comunidade acompanhe o andamento, com transições explícitas e auditáveis[cite: 5, 10].

## O que muda
- Corrige a capacidade `alteracao-status`: apenas o `ADMIN_SADI` altera a situação, e somente nas transições `PENDENTE_CONFIRMACAO` → `DISPONIVEL` (recebimento físico do objeto), `PENDENTE_CONFIRMACAO` → `RECUSADO` (registro não recebido ou inválido), `DISPONIVEL` → `SOLICITADO` e `SOLICITADO` → `DISPONIVEL` (desistência ou prazo de 14 dias vencido), sem rotina automática (RN03, RN09).
- A confirmação de `PENDENTE_CONFIRMACAO` na F05 reaproveita o serviço de confirmação da F03, sem criar um caminho paralelo: na mesma transação grava `id_usuario_validador`, muda para `DISPONIVEL` e registra em `historico_alteracao` (RN16), com a mensagem "Registro confirmado. O item está disponível."; a tela "Registros pendentes" da F03 continua existindo (RN05, RN09).
- A recusa de `PENDENTE_CONFIRMACAO` na F05 muda para `RECUSADO`, grava em `historico_alteracao` (RN16) e mostra "Registro recusado.". `RECUSADO` é situação final: não muda mais e não aparece na consulta pública (RN09, RN10).
- Mantém `RETIRADO` exclusivo da devolução da F04; `RETIRADO` e `RECUSADO` nunca mudam pela F05. O servidor recusa qualquer outra transição, inclusive `PENDENTE_CONFIRMACAO` → `SOLICITADO` ou `RETIRADO` e as enviadas à força pelo endereço, com "Esta situação não pode ser alterada por esta tela." (RN09, RN10).
- A tela oferece só as opções válidas para a situação atual: "Disponível" e "Recusado" em `PENDENTE_CONFIRMACAO`, "Solicitado" em `DISPONIVEL`, "Disponível" em `SOLICITADO`. Não mostra o botão "Alterar situação" em `RETIRADO` ou `RECUSADO` (RN09).
- Itens `SOLICITADO` exibem "Solicitado há X dias" e, quando X passa de 14, também "Prazo de 14 dias vencido", no detalhe do item e na lista do SADI. X vem do último registro de `historico_alteracao` em que a situação passou a `SOLICITADO` (RN10).
- Toda mudança grava `historico_alteracao` com `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario` e `id_objeto` (RN16).
- Testes unitários, de integração e ponta a ponta cobrem confirmação e recusa de `PENDENTE_CONFIRMACAO`, reaproveitamento do serviço da F03, validador, histórico, mensagens e recusas (RN09, RN16).
- Referências: `F05`, `RN03`, `RN05`, `RN09`, `RN10`, `RN16` e `tests/e2e/features/F05-alterar-status.feature`[cite: 9, 10].

## Fora de escopo
- Rotina automática que mude a situação quando o prazo de 14 dias vence (RN09).
- Criar um caminho paralelo de confirmação na F05, alterar a tela "Registros pendentes" da F03, registrar devoluções da F04 ou alterar o contrato em `docs/database-schema.sql` além do CHECK de `objeto.status_atual` já autorizado para incluir `RECUSADO`.
