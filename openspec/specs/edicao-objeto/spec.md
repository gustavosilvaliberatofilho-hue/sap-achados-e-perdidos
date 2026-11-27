# Edicao Objeto Specification

## Purpose

Permitir que o `ADMIN_SADI` corrija ou complemente os dados de um objeto com
rastreabilidade completa, sem alterar a situação do item nem o histórico já
registrado (RN03, RN09, RN15, RN16).

## Requirements

### Requirement: Abertura da tela de edição (RN03, RN15, RN18)

The system SHALL exibir o botão "Editar objeto" no detalhe do item somente para `ADMIN_SADI`. O sistema SHALL abrir o formulário pelo caminho Início → "Consultar itens" → detalhe do item → "Editar objeto", com o rótulo "Nome do Objeto" preenchido e `maxlength="150"`, a ajuda "Até 150 caracteres.", o rótulo "Descrição" com as observações, a data, a foto atual e o local cadastrado apenas como informação, sem campo editável para o local.

#### Scenario: ADMIN_SADI abre a edição pelo botão do detalhe
- **WHEN** um `ADMIN_SADI` abre o detalhe de um item e usa o botão "Editar objeto"
- **THEN** o formulário mostra "Nome do Objeto" com `maxlength="150"` e "Até 150 caracteres.", "Descrição", a data, a foto atual e o local cadastrado sem campo para alterá-lo

#### Scenario: COMUNIDADE não vê o botão de edição
- **WHEN** um usuário `COMUNIDADE` abre o detalhe de um item
- **THEN** o botão "Editar objeto" não é exibido

### Requirement: Rótulos e visibilidade no detalhe do item (RN03, RN08, RN17, RN18)

The system SHALL exibir a descrição curta do objeto com o rótulo "Nome do Objeto" para todos os perfis autorizados. O sistema SHALL exibir o campo "Descrição", com as observações e características detalhadas do objeto, somente para `ADMIN_SADI`; para `COMUNIDADE`, o campo SHALL ficar oculto na tela e ausente dos dados enviados à apresentação.

#### Scenario: ADMIN_SADI vê o nome e a descrição detalhada no detalhe
- **WHEN** um `ADMIN_SADI` abre o detalhe de um item com observações cadastradas
- **THEN** o detalhe mostra o rótulo "Nome do Objeto" com a descrição curta
- **AND** o detalhe mostra o rótulo "Descrição" com as observações do objeto

#### Scenario: COMUNIDADE não vê a descrição detalhada no detalhe
- **WHEN** um usuário `COMUNIDADE` abre o detalhe de um item disponível com observações cadastradas
- **THEN** o detalhe mostra o rótulo "Nome do Objeto" com a descrição curta
- **AND** o rótulo "Descrição", as observações e os valores das observações não são exibidos

### Requirement: Proteção da rota de edição (RN01, RN03, RN17)

The system SHALL exigir login e perfil `ADMIN_SADI` na rota de edição, inclusive quando o endereço é aberto diretamente. A COMUNIDADE SHALL receber "Você não tem permissão para acessar esta tela." e a pessoa sem login SHALL receber "Entre no sistema para continuar.".

#### Scenario: COMUNIDADE força o endereço da tela de edição
- **WHEN** um usuário `COMUNIDADE` abre diretamente o endereço da tela "Editar objeto" de um item
- **THEN** o servidor nega o acesso e mostra "Você não tem permissão para acessar esta tela."
- **AND** os dados do objeto permanecem com os valores anteriores

#### Scenario: Pessoa sem login tenta editar
- **WHEN** alguém sem login abre o endereço da tela "Editar objeto" de um item
- **THEN** o sistema mostra "Entre no sistema para continuar." e não exibe o formulário

### Requirement: Campos obrigatórios da edição (RN04, RN15, RN18)

The system SHALL exigir nome do objeto e data não vazios antes de salvar. Se algum estiver vazio, o sistema SHALL mostrar "Preencha o nome do objeto e a data.", manter os dados anteriores, preservar o local cadastrado e não gravar registro novo em `historico_alteracao`.

#### Scenario: Tentativa de salvar com o nome do objeto vazio
- **WHEN** o `ADMIN_SADI` salva a edição deixando "Nome do Objeto" em branco
- **THEN** o sistema mostra "Preencha o nome do objeto e a data."
- **AND** o nome anterior do objeto é mantido e nenhuma alteração é gravada

#### Scenario: Tentativa de salvar com a data vazia
- **WHEN** o `ADMIN_SADI` salva a edição sem data
- **THEN** o sistema rejeita a alteração com a mesma mensagem dos campos obrigatórios
- **AND** o local cadastrado permanece com o valor anterior

### Requirement: Limite do nome do objeto na edição (RN04, RN18)

O formulário e o domínio da edição SHALL aplicar o mesmo limite de 150 caracteres do cadastro ao "Nome do Objeto". O sistema SHALL mostrar "O nome do objeto deve ter no máximo 150 caracteres." e não gravar alteração nem histórico quando o nome enviado ultrapassar o limite.

#### Scenario: Nome do objeto acima do limite na edição
- **WHEN** o `ADMIN_SADI` salva a edição com mais de 150 caracteres no "Nome do Objeto"
- **THEN** o sistema mostra "O nome do objeto deve ter no máximo 150 caracteres."
- **AND** o objeto e o histórico permanecem com os valores anteriores

