# language: pt
# F03 — Registrar objeto encontrado (R01, R04, R09)

Funcionalidade: Registrar objeto encontrado no campus

  Cenário: Comunidade registra objeto encontrado aguardando confirmação do SADI (R01)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele registra um objeto encontrado com descrição "Estojo preto com canetas", local cadastrado "Sala 12", data "08/10/2026" e foto "estojo.jpg"
    Então o objeto fica salvo no sistema
    E sua situação inicial fica marcada como "PENDENTE_CONFIRMACAO" para validação do SADI
    E o sistema mostra a mensagem "Objeto enviado. Ele aparecerá na lista depois da confirmação do SADI."

  Cenário: Servidor do SADI registra objeto encontrado diretamente como disponível (R01, R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele registra um objeto encontrado com descrição "Chaveiro com duas chaves", local cadastrado "Pátio Central", data "08/10/2026" e foto "chave.jpg"
    Então o objeto fica salvo no sistema
    E sua situação inicial fica marcada como "DISPONIVEL"
    E o id_usuario_validador fica preenchido com o servidor do SADI

  Cenário: Não permitir cadastro sem informações obrigatórias (R01, R09)
    Dado que um usuário entrou no sistema
    Quando ele tenta registrar um objeto encontrado sem informar a descrição ou o local
    Então o sistema não permite salvar o registro
    E mostra a mensagem "Preencha a descrição, o local e a data."

  Cenário: Nome do objeto com limite de 150 caracteres (R04)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele abre o formulário de registro de objeto
    Então o campo "Nome do Objeto" permite no máximo 150 caracteres
    E a ajuda "Até 150 caracteres." fica visível

  Cenário: Servidor do SADI vê a descrição detalhada no cadastro (R04)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre o formulário de registro de objeto
    Então o campo "Nome do Objeto" permite no máximo 150 caracteres
    E o campo "Descrição" fica visível no formulário de registro

  Cenário: Comunidade vê e preenche a descrição detalhada no cadastro (R04)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele abre o formulário de registro de objeto
    Então o campo "Nome do Objeto" permite no máximo 150 caracteres
    E o campo "Descrição" fica visível no formulário de registro

  Cenário: Nome do objeto acima de 150 caracteres é bloqueado (R04)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele tenta registrar um objeto com nome de 151 caracteres
    Então o sistema não permite salvar o registro
    E mostra a mensagem "O nome do objeto deve ter no máximo 150 caracteres."

  Cenário: Registro sem foto é bloqueado (R04)
    Dado que um usuário entrou no sistema
    Quando ele tenta registrar um objeto encontrado sem foto
    Então o sistema não permite salvar o registro
    E mostra a mensagem "Adicione uma foto do objeto."

  Cenário: Servidor do SADI confirma um registro pendente (R09)
    Dado que um servidor do SADI entrou no sistema
    Quando ele abre a tela "Registros pendentes"
    E ele confirma o registro pendente com o botão "Confirmar registro"
    Então o objeto passa a ficar marcado como "DISPONIVEL"
    E o id_usuario_validador fica preenchido com o servidor do SADI
    E a mudança fica registrada em historico_alteracao
    E o sistema mostra a mensagem "Registro confirmado. O item está disponível."

  Cenário: Comunidade não confirma registro (R09)
    Dado que um usuário entrou no sistema
    Quando ele tenta abrir a tela "Registros pendentes"
    Então o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."
    E nenhum registro é confirmado
