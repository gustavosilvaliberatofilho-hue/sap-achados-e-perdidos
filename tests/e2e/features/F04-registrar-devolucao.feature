# language: pt
# F04 — Registrar devolução/retirada de objeto (R05, R06, R09, R12)

Funcionalidade: Registrar a devolução de um objeto ao proprietário

  Contexto:
    Dado que existem objetos cadastrados e validados no sistema:
      | descricao            | local      | data       | status     |
      | Garrafa térmica azul | Biblioteca | 05/10/2026 | DISPONIVEL |

  Cenário: Servidor do SADI registra devolução com sucesso (R05, R06)
    Dado que um servidor do SADI entrou no sistema
    Quando ele registra a devolução do item "Garrafa térmica azul" para a matrícula "2025101001"
    Então o sistema cria uma solicitacao_retirada com status "CONCLUIDA" para essa matrícula
    E a retirada fica ligada à solicitação na mesma operação
    E o sistema atualiza a situação do item para "RETIRADO"
    E salva no histórico a matrícula "2025101001", a data, a hora e o servidor responsável
    E o sistema mostra o aviso "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho."
    E o sistema mostra a mensagem "Devolução registrada com sucesso."

  Cenário: Não permitir devolução sem matrícula do retirante (R05, R09)
    Dado que um servidor do SADI entrou no sistema
    Quando ele tenta registrar a devolução do item "Garrafa térmica azul" sem informar a matrícula
    Então o sistema não permite concluir a devolução
    E mostra a mensagem "Informe a matrícula da pessoa responsável pela retirada."

  Cenário: Não permitir devolver um objeto que já foi retirado (R05, R09)
    Dado que o objeto "Garrafa térmica azul" já está com situação "RETIRADO"
    E um servidor do SADI entrou no sistema
    Quando ele tenta registrar uma nova devolução para esse mesmo item
    Então o sistema não permite a operação
    E mostra a mensagem "Este item já foi retirado."

  Cenário: Não permitir devolução para matrícula inexistente (R05, R06)
    Dado que um servidor do SADI entrou no sistema
    Quando ele tenta registrar a devolução do item "Garrafa térmica azul" para a matrícula "0000000"
    Então o sistema não permite concluir a devolução
    E mostra a mensagem "Matrícula não encontrada."

  Cenário: Não permitir devolver item pendente de confirmação (R05, R09)
    Dado que o objeto "Garrafa térmica azul" está com situação "PENDENTE_CONFIRMACAO"
    E um servidor do SADI entrou no sistema
    Quando ele tenta registrar a devolução desse item para a matrícula "2025101001"
    Então o sistema não permite a operação
    E mostra a mensagem "Este item ainda não foi confirmado pelo SADI."

  Cenário: Comunidade acadêmica não registra devolução (R05, R09)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele tenta registrar uma devolução
    Então o sistema nega a ação
    E mostra a mensagem "Você não tem permissão para acessar esta tela."