### Requirement: Atualização somente dos campos modificados (RN04, RN15, RN16)

The system SHALL comparar os valores atuais com os enviados e SHALL atualizar somente `descricao`, `data_encontrado`, `observacoes` e `caminho_arquivo` quando houver mudança. O sistema SHALL NOT alterar `id_local`, mesmo que um valor seja enviado pelo endereço ou pelo formulário forçado. Ao salvar, o sistema SHALL mostrar "Objeto atualizado com sucesso."; sem mudança, nenhum registro novo de histórico SHALL ser criado.

#### Scenario: Servidor complementa o nome do objeto e as observações
- **WHEN** o `ADMIN_SADI` altera "Nome do Objeto" e "Descrição" de um objeto e salva
- **THEN** o objeto passa a mostrar os novos valores
- **AND** apenas `descricao` e `observacoes` recebem novas linhas em `historico_alteracao`
- **AND** `id_local` permanece com o identificador cadastrado

#### Scenario: Local enviado à força é ignorado
- **WHEN** o `ADMIN_SADI` envia um `id_local` diferente pelo formulário forçado
- **THEN** o local do objeto continua com o valor cadastrado
- **AND** nenhuma linha de `id_local` é acrescentada em `historico_alteracao`

#### Scenario: Servidor salva sem alterar nenhum campo
- **WHEN** o `ADMIN_SADI` salva o formulário sem mudar nenhum valor
- **THEN** o sistema mostra "Objeto atualizado com sucesso."
- **AND** nenhuma linha nova é acrescentada em `historico_alteracao`

### Requirement: Auditoria da edição (RN16)

The system SHALL gravar, na mesma transação da atualização, uma linha em `historico_alteracao` por campo modificado com `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario`, `id_objeto` e `data_hora`. Se a gravação falhar, o objeto SHALL permanecer com os valores anteriores.

#### Scenario: Duas mudanças geram duas linhas de histórico
- **WHEN** o `ADMIN_SADI` altera descrição e observações e salva
- **THEN** `historico_alteracao` registra uma linha para `descricao` e outra para `observacoes`
- **AND** cada linha traz valor anterior, valor novo, o servidor, o objeto e a data/hora

#### Scenario: Falha na auditoria cancela a edição
- **WHEN** a gravação de uma linha de `historico_alteracao` falha durante o salvamento
- **THEN** nenhuma alteração do objeto é confirmada

### Requirement: Horário de Brasília na exibição (RN18)

The system SHALL configurar `TIME_ZONE = "America/Sao_Paulo"` com `USE_TZ = True` e SHALL converter para o horário de Brasília toda data/hora exibida, inclusive o histórico de alterações da edição e a consulta desse histórico.

#### Scenario: Data/hora da auditoria aparece em Brasília
- **WHEN** uma alteração da F07 é gravada com data/hora ISO em UTC
- **THEN** a tela de histórico mostra a data/hora convertida para `America/Sao_Paulo`
- **AND** a consulta geral de histórico usa a mesma conversão

### Requirement: Substituição da foto na edição (F07, RN04, RN15, RN16)

O sistema SHALL manter a foto atual quando nenhuma nova imagem for enviada. Quando o `ADMIN_SADI` enviar nova imagem válida, o sistema SHALL gravar o Data URI correspondente na mídia e SHALL registrar a diferença de `caminho_arquivo` em `historico_alteracao` com usuário, data, hora e id do objeto. A edição SHALL NOT gravar arquivo local em `media/`. O objeto SHALL sempre permanecer com pelo menos uma foto.

#### Scenario: Edição sem nova foto
- **WHEN** o `ADMIN_SADI` salva alterações sem escolher nova foto
- **THEN** o Data URI da foto atual é mantido e nenhuma linha de `caminho_arquivo` é criada

#### Scenario: Substituição da foto
- **WHEN** o `ADMIN_SADI` envia uma nova foto válida e salva
- **THEN** a mídia passa a conter o novo Data URI
- **AND** `historico_alteracao` registra `caminho_arquivo` com o valor anterior e o novo

### Requirement: Situação preservada e histórico imutável (RN09, RN11, RN16)

The system SHALL NOT alterar `status_atual`, `id_usuario_validador` nem retiradas na F07. A edição SHALL ser permitida em qualquer situação, inclusive `RETIRADO` e `RECUSADO`, e SHALL apenas acrescentar linhas em `historico_alteracao`, nunca editar ou apagar as existentes.

#### Scenario: Edição de item RETIRADO preserva a retirada
- **WHEN** o `ADMIN_SADI` corrige a descrição de um item `RETIRADO`
- **THEN** a situação continua `RETIRADO` e a retirada registrada continua ligada ao item
- **AND** o valor anterior da descrição permanece em `historico_alteracao`

#### Scenario: Registros antigos de histórico permanecem inalterados
- **WHEN** o `ADMIN_SADI` edita um objeto que já possui registros em `historico_alteracao`
- **THEN** os registros antigos conservam seus valores originais
- **AND** novas linhas são acrescentadas sem edição ou exclusão das antigas
