# Design: F05 — Alterar Situação do Objeto

## Decisões
- **Transições fechadas na regra de domínio:** a ação aceita somente `PENDENTE_CONFIRMACAO` → `DISPONIVEL` (recebimento físico do objeto), `PENDENTE_CONFIRMACAO` → `RECUSADO` (registro não recebido ou inválido), `DISPONIVEL` → `SOLICITADO` e `SOLICITADO` → `DISPONIVEL` (desistência ou prazo de 14 dias vencido). Qualquer outra origem ou destino é recusada no servidor, mesmo quando a requisição vem forçada pelo endereço, com "Esta situação não pode ser alterada por esta tela." (RN09). `RETIRADO` só é definido pela devolução da F04; `RECUSADO` é situação final. `RETIRADO` e `RECUSADO` nunca mudam pela F05 (RN09, RN10).
- **Confirmação reaproveitada da F03:** a passagem de `PENDENTE_CONFIRMACAO` para `DISPONIVEL` na F05 chama o mesmo serviço de confirmação da F03, sem criar um caminho paralelo. Na mesma transação o serviço grava `id_usuario_validador`, muda a situação e registra em `historico_alteracao` (RN16), exibindo "Registro confirmado. O item está disponível."; a tela "Registros pendentes" da F03 continua existindo (RN05, RN09).
- **Recusa pela F05:** a passagem de `PENDENTE_CONFIRMACAO` para `RECUSADO` grava `historico_alteracao` na mesma transação, com `campo_alterado = 'status_atual'`, `valor_anterior = 'PENDENTE_CONFIRMACAO'`, `valor_novo = 'RECUSADO'`, `id_usuario` e `id_objeto` (RN16), e exibe "Registro recusado.". O item recusado não aparece na consulta pública (RN10).
- **Autorização no servidor:** a ação exige o perfil `ADMIN_SADI`. A comunidade acadêmica recebe "Você não tem permissão para acessar esta tela." mesmo quando envia a requisição diretamente pelo endereço (RN03).
- **Interface enxuta:** o detalhe do item mostra o botão "Alterar situação" somente para `ADMIN_SADI`, com as opções válidas para a situação atual: "Disponível" e "Recusado" em `PENDENTE_CONFIRMACAO`, "Solicitado" em `DISPONIVEL`, "Disponível" em `SOLICITADO`. Em `RETIRADO` ou `RECUSADO` o botão não aparece; se uma transição inválida for forçada, o servidor responde "Esta situação não pode ser alterada por esta tela." (RN09).
- **Alerta informativo:** X é calculado a partir do último registro de `historico_alteracao` com `campo_alterado = 'status_atual'` e `valor_novo = 'SOLICITADO'`. O texto "Solicitado há X dias" aparece no detalhe do item e na lista do SADI; quando X passa de 14, o texto "Prazo de 14 dias vencido" é acrescentado, nunca apenas por cor. O prazo não altera a situação sozinho (RN10).
- **Auditoria:** cada transição admitida insere um `historico_alteracao` com `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario` e `id_objeto`, sem permitir alteração ou exclusão depois; na confirmação, o registro do validador também faz parte da mesma transação (RN16).

## Cobertura de testes
- Unitários: transições admitidas incluindo recusa, reaproveitamento do serviço de confirmação da F03, gravação de validador e histórico, recusas forçadas e cálculo de X (RN09, RN10, RN16).
- Integração: rota de status, confirmação e recusa de `PENDENTE_CONFIRMACAO` com efeitos na mesma transação, recusas no servidor e histórico (RN03, RN09, RN16).
- Ponta a ponta: cenários de `tests/e2e/features/F05-alterar-status.feature`, inclusive confirmação e recusa de `PENDENTE_CONFIRMACAO`, mensagens, bloqueio da COMUNIDADE, recusa forçada e alerta de 14 dias (RN03, RN09, RN10, RN16).

## Riscos e Alternativas
- **Risco:** criar um serviço de confirmação paralelo na F05 e deixar de gravar validador ou histórico. **Mitigação:** reaproveitar o serviço da F03 na transição `PENDENTE_CONFIRMACAO` → `DISPONIVEL` (RN05, RN09, RN16).
- **Risco:** recusar sem gravar histórico. **Mitigação:** gravar `historico_alteracao` na mesma transação da recusa (RN16).
- **Risco:** item recusado aparecer na consulta pública. **Mitigação:** tratar `RECUSADO` como situação final fora da consulta pública, conforme RN10.
- **Risco:** usar o prazo de 14 dias para mudar `SOLICITADO` automaticamente. **Mitigação:** manter a volta para `DISPONIVEL` como ação manual do `ADMIN_SADI` (RN09, RN10).
- **Risco:** marcar `RETIRADO` pela simples troca de situação, sem a devolução. **Mitigação:** recusar a transição e manter a F04 como único caminho para `RETIRADO` (RN09).
- **Risco:** calcular o alerta a partir de `criado_em` ou de coluna nova. **Mitigação:** usar somente `historico_alteracao.data_hora` (RN10).
