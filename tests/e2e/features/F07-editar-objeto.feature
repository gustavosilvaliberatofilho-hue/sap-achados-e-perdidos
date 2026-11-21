# language: pt
# F07 — Editar objeto cadastrado (R09, R12)

Funcionalidade: Editar ou complementar informações de um objeto

  Contexto:
    Dado que existe um objeto cadastrado com descrição "Garrafa azul" e local "Biblioteca"

  Cenário: Servidor do SADI complementa dados do objeto (R12)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele edita a descrição do objeto para "Garrafa térmica azul marca Termolar 500ml"
    Então os dados do objeto são atualizados
    E o sistema registra no histórico da edição o valor antigo, o valor novo, o autor, a data e a hora

  Cenário: Não salvar edição com campos obrigatórios vazios (R09)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele tenta salvar a edição deixando a descrição em branco
    Então o sistema não permite salvar
    E mantém os dados anteriores do objeto

  Cenário: Comunidade acadêmica não pode editar registro já cadastrado (R08, R09)
    Dado que um aluno entrou no sistema como "COMUNIDADE_ACADEMICA"
    Quando ele tenta editar os dados de um objeto cadastrado
    Então o sistema nega o acesso
    E mostra uma mensagem de permissão