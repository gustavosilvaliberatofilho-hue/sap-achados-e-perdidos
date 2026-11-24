# language: pt
# F05 — Alterar status do objeto (R04, R07 do Documento de Visão)

Funcionalidade: Alterar a situação do objeto no SADI

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao                | local      | data       | status     |
      | Garrafa térmica azul     | Biblioteca | 05/10/2026 | DISPONIVEL |
      | Carregador USB-C         | Refeitório | 01/10/2026 | RETIRADO   |
      | Chave com chaveiro verde | Portaria   | 07/10/2026 | SOLICITADO |
      | Mochila azul             | Sala 04    | 10/11/2026 | SOLICITADO |
    E o último registro de historico_alteracao de "Chave com chaveiro verde" marcou "status_atual" como "SOLICITADO" há 20 dias
    E o último registro de historico_alteracao de "Mochila azul" marcou "status_atual" como "SOLICITADO" há 2 dias

  Cenário: DISPONIVEL muda para SOLICITADO (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa térmica azul"
    E ele usa o botão "Alterar situação" e escolhe "Solicitado"
    Então a situação do item passa a ser "SOLICITADO"
    E o sistema mostra a mensagem "Situação atualizada com sucesso."

  Cenário: SOLICITADO volta a DISPONIVEL por desistência ou prazo vencido (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Chave com chaveiro verde"
    E ele usa o botão "Alterar situação" e escolhe "Disponível"
    Então a situação do item passa a ser "DISPONIVEL"
    E o sistema mostra a mensagem "Situação atualizada com sucesso."

  Cenário: A tela oferece só as opções válidas para a situação atual (R04, R07)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele abre o detalhe desse item
    Então a lista de situações oferece apenas "Disponível" e "Recusado"
    Quando ele abre o detalhe do item "Garrafa térmica azul"
    Então a lista de situações oferece apenas "Solicitado"
    E a lista de situações não oferece "Retirado" nem "Pendente de confirmação"
    Quando ele abre o detalhe do item "Chave com chaveiro verde"
    Então a lista de situações oferece apenas "Disponível"
    Quando ele abre o detalhe do item "Carregador USB-C"
    Então ele não vê o botão "Alterar situação"

  Cenário: PENDENTE_CONFIRMACAO muda para DISPONIVEL na tela de status (R04, R07)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele abre o detalhe desse item
    Então a lista de situações oferece apenas "Disponível" e "Recusado"
    Quando ele usa o botão "Alterar situação" e escolhe "Disponível"
    Então a situação do item passa a ser "DISPONIVEL"
    E o id_usuario_validador fica preenchido com o servidor do SADI
    E a mudança fica registrada em historico_alteracao
    E o sistema mostra a mensagem "Registro confirmado. O item está disponível."

  Cenário: PENDENTE_CONFIRMACAO muda para RECUSADO na tela de status (R04, R07)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele abre o detalhe desse item
    E ele usa o botão "Alterar situação" e escolhe "Recusado"
    Então a situação do item passa a ser "RECUSADO"
    E a mudança fica registrada em historico_alteracao
    E o sistema mostra a mensagem "Registro recusado."
    E o item não aparece na consulta pública

  Cenário: ADMIN_SADI recusa registro pela tela "Registros pendentes" (R07, R09)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele navega pelos botões da tela Início até a tela "Registros pendentes", sem abrir endereço direto
    Então ele vê os botões "Confirmar registro" e "Recusar registro" ao lado do registro pendente
    Quando ele usa o botão "Recusar registro"
    Então a situação do item passa a ser "RECUSADO"
    E a mudança fica registrada em historico_alteracao
    E o sistema mostra a mensagem "Registro recusado."
    E o registro não aparece mais na lista "Registros pendentes"

  Cenário: COMUNIDADE não vê nem usa "Recusar registro" (R07, R09)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele tenta abrir a tela "Registros pendentes"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."
    E ele não vê o botão "Recusar registro"
    E a situação do item continua "PENDENTE_CONFIRMACAO"
    E nenhuma mudança fica registrada em historico_alteracao

  Cenário: PENDENTE_CONFIRMACAO recusa SOLICITADO e RETIRADO forçados (R07)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "PENDENTE_CONFIRMACAO"
    Quando ele força a situação "SOLICITADO" pelo endereço para esse item
    Então o sistema não altera o item
    E a situação continua "PENDENTE_CONFIRMACAO"
    E mostra a mensagem "Esta situação não pode ser alterada por esta tela."
    Quando ele força a situação "RETIRADO" pelo endereço para esse item
    Então o sistema não altera o item
    E a situação continua "PENDENTE_CONFIRMACAO"
    E mostra a mensagem "Esta situação não pode ser alterada por esta tela."

  Cenário: RETIRADO e RECUSADO não têm botão e o servidor recusa alteração forçada (R07)
    Dado que um servidor do SADI entrou no sistema
    Dado que existe um objeto com situação "RECUSADO"
    Quando ele abre o detalhe do item "Carregador USB-C"
    Então ele não vê o botão "Alterar situação"
    E a situação continua "RETIRADO"
    Quando ele abre o detalhe desse item
    Então ele não vê o botão "Alterar situação"
    E a situação continua "RECUSADO"
    Quando ele força a situação "DISPONIVEL" pelo endereço para o item "Carregador USB-C"
    Então o sistema não altera o item
    E mostra a mensagem "Esta situação não pode ser alterada por esta tela."
    Quando ele força a situação "DISPONIVEL" pelo endereço para esse item
    Então o sistema não altera o item
    E mostra a mensagem "Esta situação não pode ser alterada por esta tela."
    Quando ele força a situação "RETIRADO" pelo endereço para o item "Garrafa térmica azul"
    Então o sistema não altera o item
    E a situação continua "DISPONIVEL"
    E mostra a mensagem "Esta situação não pode ser alterada por esta tela."

  Cenário: Item SOLICITADO recente mostra "Solicitado há X dias" (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Mochila azul"
    Então ele vê a mensagem "Solicitado há 2 dias"
    E ele não vê a mensagem "Prazo de 14 dias vencido"
    E o alerta aparece em texto, não apenas por cor
    Quando ele acessa a lista de itens do SADI
    Então o item "Mochila azul" mostra "Solicitado há 2 dias"

  Cenário: Item SOLICITADO há mais de 14 dias mostra o prazo vencido (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Chave com chaveiro verde"
    Então ele vê a mensagem "Solicitado há 20 dias"
    E ele vê a mensagem "Prazo de 14 dias vencido"
    E o alerta aparece em texto, não apenas por cor
    Quando ele acessa a lista de itens do SADI
    Então o item "Chave com chaveiro verde" mostra "Solicitado há 20 dias"
    E o item "Chave com chaveiro verde" mostra "Prazo de 14 dias vencido"
    E a situação do item continua "SOLICITADO"

  Cenário: Toda mudança fica registrada em historico_alteracao (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele altera a situação de "Garrafa térmica azul" de "DISPONIVEL" para "SOLICITADO"
    Então historico_alteracao registra "campo_alterado" como "status_atual"
    E registra "valor_anterior" como "DISPONIVEL"
    E registra "valor_novo" como "SOLICITADO"
    E registra "id_usuario" do servidor
    E registra "id_objeto" da garrafa
    E registra a data e a hora da alteração

  Cenário: COMUNIDADE é bloqueada no servidor (R07)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele força a alteração da situação de "Garrafa térmica azul" para "SOLICITADO" pelo endereço
    Então o servidor nega a operação
    E mostra a mensagem "Você não tem permissão para acessar esta tela."
    E a situação do item continua "DISPONIVEL"
