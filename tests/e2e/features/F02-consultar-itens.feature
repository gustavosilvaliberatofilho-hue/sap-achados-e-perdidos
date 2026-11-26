# language: pt
# F02 — Consultar e pesquisar itens (R02, R03, R07, R10)

Funcionalidade: Consultar e pesquisar objetos cadastrados

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao              | local      | data       | status     |
      | Garrafa térmica azul   | Biblioteca | 05/10/2026 | DISPONIVEL |
      | Caderno de Informática | Sala 04    | 06/10/2026 | DISPONIVEL |
      | Carregador USB-C       | Refeitório | 01/10/2026 | RETIRADO   |

  Cenário: Visualizar lista de itens disponíveis (R02, R03, R10)
    Dado que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então ele vê os itens marcados como "DISPONIVEL" com descrição e data
    E ele não vê o rótulo "Local:" na lista

  Cenário: ADMIN_SADI vê o local na lista (R02, R06)
    Dado que um servidor do SADI entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então ele vê o rótulo "Local:" na lista
    E ele vê os itens marcados como "DISPONIVEL" com descrição, local e data

  Cenário: Buscar por descrição como COMUNIDADE (R02)
    Dado que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então ele vê o campo de busca com o rótulo "Busca por descrição"
    Quando ele pesquisa pelo termo "Garrafa"
    Então o sistema exibe o item "Garrafa térmica azul"
    E não exibe os itens de outros locais

  Cenário: Buscar por nome de local como COMUNIDADE não encontra o item por esse local (R02)
    Dado que um usuário entrou no sistema
    Quando ele pesquisa pelo termo "Biblioteca"
    Então o sistema não exibe o item "Garrafa térmica azul" por esse local
    E o sistema mostra a mensagem "Nenhum item encontrado."

  Cenário: COMUNIDADE não filtra por local enviado pelo endereço (R02)
    Dado que um usuário entrou no sistema
    Quando ele força o parâmetro de local "Biblioteca" pelo endereço da consulta
    Então o sistema não filtra os itens por local
    E ele vê os itens "Garrafa térmica azul" e "Caderno de Informática"

  Cenário: Pesquisar item por local como ADMIN_SADI (R02)
    Dado que um servidor do SADI entrou no sistema
    Quando ele pesquisa pelo termo "Biblioteca"
    Então o sistema exibe o item "Garrafa térmica azul"
    E não exibe os itens de outros locais

  Cenário: Filtrar itens pela situação como ADMIN_SADI (R02, R07)
    Dado que um servidor do SADI entrou no sistema
    Quando ele filtra os objetos pela situação "RETIRADO"
    Então o sistema exibe apenas o item "Carregador USB-C"

  Cenário: Visualizar detalhes do objeto para identificação (R03)
    Dado que o item "Garrafa térmica azul" tem observações "Encontrada ao lado da biblioteca"
    Dado que um usuário entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    Então ele vê o rótulo "Nome do Objeto", a data, a foto e a situação atual
    E ele não vê a descrição detalhada do item
    E ele não vê o rótulo "Local encontrado" no detalhe

  Cenário: Comunidade acadêmica não vê item RETIRADO na lista (R02, R07, R10)
    Dado que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então ele não vê o item "Carregador USB-C"

  Cenário: Comunidade acadêmica não usa filtro e situação forçada mostra só DISPONIVEL (R02, R07, R10)
    Dado que um usuário entrou no sistema
    Quando ele acessa a consulta de achados e perdidos
    Então ele não vê controle de filtro por situação
    Quando ele força a situação "RETIRADO" pelo endereço da consulta
    Então ele vê apenas itens com situação "DISPONIVEL"

  Cenário: Comunidade acadêmica é bloqueada no detalhe de item RETIRADO (R03, R07, R10)
    Dado que um usuário entrou no sistema
    Quando ele tenta abrir o detalhe do item "Carregador USB-C"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."

  Cenário: ADMIN_SADI abre detalhe de item RETIRADO (R03, R07, R10)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre os detalhes do item "Carregador USB-C"
    Então ele vê o rótulo "Nome do Objeto", o local encontrado, a data, a foto e a situação atual
    E ele vê o rótulo "Descrição" no detalhe
