# language: pt
# F04 — Registrar devolução/retirada de objeto (R05, R06, R09, R12)

Funcionalidade: Registrar a devolução de um objeto ao proprietário

  Contexto:
    Dado que existe um objeto "Garrafa térmica azul" com situação "DISPONIVEL"
    E existe um aluno cadastrado com matrícula "2025101001" e nome "Gustavo Silva"

  Cenário: Servidor do SADI registra devolução vinculando à matrícula (R05, R06)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele registra a devolução do item "Garrafa térmica azul" para a matrícula "2025101001"
    Então o sistema atualiza a situação do item para "RETIRADO"
    E salva no histórico a matrícula "2025101001", a data, a hora e o servidor responsável

  Cenário: Não permitir devolução sem matrícula do retirante (R05, R09)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele tenta registrar a devolução do item "Garrafa térmica azul" sem informar a matrícula
    Então o sistema não permite concluir a devolução
    E mostra a mensagem "informe a matrícula do responsável pela retirada"

  Cenário: Não permitir devolver um objeto que já foi retirado (R05, R09)
    Dado que o objeto "Garrafa térmica azul" já está com situação "RETIRADO"
    E um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele tenta registrar uma nova devolução para esse mesmo item
    Então o sistema não permite a operação
    E mostra a mensagem "este objeto já foi retirado"