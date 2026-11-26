# language: pt
# F06 — Consultar histórico de retiradas e alterações (R06, R12 do Documento de Visão)

Funcionalidade: Consultar o histórico de um item no SADI

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao             | local      | data       | status     |
      | Garrafa térmica azul  | Biblioteca | 05/10/2026 | DISPONIVEL |
      | Carregador USB-C      | Refeitório | 01/10/2026 | RETIRADO   |
      | Fone de ouvido recusado | Auditório | 03/10/2026 | RECUSADO   |
      | Caderno sem histórico | Sala 12    | 04/10/2026 | DISPONIVEL |

  Cenário: ADMIN_SADI vê a retirada de um item RETIRADO (R06)
    Dado a retirada do item "Carregador USB-C" registra matricula_retirante "2025101001", id_usuario_sadi "1987654", data_hora_retirada "07/10/2026 14:30" e solicitacao_retirada "CONCLUIDA"
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    E ele usa o botão "Ver histórico"
    Então a tela "Histórico do item" mostra o bloco "Retiradas"
    E o bloco "Retiradas" mostra a matrícula "2025101001" em "matricula_retirante", o servidor "Servidor SADI" em "id_usuario_sadi", a data e a hora "07/10/2026 14:30" em "data_hora_retirada" e a situação "CONCLUIDA" da solicitacao_retirada
    E a tela "Histórico do item" é somente leitura

  Cenário: Item sem retirada mostra a mensagem (R06)
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    E ele usa o botão "Ver histórico"
    Então o sistema mostra a mensagem "Nenhuma retirada registrada para este item."

  Cenário: Alterações mostram campo, valores, usuário e data/hora (R12)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E historico_alteracao registra para "Carregador USB-C" o campo "descricao", o valor anterior "Carregador USB", o valor novo "Carregador USB-C", o usuário "1987654" e a data/hora "06/10/2026 10:00"
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    E ele usa o botão "Ver histórico"
    Então a tela "Histórico do item" mostra o bloco "Alterações"
    E o bloco "Alterações" mostra o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "Servidor SADI" e a data/hora "07/10/2026 14:30"
    E a alteração de "06/10/2026 10:00" aparece depois da alteração de "07/10/2026 14:30"

  Cenário: ADMIN_SADI vê a descrição detalhada no histórico (R04, R12)
    Dado que o item "Garrafa térmica azul" tem observações "Encontrada ao lado da biblioteca"
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    E ele usa o botão "Ver histórico"
    Então a tela "Histórico do item" mostra "Descrição" com "Encontrada ao lado da biblioteca"

  Cenário: COMUNIDADE não vê a descrição detalhada no histórico (R04, R06)
    Dado que o item "Garrafa térmica azul" tem observações "Encontrada ao lado da biblioteca"
    E Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele força o endereço da tela "Histórico do item" para o item "Garrafa térmica azul"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."
    E ele não vê a descrição detalhada do item

  Cenário: Data/hora em UTC aparece convertida para Brasília (R12, RN18)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "2026-10-07T14:30:00+00:00"
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    E ele usa o botão "Ver histórico"
    Então o bloco "Alterações" mostra o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "Servidor SADI" e a data/hora "07/10/2026 11:30"
    E a tela "Histórico do item" não mostra a data/hora "14:30"

  Cenário: COMUNIDADE não vê o botão e é bloqueada no histórico (R06)
    E Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    Então ele não vê o botão "Ver histórico"
    Quando ele força o endereço da tela "Histórico do item" para o item "Garrafa térmica azul"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."

  Cenário: Pessoa sem login é solicitada a entrar no sistema (R06)
    Quando alguém tenta abrir o histórico do item "Carregador USB-C" sem ter entrado no sistema
    Então o sistema mostra a mensagem "Entre no sistema para continuar."

  Cenário: O histórico não pode ser alterado nem apagado (R12)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    Quando alguém tenta executar UPDATE em historico_alteracao para o item "Carregador USB-C"
    Então o banco rejeita a operação
    Quando alguém tenta executar DELETE em historico_alteracao para o item "Carregador USB-C"
    Então o banco rejeita a operação
    E o registro original permanece inalterado

  Cenário: ADMIN_SADI vê o botão "Consultar histórico" na tela Início (R06)
    E um servidor do SADI entrou no sistema
    Então a tela Início mostra o botão "Consultar histórico" ao lado de "Registros pendentes"

  Cenário: ADMIN_SADI abre a tela geral de histórico pelo botão da tela Início (R06)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E um servidor do SADI entrou no sistema
    Quando ele usa o botão "Consultar histórico" na tela Início
    Então a tela "Consultar histórico" mostra a lista de itens com histórico
    E a tela "Consultar histórico" não oferece ações de editar, apagar ou salvar dados

  Cenário: A lista geral mostra itens em qualquer situação da modificação mais recente para a mais antiga (R12)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E historico_alteracao registra para "Garrafa térmica azul" o campo "descricao", o valor anterior "Garrafa térmica", o valor novo "Garrafa térmica azul", o usuário "1987654" e a data/hora "08/10/2026 09:00"
    E historico_alteracao registra para "Fone de ouvido recusado" o campo "status_atual", o valor anterior "PENDENTE_CONFIRMACAO", o valor novo "RECUSADO", o usuário "1987654" e a data/hora "09/10/2026 11:00"
    E um servidor do SADI entrou no sistema
    Quando ele usa o botão "Consultar histórico" na tela Início
    Então a lista "Consultar histórico" mostra o item "Fone de ouvido recusado" com situação "RECUSADO"
    E a lista "Consultar histórico" mostra o item "Carregador USB-C" com situação "RETIRADO"
    E o item "Fone de ouvido recusado" aparece antes do item "Garrafa térmica azul" na lista "Consultar histórico"
    E o item "Garrafa térmica azul" aparece antes do item "Carregador USB-C" na lista "Consultar histórico"
    E a lista "Consultar histórico" não mostra o item "Caderno sem histórico"

  Cenário: Pesquisa pelo nome do objeto na tela geral de histórico (R06)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E historico_alteracao registra para "Garrafa térmica azul" o campo "descricao", o valor anterior "Garrafa térmica", o valor novo "Garrafa térmica azul", o usuário "1987654" e a data/hora "08/10/2026 09:00"
    E um servidor do SADI entrou no sistema
    Quando ele usa o botão "Consultar histórico" na tela Início
    E ele pesquisa pelo nome do objeto "Carregador USB-C" na tela "Consultar histórico"
    Então a lista "Consultar histórico" mostra apenas o item "Carregador USB-C"
    E a lista "Consultar histórico" não mostra o item "Garrafa térmica azul"

  Cenário: ADMIN_SADI abre o histórico individual a partir da lista geral (R06)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E um servidor do SADI entrou no sistema
    Quando ele usa o botão "Consultar histórico" na tela Início
    E ele abre o histórico do item "Carregador USB-C" na lista "Consultar histórico"
    Então a tela "Histórico do item" mostra o bloco "Retiradas"
    E a tela "Histórico do item" mostra o bloco "Alterações"

  Cenário: Botão "Voltar" retorna para a tela geral quando o histórico veio da lista (R06)
    Dado historico_alteracao registra para "Carregador USB-C" o campo "status_atual", o valor anterior "SOLICITADO", o valor novo "RETIRADO", o usuário "1987654" e a data/hora "07/10/2026 14:30"
    E um servidor do SADI entrou no sistema
    Quando ele usa o botão "Consultar histórico" na tela Início
    E ele abre o histórico do item "Carregador USB-C" na lista "Consultar histórico"
    Então a tela "Histórico do item" mostra o bloco "Alterações"
    Quando ele clica no botão "Voltar" na tela "Histórico do item"
    Então ele volta para a tela "Consultar histórico"

  Cenário: Botão "Voltar" retorna para o detalhe quando o histórico veio do item (R06)
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    E ele usa o botão "Ver histórico"
    Então a tela "Histórico do item" mostra o bloco "Retiradas"
    Quando ele clica no botão "Voltar" na tela "Histórico do item"
    Então ele volta para o detalhe do item "Carregador USB-C"

  Cenário: Botão "Ver histórico" permanece no detalhe do item (R06)
    E um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    Então ele vê o botão "Ver histórico"

  Cenário: COMUNIDADE não vê o botão na tela Início e é bloqueada na tela geral (R06)
    E Gustavo entrou no sistema com perfil "COMUNIDADE"
    Então ele não vê o botão "Consultar histórico" na tela Início
    Quando ele força o endereço da tela "Consultar histórico"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."
