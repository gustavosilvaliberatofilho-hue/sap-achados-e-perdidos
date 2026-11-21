# Spec Delta

## Purpose
Permitir o cadastro sistematizado de objetos encontrados no campus, diferenciando registros feitos pela comunidade daqueles já validados pelo SADI[cite: 9, 10].

## ADDED Requirements

### Requirement: Cadastro de objeto encontrado (RN01, RN09)
The system SHALL permitir registrar um objeto encontrado contendo descrição obrigatória, local do campus, data em que foi encontrado e mídia (foto/vídeo)[cite: 7, 10].

#### Scenario: Comunidade registra objeto encontrado
- **WHEN** um usuário com perfil `COMUNIDADE` preenche os dados obrigatórios e salva um objeto encontrado
- **THEN** o sistema grava o registro com situação inicial `PENDENTE_CONFIRMACAO` aguardando validação do SADI[cite: 9, 10]

#### Scenario: Servidor do SADI registra objeto encontrado
- **WHEN** um usuário com perfil `ADMIN_SADI` registra um objeto encontrado
- **THEN** o sistema salva o objeto diretamente com situação `DISPONIVEL` e vincula o servidor como validador[cite: 9, 10]

#### Scenario: Validação de campos obrigatórios
- **WHEN** o usuário tenta registrar um objeto sem descrição, local ou data
- **THEN** o sistema bloqueia o salvamento e informa os campos obrigatórios[cite: 10]