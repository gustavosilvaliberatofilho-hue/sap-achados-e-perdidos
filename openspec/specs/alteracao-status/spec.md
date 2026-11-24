# Alteracao Status Specification

## Purpose
Permitir que servidores do SADI alterem a situação do objeto apenas nas transições aprovadas, incluindo confirmação e recusa de `PENDENTE_CONFIRMACAO` pela F05, com alerta de prazo e auditoria[cite: 9, 10].

## Requirements

### Requirement: Transições permitidas de situação (RN09, RN10)
The system SHALL aceitar, quando executada por `ADMIN_SADI`, somente as transições `PENDENTE_CONFIRMACAO` → `DISPONIVEL`, `PENDENTE_CONFIRMACAO` → `RECUSADO`, `DISPONIVEL` → `SOLICITADO` e `SOLICITADO` → `DISPONIVEL`, sem rotina automática. `RETIRADO` SHALL mudar apenas pela F04 e `RECUSADO` SHALL ser situação final.

#### Scenario: PENDENTE_CONFIRMACAO para DISPONIVEL pela tela de status
- **WHEN** um `ADMIN_SADI` escolhe "Disponível" no detalhe de um item `PENDENTE_CONFIRMACAO` após receber o objeto fisicamente
- **THEN** o sistema reaproveita o serviço de confirmação da F03, sem criar um caminho paralelo, e na mesma transação grava `id_usuario_validador`, muda a situação para `DISPONIVEL` e registra em `historico_alteracao` (RN16)
- **AND** mostra "Registro confirmado. O item está disponível."

#### Scenario: PENDENTE_CONFIRMACAO para RECUSADO pela tela de status
- **WHEN** um `ADMIN_SADI` escolhe "Recusado" no detalhe de um item `PENDENTE_CONFIRMACAO` porque o registro não foi recebido ou é inválido
- **THEN** o sistema muda a situação para `RECUSADO` e grava em `historico_alteracao` na mesma transação (RN16)
- **AND** mostra "Registro recusado."
- **AND** o item não aparece na consulta pública

#### Scenario: Recusa de registro na tela Registros pendentes
- **WHEN** um `ADMIN_SADI` chega à tela "Registros pendentes" pelo botão da tela Início, navegando pelos botões sem abrir endereço direto, e usa o botão "Recusar registro" ao lado de um registro pendente
- **THEN** o sistema usa o mesmo serviço de situação da F05 para mudar `PENDENTE_CONFIRMACAO` para `RECUSADO`, na mesma transação, e registra em `historico_alteracao` (RN16)
- **AND** mostra "Registro recusado." e remove o item da lista "Registros pendentes"

#### Scenario: DISPONIVEL para SOLICITADO
- **WHEN** um `ADMIN_SADI` escolhe "Solicitado" no detalhe de um item `DISPONIVEL`
- **THEN** o sistema muda a situação para `SOLICITADO` e mostra "Situação atualizada com sucesso."

#### Scenario: SOLICITADO volta a DISPONIVEL
- **WHEN** um `ADMIN_SADI` escolhe "Disponível" no detalhe de um item `SOLICITADO`, por desistência ou prazo de 14 dias vencido
- **THEN** o sistema muda a situação para `DISPONIVEL` sem automação e mostra "Situação atualizada com sucesso."

### Requirement: Recusa de transições inválidas (RN03, RN09)
The system SHALL recusar qualquer transição fora da lista aprovada, inclusive quando enviada à força pelo endereço, e SHALL permitir a alteração somente para `ADMIN_SADI`.

#### Scenario: Transição fora da lista enviada pelo endereço
- **WHEN** uma transição fora da lista aprovada é enviada ao servidor pelo endereço
- **THEN** o sistema não altera a situação e mostra "Esta situação não pode ser alterada por esta tela."

#### Scenario: RETIRADO não muda por esta tela
- **WHEN** um `ADMIN_SADI` tenta alterar um item `RETIRADO` pela F05
- **THEN** o sistema mantém a situação atual, não oferece o botão "Alterar situação" e recusa a ação forçada com "Esta situação não pode ser alterada por esta tela."

#### Scenario: RECUSADO não muda por esta tela
- **WHEN** um `ADMIN_SADI` tenta alterar um item `RECUSADO` pela F05
- **THEN** o sistema mantém a situação atual, não oferece o botão "Alterar situação" e recusa a ação forçada com "Esta situação não pode ser alterada por esta tela."

#### Scenario: PENDENTE_CONFIRMACAO recusa outras transições
- **WHEN** um `ADMIN_SADI` força a situação `SOLICITADO` ou `RETIRADO` em um item `PENDENTE_CONFIRMACAO` pela F05
- **THEN** o sistema mantém a situação `PENDENTE_CONFIRMACAO` e recusa a ação com "Esta situação não pode ser alterada por esta tela."

