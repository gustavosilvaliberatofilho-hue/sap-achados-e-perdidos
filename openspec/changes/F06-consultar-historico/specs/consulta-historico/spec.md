# Spec Delta

## Purpose
Disponibilizar ao SADI a consulta confiável do histórico de retiradas e do registro imutável de alterações dos objetos[cite: 9, 10].

## ADDED Requirements

### Requirement: Consulta de histórico de devoluções e alterações (RN06, RN09, RN12)
The system SHALL permitir que usuários com perfil `ADMIN_SADI` consultem o histórico completo de objetos devolvidos (com matrícula do retirante, data/hora e servidor responsável) e o log de alterações realizadas nos dados, impedindo o acesso administrativo por usuários `COMUNIDADE`[cite: 9, 10].

#### Scenario: Servidor do SADI consulta histórico de devoluções
- **WHEN** um servidor `ADMIN_SADI` acessa a tela de histórico
- **THEN** o sistema exibe os objetos retirados, a matrícula de quem retirou, a data/hora da retirada e o servidor que registrou[cite: 9, 10]

#### Scenario: Servidor do SADI consulta trilha de alterações de um objeto
- **WHEN** um servidor `ADMIN_SADI` visualiza o log de alterações de um item
- **THEN** o sistema exibe campo alterado, valor anterior, valor novo, autor e data/hora, sem permitir edição ou exclusão[cite: 10]

#### Scenario: Usuário comum tenta acessar histórico administrativo
- **WHEN** um usuário `COMUNIDADE` tenta abrir o histórico de retiradas do SADI
- **THEN** o sistema nega o acesso[cite: 9, 10]