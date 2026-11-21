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
    Então ele vê os itens marcados como "DISPONIVEL" com descrição, local e data

  Cenário: Pesquisar item por descrição ou local (R02)
    Dado que um usuário entrou no sistema
    Quando ele pesquisa pelo termo "Biblioteca"
    Então o sistema exibe o item "Garrafa térmica azul"
    E não exibe os itens de outros locais

  Cenário: Filtrar itens pela situação (R02, R07)
    Dado que um usuário entrou no sistema
    Quando ele filtra os objetos pela situação "RETIRADO"
    Então o sistema exibe apenas o item "Carregador USB-C"

  Cenário: Visualizar detalhes do objeto para identificação (R03)
    Dado que um usuário entrou no sistema
    Quando ele abre os detalhes do item "Garrafa térmica azul"
    Então ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual