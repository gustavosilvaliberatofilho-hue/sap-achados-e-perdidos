# Proposta: F07 — Editar Objeto

## Por quê

Registros feitos pela comunidade podem chegar ao SADI com o nome do objeto
incompleto, observações insuficientes, data incorreta ou foto que precisa ser
substituída. O servidor precisa corrigir e complementar esses dados sem perder a
trilha do que foi mudado e sem alterar o local cadastrado (RN04, RN15, RN16).

## O que muda

- Adiciona a capacidade `edicao-objeto`, acessível somente ao `ADMIN_SADI`, para
  corrigir ou complementar o nome do objeto (`descricao`), as observações
  detalhadas (`observacoes`), a data e a foto de um objeto cadastrado. O local
  cadastrado (`id_local`) é preservado, sem campo editável (RN03, RN04, RN15,
  RN18).
- A tela é aberta pelo botão "Editar objeto" no detalhe do item e mostra os
  dados atuais preenchidos com os rótulos "Nome do Objeto" e "Descrição"; ao
  salvar, exibe "Objeto atualizado com sucesso." (RN15, RN18,
  `docs/03-interface.md`).
- Antes de salvar, o sistema confere nome do objeto e data. Se algum faltar,
  mostra "Preencha o nome do objeto e a data." e não altera o objeto
  (RN04, RN18).
- No detalhe do item, o nome do objeto aparece com o rótulo "Nome do Objeto" e o
  campo "Descrição" com as observações detalhadas fica visível somente para o
  `ADMIN_SADI` (RN03, RN08, RN17, RN18).
- Datas e horas exibidas, inclusive no histórico de alterações e nas consultas,
  são convertidas para `America/Sao_Paulo` (horário de Brasília), com `USE_TZ`
  ativo (RN18).
- Cada campo modificado gera uma linha em `historico_alteracao` com
  `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario`, `id_objeto` e
  `data_hora`, na mesma operação da atualização. Salvar sem mudanças não cria
  histórico e o histórico existente nunca é editado nem apagado (RN16).
- A edição não muda `status_atual`, `id_usuario_validador` nem retiradas: a
  situação continua sendo tratada somente pela F05 (RN09, RN10, RN11).
- A COMUNIDADE não vê o botão e é bloqueada no servidor mesmo forçando o
  endereço, com "Você não tem permissão para acessar esta tela."; sem login,
  "Entre no sistema para continuar." (RN01, RN03, RN17).
- Testes unitários, de integração e ponta a ponta cobrem os cenários de
  `tests/e2e/features/F07-editar-objeto.feature` (RN15, RN16).

## Capacidades

- `edicao-objeto` (adicionada): tela e serviço de edição do `ADMIN_SADI` com
  trilha de alterações imutável.

## Fora de escopo

- Edição de registro pela COMUNIDADE após o envio (RN03, RN15).
- Alteração de situação, confirmação de registro ou devolução nesta
  funcionalidade (RN09, RN11, RN12).
- Edição ou exclusão de `historico_alteracao` e alteração de
  `docs/database-schema.sql`: o contrato e os gatilhos de imutabilidade já
  atendem à F07 (RN16).
