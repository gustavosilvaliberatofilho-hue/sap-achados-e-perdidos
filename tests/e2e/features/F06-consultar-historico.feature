# language: pt
# F06 — Consultar histórico de retiradas e alterações (R06, R12)

Funcionalidade: Consultar histórico de devoluções e alterações

  Cenário: Servidor do SADI consulta histórico de objeto devolvido (R06)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    E o item "Carregador USB-C" foi devolvido para a matrícula "2025101001" em "07/10/2026"
    Quando ele abre o histórico de devoluções
    Então ele vê o item "Carregador USB-C", a matrícula "2025101001", a data da retirada e o servidor que autorizou

  Cenário: Auditoria de alterações realizadas nos dados do objeto (R12)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    E a descrição ou situação de um objeto foi modificada
    Quando ele consulta o log de alterações do objeto
    Então o sistema exibe o valor anterior, o valor novo, o autor da alteração, a data e a hora

  Cenário: Comunidade acadêmica não acessa o histórico completo de retiradas com dados de terceiros (R08, R09)
    Dado que um aluno entrou no sistema como "COMUNIDADE_ACADEMICA"
    Quando ele tenta abrir o histórico administrativo de devoluções do SADI
    Então o sistema nega o acesso
    E mostra uma mensagem de permissão