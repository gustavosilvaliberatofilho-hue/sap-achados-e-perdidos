# Consulta Histórico Specification

## Purpose
Disponibilizar ao `ADMIN_SADI` a consulta somente leitura da lista de itens com histórico e das retiradas e alterações de um item, com dados do contrato e histórico imutável (RN03, RN13, RN14, RN16, RN18)[cite: 9, 10].

## Requirements

### Requirement: Acesso ao histórico do item (RN03, RN14)
The system SHALL mostrar o botão "Ver histórico" no detalhe do item somente para `ADMIN_SADI` e SHALL abrir a tela "Histórico do item" pelo caminho Início → "Consultar itens" → detalhe do item → "Ver histórico".

#### Scenario: ADMIN_SADI chega ao histórico pelos botões
- **WHEN** um `ADMIN_SADI` abre o detalhe de um item pela tela "Consultar itens" e usa o botão "Ver histórico"
- **THEN** a tela "Histórico do item" é exibida, somente para leitura, com os blocos "Retiradas" e "Alterações"

#### Scenario: COMUNIDADE não vê o botão
- **WHEN** um usuário `COMUNIDADE` abre o detalhe de um item
- **THEN** o botão "Ver histórico" não é exibido

#### Scenario: COMUNIDADE força o endereço
- **WHEN** um usuário `COMUNIDADE` abre diretamente o endereço da tela "Histórico do item", sem passar pelo botão
- **THEN** o servidor nega o acesso e mostra "Você não tem permissão para acessar esta tela."

#### Scenario: Pessoa sem login tenta abrir o histórico
- **WHEN** alguém sem login tenta abrir a tela "Histórico do item"
- **THEN** o sistema mostra "Entre no sistema para continuar." e não exibe o histórico

### Requirement: Botão "Consultar histórico" na tela Início (RN03, RN14)
The system SHALL exibir o botão "Consultar histórico" na tela Início, ao lado de "Registros pendentes", somente para `ADMIN_SADI`. O sistema SHALL NOT exibir o botão para `COMUNIDADE` e SHALL negar o acesso direto ao endereço da tela geral com "Você não tem permissão para acessar esta tela.".

#### Scenario: ADMIN_SADI vê o botão na tela Início
- **WHEN** um `ADMIN_SADI` abre a tela Início
- **THEN** o botão "Consultar histórico" aparece ao lado de "Registros pendentes"

#### Scenario: COMUNIDADE não vê o botão na tela Início
- **WHEN** um usuário `COMUNIDADE` abre a tela Início
- **THEN** o botão "Consultar histórico" não é exibido

#### Scenario: COMUNIDADE força o endereço da tela geral
- **WHEN** um usuário `COMUNIDADE` abre diretamente o endereço da tela "Consultar histórico"
- **THEN** o servidor nega o acesso e mostra "Você não tem permissão para acessar esta tela."

### Requirement: Tela geral de histórico (RN14, RN16, RN18)
The system SHALL exibir, somente para leitura, a tela "Consultar histórico" com os itens que possuem pelo menos um registro em `historico_alteracao`, independentemente da situação (`PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO`, `RETIRADO` ou `RECUSADO`). A lista SHALL ser ordenada pela data/hora da modificação mais recente de cada item (`MAX(historico_alteracao.data_hora)`) da mais recente para a mais antiga, sem ações de editar, apagar ou salvar dados.

#### Scenario: ADMIN_SADI abre a tela geral pelos botões
- **WHEN** um `ADMIN_SADI` usa o botão "Consultar histórico" na tela Início
- **THEN** a tela "Consultar histórico" é exibida somente para leitura
- **AND** a lista mostra os itens que possuem `historico_alteracao`

#### Scenario: Lista inclui itens RECUSADO e RETIRADO
- **WHEN** um `ADMIN_SADI` consulta a lista geral com itens `RECUSADO`, `RETIRADO` e `DISPONIVEL` que possuem alterações registradas
- **THEN** a lista mostra os itens `RECUSADO` e `RETIRADO`
- **AND** os itens aparecem da modificação mais recente para a mais antiga

#### Scenario: Item sem alterações não aparece
- **WHEN** um `ADMIN_SADI` consulta a lista geral e um item não possui registros em `historico_alteracao`
- **THEN** esse item não aparece na lista

### Requirement: Pesquisa na tela geral (RN14, RN18)
The system SHALL permitir pesquisar os itens da tela "Consultar histórico" pelo nome/descrição do objeto, sem alterar os registros de histórico.

#### Scenario: Pesquisa pelo nome do objeto
- **WHEN** um `ADMIN_SADI` informa o nome/descrição de um objeto no campo de pesquisa da tela "Consultar histórico"
- **THEN** a lista mostra apenas os itens cuja descrição corresponde ao texto informado

#### Scenario: Pesquisa sem correspondência
- **WHEN** um `ADMIN_SADI` informa um nome/descrição que não corresponde a nenhum item com histórico
- **THEN** a lista não mostra itens

### Requirement: Acesso ao histórico individual a partir da lista (RN03, RN14)
The system SHALL permitir que cada item da tela "Consultar histórico" abra a tela "Histórico do item" com os blocos "Retiradas" e "Alterações" e SHALL manter o botão "Ver histórico" no detalhe do item.

#### Scenario: ADMIN_SADI abre o histórico individual pela lista
- **WHEN** um `ADMIN_SADI` abre um item da lista "Consultar histórico"
- **THEN** a tela "Histórico do item" é exibida com os blocos "Retiradas" e "Alterações"

#### Scenario: Botão "Ver histórico" permanece no detalhe
- **WHEN** um `ADMIN_SADI` abre o detalhe de um item
- **THEN** o botão "Ver histórico" continua disponível para abrir a tela "Histórico do item"

### Requirement: Retorno contextual do botão "Voltar" (RN14, RN18)
The system SHALL fazer o botão "Voltar" da tela "Histórico do item" retornar à tela "Consultar histórico" somente quando o acesso usar `?origem=historico`. Em qualquer outro caso, o botão SHALL retornar ao detalhe do item. O servidor SHALL aceitar apenas o marcador exato e SHALL NOT usar endereço enviado pelo usuário como destino.

#### Scenario: Voltar após abrir o histórico pela tela geral
- **WHEN** um `ADMIN_SADI` abre o histórico de um item pela tela "Consultar histórico" com `?origem=historico` e clica em "Voltar"
- **THEN** o sistema retorna para a tela "Consultar histórico"

#### Scenario: Voltar após abrir o histórico pelo detalhe
- **WHEN** um `ADMIN_SADI` abre o histórico pelo botão "Ver histórico" no detalhe do item e clica em "Voltar"
- **THEN** o sistema retorna para o detalhe do item

#### Scenario: Origem inválida não gera redirecionamento externo
- **WHEN** um `ADMIN_SADI` abre a tela "Histórico do item" com `origem` diferente de `historico`, inclusive um endereço externo
- **THEN** o botão "Voltar" retorna ao detalhe do item e nenhum endereço externo é usado

### Requirement: Bloco Retiradas (RN13, RN14)
The system SHALL exibir no bloco "Retiradas", para cada retirada do item, `retirada.matricula_retirante`, `retirada.id_usuario_sadi`, `retirada.data_hora_retirada` e a situação de `solicitacao_retirada` ligada por `retirada.id_solicitacao`.

#### Scenario: Retirada de item RETIRADO
- **WHEN** um `ADMIN_SADI` consulta o histórico de um item `RETIRADO` com retirada registrada
- **THEN** o bloco "Retiradas" mostra a matrícula em `matricula_retirante`, o servidor que entregou em `id_usuario_sadi`, a data e a hora em `data_hora_retirada` e a situação `CONCLUIDA` em `status_solicitacao`

#### Scenario: Item sem retirada registrada
- **WHEN** um `ADMIN_SADI` consulta o histórico de um item sem retirada
- **THEN** o sistema mostra "Nenhuma retirada registrada para este item."

### Requirement: Bloco Alterações (RN16)
The system SHALL exibir no bloco "Alterações", somente para leitura, os registros de `historico_alteracao` do `id_objeto` consultado com `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario` e `data_hora`, da mais recente para a mais antiga.

#### Scenario: Trilha de alterações do item
- **WHEN** um `ADMIN_SADI` consulta as alterações de um item com registros em `historico_alteracao`
- **THEN** o bloco "Alterações" mostra campo alterado, valor anterior, valor novo, usuário e data/hora de cada registro
- **AND** os registros aparecem da mais recente para a mais antiga, sem ação de editar ou apagar

### Requirement: Descrição detalhada no histórico (RN08, RN17)
The system SHALL exibir "Descrição" com as observações do item na tela "Histórico do item" somente para `ADMIN_SADI`. A tela é negada à `COMUNIDADE`, que SHALL NOT receber `observacoes` em nenhum contexto de histórico, mesmo tendo preenchido o campo no cadastro.

#### Scenario: ADMIN_SADI vê a descrição detalhada no histórico
- **WHEN** um `ADMIN_SADI` abre o histórico de um item com observações cadastradas
- **THEN** a tela mostra "Descrição" com as observações do item

#### Scenario: COMUNIDADE não recebe a descrição detalhada no histórico
- **WHEN** uma pessoa `COMUNIDADE` força o endereço do histórico de um item com observações cadastradas por ela
- **THEN** o sistema mostra "Você não tem permissão para acessar esta tela."
- **AND** nenhuma observação é exibida

### Requirement: Imutabilidade do histórico (RN16)
The system SHALL não alterar nem apagar registros de `historico_alteracao` em nenhuma funcionalidade e SHALL manter gatilhos equivalentes aos de `docs/database-schema.sql` que fazem `UPDATE` e `DELETE` nessa tabela falharem.

#### Scenario: UPDATE e DELETE falham no banco
- **WHEN** alguém executa `UPDATE` ou `DELETE` em `historico_alteracao`, inclusive fora da aplicação
- **THEN** o banco aborta a operação e o registro permanece com os valores originais

#### Scenario: Migrações preservam os gatilhos
- **WHEN** as migrações do Django são aplicadas em um banco novo
- **THEN** os gatilhos `trg_historico_sem_update` e `trg_historico_sem_delete` continuam existindo
- **AND** um teste comprova que `UPDATE` e `DELETE` em `historico_alteracao` falham
