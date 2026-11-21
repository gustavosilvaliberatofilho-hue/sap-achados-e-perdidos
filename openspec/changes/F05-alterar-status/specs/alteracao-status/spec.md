# Spec Delta

## Purpose
Permitir que os servidores do SADI atualizem a situação dos objetos e mantenham a comunidade informada sobre o andamento até a retirada[cite: 9, 10].

## ADDED Requirements

### Requirement: Atualização controlada de situação (RN04, RN07, RN09, RN12)
The system SHALL permitir que apenas usuários com perfil `ADMIN_SADI` alterem a situação de um objeto entre os estados válidos (`PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO`, `RETIRADO`), registrando a mudança no histórico[cite: 9, 10].

#### Scenario: Servidor do SADI valida ou atualiza status do objeto
- **WHEN** um servidor `ADMIN_SADI` altera o status de um objeto (por exemplo, de `PENDENTE_CONFIRMACAO` para `DISPONIVEL` ou para `SOLICITADO`)
- **THEN** o sistema atualiza `status_atual`, preenche `id_usuario_validador` quando aplicável e grava autor, data/hora, valor anterior e valor novo no histórico[cite: 9, 10]

#### Scenario: Usuário comum tenta alterar status
- **WHEN** um usuário com perfil `COMUNIDADE` tenta modificar o status de qualquer objeto
- **THEN** o sistema bloqueia a ação e exibe mensagem de permissão negada[cite: 9, 10]