#### Scenario: COMUNIDADE tenta alterar a situação
- **WHEN** um usuário `COMUNIDADE` envia uma alteração de situação, mesmo diretamente pelo endereço
- **THEN** o servidor nega a operação e mostra "Você não tem permissão para acessar esta tela."

#### Scenario: COMUNIDADE tenta recusar registro pendente
- **WHEN** um usuário `COMUNIDADE` tenta abrir "Registros pendentes" ou usar "Recusar registro", inclusive pelo endereço
- **THEN** o servidor nega a operação, mostra "Você não tem permissão para acessar esta tela." e nenhuma situação é alterada

### Requirement: Opções oferecidas pela tela (RN09)
The system SHALL mostrar no detalhe do item, somente para `ADMIN_SADI`, o botão "Alterar situação" com as opções válidas para a situação atual.

#### Scenario: Opções por situação atual
- **WHEN** um `ADMIN_SADI` abre o detalhe de um item `PENDENTE_CONFIRMACAO`, `DISPONIVEL` ou `SOLICITADO`
- **THEN** a tela oferece "Disponível" e "Recusado" para `PENDENTE_CONFIRMACAO`, somente "Solicitado" para `DISPONIVEL` e somente "Disponível" para `SOLICITADO`
- **AND** o botão "Alterar situação" não aparece para `RETIRADO` ou `RECUSADO`

#### Scenario: Botões em Registros pendentes
- **WHEN** um `ADMIN_SADI` abre a tela "Registros pendentes" pelo botão da tela Início
- **THEN** cada registro mostra, ao lado de "Confirmar registro", o botão "Recusar registro"
- **AND** a COMUNIDADE não vê "Confirmar registro" nem "Recusar registro"

### Requirement: Alerta de item solicitado (RN10)
The system SHALL exibir, no detalhe do item e na lista do SADI, o texto "Solicitado há X dias" para itens `SOLICITADO`, calculando X a partir do último registro de `historico_alteracao` em que `campo_alterado = 'status_atual'` e `valor_novo = 'SOLICITADO'`. Quando X passa de 14, o sistema SHALL acrescentar "Prazo de 14 dias vencido", nunca usando apenas cor.

#### Scenario: Item solicitado recente
- **WHEN** um `ADMIN_SADI` vê um item `SOLICITADO` cujo último registro de solicitação ocorreu há menos de 14 dias
- **THEN** o detalhe e a lista do SADI mostram "Solicitado há X dias" sem "Prazo de 14 dias vencido"

#### Scenario: Prazo de 14 dias vencido
- **WHEN** um `ADMIN_SADI` vê um item `SOLICITADO` cujo último registro de solicitação ocorreu há mais de 14 dias
- **THEN** o detalhe e a lista do SADI mostram "Solicitado há X dias" e também "Prazo de 14 dias vencido"
- **AND** a situação do item continua `SOLICITADO` até alteração manual do `ADMIN_SADI`

### Requirement: Auditoria da alteração (RN16)
The system SHALL gravar, para cada mudança de situação admitida, um registro em `historico_alteracao` com `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario` e `id_objeto`. Na confirmação de `PENDENTE_CONFIRMACAO`, o registro de `id_usuario_validador` SHALL ser gravado na mesma transação da mudança para `DISPONIVEL`, pelo serviço reaproveitado da F03.

#### Scenario: Registro de histórico da mudança
- **WHEN** um `ADMIN_SADI` altera a situação de um item
- **THEN** o sistema grava `campo_alterado = 'status_atual'`, `valor_anterior`, `valor_novo`, `id_usuario` do servidor, `id_objeto` do item e a data/hora da alteração
- **AND** o registro não pode ser alterado nem apagado

#### Scenario: Registro de histórico da confirmação pela F05
- **WHEN** um `ADMIN_SADI` confirma um item `PENDENTE_CONFIRMACAO` pela F05
- **THEN** o sistema grava `valor_anterior = 'PENDENTE_CONFIRMACAO'`, `valor_novo = 'DISPONIVEL'`, `id_usuario` do servidor e `id_objeto` do item
- **AND** grava `id_usuario_validador` com o servidor na mesma transação, sem registro paralelo

#### Scenario: Registro de histórico da recusa pela F05
- **WHEN** um `ADMIN_SADI` recusa um item `PENDENTE_CONFIRMACAO` pela F05
- **THEN** o sistema grava `valor_anterior = 'PENDENTE_CONFIRMACAO'`, `valor_novo = 'RECUSADO'`, `id_usuario` do servidor e `id_objeto` do item na mesma transação
