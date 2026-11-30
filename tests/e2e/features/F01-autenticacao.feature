# language: pt
# F01 — Login e controle de acesso (RN01, RN02, RN03)

Funcionalidade: Entrar no sistema

  Cenário: Login com dados corretos de membro da comunidade acadêmica (RN01, RN02)
    Dado que existe um usuário ativo com matrícula "2025101001", senha "Senha@123" e perfil "COMUNIDADE"
    Quando ele informa a matrícula e a senha corretas
    Então ele entra no sistema
    E vê que o seu perfil é "COMUNIDADE"

  Cenário: Login com dados corretos de servidor do SADI (RN01, RN02)
    Dado que existe um servidor ativo do SADI com matrícula "1987654", senha "Senha@123" e perfil "ADMIN_SADI"
    Quando ele informa a matrícula e a senha corretas
    Então ele entra no sistema
    E vê que o seu perfil é "ADMIN_SADI"

  Cenário: Login com letras, números e símbolos na matrícula e na senha (RN01, RN18)
    Dado que existe um usuário ativo com matrícula "ALU@2026-IFMA!", senha "Senha@123!" e perfil "COMUNIDADE"
    Quando ele informa a matrícula e a senha corretas
    Então ele entra no sistema
    E vê que o seu perfil é "COMUNIDADE"

  Cenário: Login com dados incorretos (RN01)
    Dado que não existe um usuário cadastrado com a matrícula "0000000"
    Quando alguém tenta entrar com a matrícula "0000000" e a senha "Senha@123"
    Então o sistema mostra a mensagem "Matrícula ou senha inválidos."
    E a pessoa continua na tela de entrada

  Cenário: Usuário inativo não entra no sistema (RN01)
    Dado que existe um usuário inativo com matrícula "2025101099" e senha "Senha@123"
    Quando ele tenta entrar com a matrícula "2025101099" e a senha "Senha@123"
    Então o sistema mostra a mensagem "Usuário inativo."
    E o acesso é negado

  Cenário: Área protegida exige autenticação (RN01)
    Quando alguém tenta acessar a tela de registrar objeto sem ter entrado no sistema
    Então o sistema mostra a mensagem "Entre no sistema para continuar."
    E o acesso à funcionalidade interna é impedido

  Cenário: Usuário da comunidade acadêmica não registra devolução (RN01, RN02, RN03)
    Dado que Gustavo entrou no sistema com perfil "COMUNIDADE"
    Quando ele tenta registrar uma devolução
    Então o sistema nega a ação
    E mostra a mensagem "Você não tem permissão para acessar esta tela."