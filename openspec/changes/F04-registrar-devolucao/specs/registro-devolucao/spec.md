# Spec Delta

## Purpose
Formalizar a devolução de objetos pelo SADI, vinculando a matrícula do retirante e consolidando o registro no histórico[cite: 9, 10].

## ADDED Requirements

### Requirement: Registro de retirada vinculado à matrícula (RN05, RN06, RN09)
The system MUST permitir apenas ao perfil `ADMIN_SADI` registrar a devolução de um objeto não retirado, exigindo a matrícula do responsável pela retirada e alterando a situação do item para `RETIRADO`[cite: 9, 10].

#### Scenario: Servidor do SADI conclui devolução com sucesso
- **WHEN** um servidor `ADMIN_SADI` registra a devolução de um objeto `DISPONIVEL` ou `SOLICITADO` informando a matrícula do retirante
- **THEN** o sistema grava a retirada com data/hora e servidor responsável, altera o status do objeto para `RETIRADO` e registra o evento no histórico[cite: 9, 10]

#### Scenario: Tentativa de devolução sem matrícula ou de item já retirado
- **WHEN** o servidor omite a matrícula do retirante ou tenta devolver um objeto que já está com situação `RETIRADO`
- **THEN** o sistema impede a operação e exibe mensagem de erro explicativa[cite: 10]