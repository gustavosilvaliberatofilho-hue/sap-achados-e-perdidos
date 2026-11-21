# Spec Delta

## Purpose
Permitir que o administrador do SADI corrija ou complemente dados dos objetos cadastrados com rastreabilidade completa[cite: 9, 10].

## ADDED Requirements

### Requirement: Edição de dados do objeto pelo SADI com auditoria (RN09, RN12)
The system SHALL permitir que apenas usuários com perfil `ADMIN_SADI` editem descrição, local, data ou observações de um objeto cadastrado, validando campos obrigatórios e gravando cada campo modificado no histórico de alterações[cite: 9, 10].

#### Scenario: Servidor do SADI complementa dados de um objeto
- **WHEN** um servidor `ADMIN_SADI` altera a descrição, local ou observações de um objeto e salva
- **THEN** o sistema atualiza o registro e salva o valor anterior, o valor novo, o autor e a data/hora em `historico_alteracao`[cite: 9, 10]

#### Scenario: Tentativa de salvar edição com campo obrigatório vazio
- **WHEN** o servidor tenta salvar a edição deixando a descrição em branco
- **THEN** o sistema rejeita a alteração e preserva os dados anteriores[cite: 10]

#### Scenario: Usuário comum tenta editar objeto
- **WHEN** um usuário `COMUNIDADE` tenta editar os dados de um objeto
- **THEN** o sistema bloqueia a operação[cite: 9, 10]