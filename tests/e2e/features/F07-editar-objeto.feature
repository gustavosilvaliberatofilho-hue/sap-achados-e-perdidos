# language: pt
# F07 — Editar objeto cadastrado (RN01, RN03, RN04, RN08, RN09, RN11, RN15, RN16, RN17, RN18)

Funcionalidade: Editar ou complementar informações de um objeto

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao        | local      | data       | status     |
      | Garrafa azul     | Biblioteca | 05/10/2026 | DISPONIVEL |
      | Carregador USB-C | Refeitório | 01/10/2026 | RETIRADO   |

  Cenário: Servidor do SADI corrige o nome do objeto e preserva o local (RN04, RN15, RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    Então o formulário mostra o nome do objeto "Garrafa azul", o local "Biblioteca", a data "05/10/2026" e a foto atual
    Quando ele altera o nome do objeto para "Garrafa térmica azul marca Termolar 500ml"
    E ele salva as alterações
    Então o sistema mostra a mensagem "Objeto atualizado com sucesso."
    E os dados do objeto "Garrafa térmica azul marca Termolar 500ml" mostram local "Biblioteca"
    E historico_alteracao registra "descricao" com valor anterior "Garrafa azul" e valor novo "Garrafa térmica azul marca Termolar 500ml", o servidor, a data, a hora e o id do objeto
    E nenhuma linha de "id_local" aparece em historico_alteracao para o item "Garrafa térmica azul marca Termolar 500ml"

  Cenário: Somente os campos alterados são gravados (RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele altera o nome do objeto para "Garrafa azul com tampa"
    E ele salva as alterações
    Então historico_alteracao registra apenas o campo "descricao" para o item "Garrafa azul com tampa"
    E o local, a data e as observações do objeto continuam com os valores anteriores

  Cenário: Salvar sem alterações não cria histórico (RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele salva as alterações
    Então o sistema mostra a mensagem "Objeto atualizado com sucesso."
    E nenhuma linha nova aparece em historico_alteracao para o item "Garrafa azul"

  Cenário: Campos obrigatórios vazios bloqueiam a edição (RN04, RN15, RN18)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele apaga o nome do objeto e a data
    E ele salva as alterações
    Então o sistema mostra a mensagem "Preencha o nome do objeto e a data."
    E o nome do objeto e a data do item "Garrafa azul" continuam com os valores anteriores
    E nenhuma linha nova aparece em historico_alteracao para o item "Garrafa azul"

  Cenário: Observações podem ser complementadas (RN15, RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele preenche a descrição com "Encontrada ao lado da biblioteca"
    E ele salva as alterações
    Então o sistema mostra a mensagem "Objeto atualizado com sucesso."
    E historico_alteracao registra "observacoes" com valor anterior vazio e valor novo "Encontrada ao lado da biblioteca", o servidor, a data, a hora e o id do objeto

  Cenário: ADMIN_SADI vê a descrição detalhada no detalhe (RN08, RN17, RN18)
    Dado que o item "Garrafa azul" tem observações "Encontrada ao lado da biblioteca"
    E que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    Então o detalhe mostra "Nome do Objeto" com "Garrafa azul"
    E o detalhe mostra "Descrição" com "Encontrada ao lado da biblioteca"

  Cenário: COMUNIDADE não vê a descrição detalhada no detalhe (RN08, RN17, RN18)
    Dado que o item "Garrafa azul" tem observações "Encontrada ao lado da biblioteca"
    E Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele abre o detalhe do item "Garrafa azul"
    Então o detalhe mostra "Nome do Objeto" com "Garrafa azul"
    E o detalhe não mostra a descrição detalhada "Encontrada ao lado da biblioteca"

  Cenário: Data/hora da auditoria aparece em Brasília (RN16, RN18)
    Dado historico_alteracao registra para "Garrafa azul" o campo "descricao", o valor anterior "Garrafa", o valor novo "Garrafa azul", o usuário "1987654" e a data/hora "2026-10-07T14:30:00+00:00"
    E que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Ver histórico"
    Então o histórico do item mostra a data/hora "07/10/2026 11:30"

  Cenário: Foto atual é mantida sem nova imagem (RN04, RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele salva as alterações
    Então a foto do item "Garrafa azul" continua sendo a mesma
    E nenhuma linha de "caminho_arquivo" aparece em historico_alteracao para o item "Garrafa azul"

  Cenário: Nova foto substitui a atual e fica registrada (RN04, RN15, RN16)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Garrafa azul"
    E ele usa o botão "Editar objeto" no detalhe
    E ele envia a nova foto "garrafa-nova.jpg"
    E ele salva as alterações
    Então a foto do item "Garrafa azul" passa a ser a nova imagem
    E historico_alteracao registra "caminho_arquivo" com o caminho anterior e o novo, o servidor, a data, a hora e o id do objeto

  Cenário: Edição de item RETIRADO preserva a situação e a retirada (RN09, RN11, RN15, RN16)
    Dado a retirada do item "Carregador USB-C" registra matricula_retirante "2025101001", id_usuario_sadi "1987654", data_hora_retirada "07/10/2026 14:30" e solicitacao_retirada "CONCLUIDA"
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o detalhe do item "Carregador USB-C"
    E ele usa o botão "Editar objeto" no detalhe
    Então o formulário não oferece campo para alterar a situação do item
    Quando ele altera o nome do objeto para "Carregador USB-C com cabo"
    E ele salva as alterações
    Então a situação do item continua "RETIRADO"
    E a retirada registrada continua ligada ao item "Carregador USB-C com cabo"
    E historico_alteracao mantém o valor anterior "Carregador USB-C" para o campo "descricao"

  Cenário: Comunidade não vê o botão e é bloqueada no servidor (RN03, RN17)
    E Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele abre o detalhe do item "Garrafa azul"
    Então o botão "Editar objeto" não aparece no detalhe
    Quando ele força o endereço da tela "Editar objeto" para o item "Garrafa azul"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."
    E o nome do objeto do item continua "Garrafa azul"
    E nenhuma linha nova aparece em historico_alteracao para o item "Garrafa azul"

  Cenário: Pessoa sem login é solicitada a entrar (RN01)
    Quando alguém tenta abrir a tela "Editar objeto" do item "Garrafa azul" sem ter entrado no sistema
    Então o sistema mostra a mensagem "Entre no sistema para continuar."

  Cenário: Histórico da edição não pode ser alterado nem apagado (RN16)
    Dado historico_alteracao registra para "Garrafa azul" o campo "descricao", o valor anterior "Garrafa", o valor novo "Garrafa azul", o usuário "1987654" e a data/hora "06/10/2026 10:00"
    Quando alguém tenta executar UPDATE em historico_alteracao para o item "Garrafa azul"
    Então o banco rejeita a operação
    Quando alguém tenta executar DELETE em historico_alteracao para o item "Garrafa azul"
    Então o banco rejeita a operação
    E o registro original permanece com os valores anteriores
