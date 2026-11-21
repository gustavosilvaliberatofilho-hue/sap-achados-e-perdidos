# language: pt
# F03 — Registrar objeto encontrado (R01, R04, R09)

Funcionalidade: Registrar objeto encontrado no campus

  Cenário: Comunidade acadêmica registra objeto encontrado aguardando confirmação do SADI (R01)
    Dado que Gustavo entrou no sistema como "COMUNIDADE_ACADEMICA"
    Quando ele registra um objeto encontrado com descrição "Estojo preto com canetas", local "Sala 12", data "08/10/2026" e foto "estojo.jpg"
    Então o objeto fica salvo no sistema
    E sua situação inicial fica marcada como "PENDENTE_CONFIRMACAO" para validação do SADI

  Cenário: Servidor do SADI registra objeto encontrado diretamente como disponível (R01, R04)
    Dado que um servidor entrou no sistema como "ADMIN_SADI"
    Quando ele registra um objeto encontrado com descrição "Chaveiro com duas chaves", local "Pátio Central", data "08/10/2026" e foto "chave.jpg"
    Então o objeto fica salvo no sistema
    E sua situação inicial fica marcada como "DISPONIVEL"

  Cenário: Não permitir cadastro sem informações obrigatórias (R01, R09)
    Dado que um usuário entrou no sistema
    Quando ele tenta registrar um objeto encontrado sem informar a descrição ou o local
    Então o sistema não permite salvar o registro
    E mostra uma mensagem informando os campos obrigatórios