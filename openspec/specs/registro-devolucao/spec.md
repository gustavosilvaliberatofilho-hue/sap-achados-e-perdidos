# Registro Devolucao Specification

## Purpose
Formalizar a devolução de objetos pelo SADI, vinculando a matrícula do retirante, criando a solicitação concluída e consolidando o registro no histórico[cite: 9, 10].

## Requirements

### Requirement: Permissão para registrar devolução (RN03, RN12)
The system MUST permitir apenas ao perfil `ADMIN_SADI` abrir a tela e registrar a devolução. A conferência do dono permanece decisão do servidor do SADI (`RN12`), com o aviso "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho."

#### Scenario: Comunidade bloqueada
- **WHEN** um usuário `COMUNIDADE` tenta registrar uma devolução
- **THEN** o sistema nega a ação e mostra "Você não tem permissão para acessar esta tela."

### Requirement: Contrato da devolução na mesma operação (RN11, RN16)
The system MUST criar `solicitacao_retirada` (`id_objeto`, `id_usuario_solicitando`, `id_usuario_analista`, `status_solicitacao = 'CONCLUIDA'`) para o usuário da matrícula, gravar `retirada` (`id_solicitacao`, `id_objeto`, `matricula_retirante`, `id_usuario_sadi`, `data_hora_retirada`) ligada à solicitação, alterar `objeto.status_atual` para `RETIRADO` e registrar em `historico_alteracao` (`RN16`), tudo na mesma operação.

#### Scenario: Servidor do SADI conclui devolução com sucesso
- **WHEN** um servidor `ADMIN_SADI` registra a devolução de um objeto `DISPONIVEL` ou `SOLICITADO` para a matrícula de um usuário cadastrado
- **THEN** o sistema cria `solicitacao_retirada` com status `CONCLUIDA`, grava `retirada` ligada à solicitação, altera `objeto.status_atual` para `RETIRADO`, registra em `historico_alteracao` (`RN16`), mostra o aviso "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho." e a mensagem "Devolução registrada com sucesso."

### Requirement: Validações antes da devolução (RN11, RN12)
The system MUST exigir matrícula de usuário cadastrado e MUST aceitar apenas objetos com situação `DISPONIVEL` ou `SOLICITADO`.

#### Scenario: Matrícula vazia
- **WHEN** o servidor omite a matrícula do retirante
- **THEN** o sistema impede a devolução e mostra "Informe a matrícula da pessoa responsável pela retirada."

#### Scenario: Item já retirado
- **WHEN** o servidor tenta devolver um objeto com situação `RETIRADO`
- **THEN** o sistema impede a operação e mostra "Este item já foi retirado."

#### Scenario: Matrícula inexistente
- **WHEN** o servidor informa uma matrícula que não pertence a usuário cadastrado
- **THEN** o sistema impede a devolução e mostra "Matrícula não encontrada."

#### Scenario: Item pendente de confirmação
- **WHEN** o servidor tenta devolver um objeto com situação `PENDENTE_CONFIRMACAO`
- **THEN** o sistema impede a operação e mostra "Este item ainda não foi confirmado pelo SADI."
