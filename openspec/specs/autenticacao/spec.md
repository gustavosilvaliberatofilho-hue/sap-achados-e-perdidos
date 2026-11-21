# Autenticacao Specification

## Purpose
Controlar o acesso ao sistema e garantir que cada pessoa veja e execute apenas as ações permitidas para seu perfil.

## Requirements

### Requirement: Acesso mediante autenticação válida (F01, RN01)
The system SHALL permitir o acesso apenas a pessoas com autenticação válida.

#### Scenario: Login com credenciais válidas
- **WHEN** uma pessoa ativa informa matrícula e senha válidas
- **THEN** o sistema permite a entrada no sistema

#### Scenario: Login com credenciais inválidas
- **WHEN** alguém informa matrícula inexistente ou senha incorreta
- **THEN** o sistema nega o acesso, mostra a mensagem "Matrícula ou senha inválidos." e mantém a pessoa na tela de entrada

#### Scenario: Usuário inativo não entra no sistema
- **WHEN** uma pessoa inativa informa matrícula e senha corretas
- **THEN** o sistema nega o acesso e mostra a mensagem "Usuário inativo."

#### Scenario: Acesso sem autenticação a área protegida
- **WHEN** alguém tenta acessar uma funcionalidade interna sem ter entrado no sistema
- **THEN** o sistema impede o acesso e mostra a mensagem "Entre no sistema para continuar."

### Requirement: Perfil ativo define as permissões de acesso (F01, RN02, RN03)
The system MUST associar cada pessoa autenticada a um perfil ativo (`COMUNIDADE` ou `ADMIN_SADI`) e MUST bloquear ações exclusivas do `ADMIN_SADI` para pessoas com perfil `COMUNIDADE`.

#### Scenario: Login de pessoa da comunidade acadêmica
- **WHEN** uma pessoa ativa com perfil `COMUNIDADE` informa matrícula e senha válidas
- **THEN** o sistema permite a entrada e identifica o perfil como `COMUNIDADE`

#### Scenario: Login de servidor do SADI
- **WHEN** uma pessoa ativa com perfil `ADMIN_SADI` informa matrícula e senha válidas
- **THEN** o sistema permite a entrada e identifica o perfil como `ADMIN_SADI`

#### Scenario: Comunidade bloqueada em ação exclusiva do SADI
- **WHEN** uma pessoa autenticada com perfil `COMUNIDADE` tenta registrar uma devolução
- **THEN** o sistema nega a ação e mostra a mensagem "Você não tem permissão para acessar esta tela."
