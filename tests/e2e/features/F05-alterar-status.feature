# language: pt
# F05 — Alterar status do objeto (R04, R07, R09, R12)

Funcionalidade: Alterar a situação do objeto no SADI

  Contexto:
    Dado que um servidor entrou no sistema como "ADMIN_SADI"

  Esquema do Cenário: Atualizar situação do objeto conforme andamento no SADI (R04, R07)
    Dado que existe um objeto com situação "<status_atual>"
    Quando o servidor do SADI altera a situação para "<novo_status>"
    Então a situação do objeto passa a ser "<novo_status>"
    E o sistema registra quem fez a alteração, a data e a hora

    Exemplos:
      | status_atual         | novo_status |
      | PENDENTE_CONFIRMACAO | DISPONIVEL  |
      | DISPONIVEL           | SOLICITADO  |
      | SOLICITADO           | DISPONIVEL  |

  Cenário: Usuário comum não pode alterar o status do objeto (R08, R09)
    Dado que um aluno entrou no sistema como "COMUNIDADE_ACADEMICA"
    Quando ele tenta alterar o status de um objeto de "DISPONIVEL" para "RETIRADO"
    Então o sistema nega a operação
    E mostra uma mensagem de permissão