# Consulta Itens Specification

## Purpose
Permitir que pessoas autenticadas consultem, pesquisem e visualizem os detalhes dos objetos encontrados no campus, respeitando as permissões de cada perfil.

## Requirements

### Requirement: Consulta de itens por perfil (F02, RN01, RN03, RN05, RN06, RN10)
The system SHALL exigir autenticação para acesso à consulta. Para perfil `COMUNIDADE`, the system SHALL exibir apenas objetos com situação `DISPONIVEL` e SHALL NOT exibir controle de filtro por situação. Para perfil `ADMIN_SADI`, the system SHALL permitir consultar objetos com situação `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`. The system SHALL NOT exibir itens com situação `PENDENTE_CONFIRMACAO` na consulta. O local do objeto SHALL ser exibido na lista somente para `ADMIN_SADI`; para `COMUNIDADE`, a lista SHALL mostrar descrição e data, sem o local.

#### Scenario: Visualizar lista de itens disponíveis (R02, R03, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele vê os itens marcados como `DISPONIVEL` com descrição e data
- **AND** ele não vê "Local:" na lista

#### Scenario: ADMIN_SADI vê o local na lista (R02, R06)
- **WHEN** um servidor do SADI autenticado acessa a consulta de achados e perdidos
- **THEN** ele vê "Local:" na lista junto da descrição e da data

#### Scenario: Comunidade acadêmica não vê item RETIRADO na lista (R02, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele não vê o item "Carregador USB-C"

#### Scenario: Comunidade acadêmica não usa filtro e situação forçada mostra só DISPONIVEL (R02, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele não vê controle de filtro por situação
- **WHEN** ele força a situação "RETIRADO" pelo endereço da consulta
- **THEN** ele vê apenas itens com situação `DISPONIVEL`

### Requirement: Pesquisa e filtro por perfil (F02, RN03, RN07, RN10)
The system SHALL permitir pesquisar objetos por descrição para todos os perfis autenticados e por local somente para `ADMIN_SADI`. Para perfil `COMUNIDADE`, o campo de busca SHALL ter o rótulo "Busca por descrição" e o servidor SHALL ignorar qualquer parâmetro de local enviado pelo endereço. The system SHALL permitir filtro por situação apenas para `ADMIN_SADI`, limitado a `DISPONIVEL`, `SOLICITADO` e `RETIRADO`. The system SHALL ignorar filtro de situação forçado pelo endereço para perfil `COMUNIDADE`.

#### Scenario: Pesquisar item por descrição ou local (R02)
- **WHEN** um servidor do SADI autenticado pesquisa pelo termo "Biblioteca" usando a busca por descrição ou local
- **THEN** o sistema exibe o item "Garrafa térmica azul"
- **AND** não exibe os itens de outros locais

#### Scenario: COMUNIDADE vê somente a busca por descrição (R02)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele vê o campo de busca com o rótulo "Busca por descrição"
- **AND** ele não vê opção de busca por local

#### Scenario: COMUNIDADE não encontra item por nome de local (R02)
- **WHEN** um usuário com perfil `COMUNIDADE` pesquisa pelo termo "Biblioteca"
- **THEN** o sistema não encontra itens por esse local
- **AND** mostra a mensagem "Nenhum item encontrado."

#### Scenario: COMUNIDADE não filtra por local enviado pelo endereço (R02)
- **WHEN** um usuário com perfil `COMUNIDADE` envia o parâmetro de local "Biblioteca" pelo endereço da consulta
- **THEN** o servidor ignora o parâmetro de local
- **AND** a consulta considera apenas a descrição e os itens `DISPONIVEL`

#### Scenario: Filtrar itens pela situação como ADMIN_SADI (R02, R07)
- **WHEN** um servidor do SADI autenticado filtra os objetos pela situação "RETIRADO"
- **THEN** o sistema exibe apenas o item "Carregador USB-C"

### Requirement: Visualização detalhada por perfil (F02, RN03, RN08, RN10)
The system SHALL exibir as informações do objeto necessárias para identificação e acompanhamento, incluindo o nome do objeto com o rótulo "Nome do Objeto", data, foto e situação atual. O local encontrado e a descrição detalhada com o rótulo "Descrição" SHALL ser exibidos no detalhe somente para `ADMIN_SADI`, mesmo quando a comunidade tenha preenchido as observações no cadastro; para perfil `COMUNIDADE`, o detalhe SHALL exibir o nome do objeto, a data, a foto e a situação atual, sem o local e sem as observações detalhadas (RN08, RN17). The system SHALL bloquear o acesso ao detalhe de item que não esteja `DISPONIVEL` para perfil `COMUNIDADE` e SHALL permitir que `ADMIN_SADI` acesse detalhes de itens `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`.

#### Scenario: Visualizar detalhes do objeto para identificação (R03)
- **WHEN** um usuário com perfil `COMUNIDADE` abre os detalhes do item "Garrafa térmica azul"
- **THEN** ele vê o rótulo "Nome do Objeto" com a descrição curta, a data, a foto e a situação atual
- **AND** ele não vê "Local:" nem "Descrição" no detalhe

#### Scenario: Comunidade acadêmica é bloqueada no detalhe de item RETIRADO (R03, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` tenta abrir o detalhe do item "Carregador USB-C"
- **THEN** o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."

#### Scenario: ADMIN_SADI abre detalhe de item RETIRADO (R03, R07, R10)
- **WHEN** um servidor do SADI autenticado abre os detalhes do item "Carregador USB-C"
- **THEN** ele vê o rótulo "Nome do Objeto" com a descrição curta, o rótulo "Descrição" com as observações detalhadas, o local encontrado, a data, a foto e a situação atual

### Requirement: Exibição da foto embutida (F02, RN08, RN19)
O sistema SHALL exibir a foto no detalhe e nas telas restritas diretamente a partir do valor de `midia.caminho_arquivo`, aceitando Data URI sem solicitar arquivo ao servidor e sem depender da rota de `media/`.

#### Scenario: Visualizar detalhes do objeto com foto
- **WHEN** uma pessoa autenticada abre o detalhe de um item disponível
- **THEN** a foto aparece a partir do Data URI gravado na mídia
- **AND** a tela não depende de arquivo local em `media/`
