# Consulta Itens Specification

## Purpose
Permitir que pessoas autenticadas consultem, pesquisem e visualizem os detalhes dos objetos encontrados no campus, respeitando as permissões de cada perfil.

## Requirements

### Requirement: Consulta de itens por perfil (F02, RN01, RN03, RN05, RN06, RN10)
The system SHALL exigir autenticação para acesso à consulta. Para perfil `COMUNIDADE`, the system SHALL exibir apenas objetos com situação `DISPONIVEL` e SHALL NOT exibir controle de filtro por situação. Para perfil `ADMIN_SADI`, the system SHALL permitir consultar objetos com situação `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`. The system SHALL NOT exibir itens com situação `PENDENTE_CONFIRMACAO` na consulta.

#### Scenario: Visualizar lista de itens disponíveis (R02, R03, R10)
- **WHEN** um usuário autenticado acessa a consulta de achados e perdidos
- **THEN** ele vê os itens marcados como `DISPONIVEL` com descrição, local e data

#### Scenario: Comunidade acadêmica não vê item RETIRADO na lista (R02, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele não vê o item "Carregador USB-C"

#### Scenario: Comunidade acadêmica não usa filtro e situação forçada mostra só DISPONIVEL (R02, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` acessa a consulta de achados e perdidos
- **THEN** ele não vê controle de filtro por situação
- **WHEN** ele força a situação "RETIRADO" pelo endereço da consulta
- **THEN** ele vê apenas itens com situação `DISPONIVEL`

### Requirement: Pesquisa e filtro por perfil (F02, RN03, RN07, RN10)
The system SHALL permitir pesquisar objetos por descrição ou local para perfis autenticados. The system SHALL permitir filtro por situação apenas para `ADMIN_SADI`, limitado a `DISPONIVEL`, `SOLICITADO` e `RETIRADO`. The system SHALL ignorar filtro de situação forçado pelo endereço para perfil `COMUNIDADE`.

#### Scenario: Pesquisar item por descrição ou local (R02)
- **WHEN** um usuário autenticado pesquisa pelo termo "Biblioteca"
- **THEN** o sistema exibe o item "Garrafa térmica azul"
- **AND** não exibe os itens de outros locais

#### Scenario: Filtrar itens pela situação como ADMIN_SADI (R02, R07)
- **WHEN** um servidor do SADI autenticado filtra os objetos pela situação "RETIRADO"
- **THEN** o sistema exibe apenas o item "Carregador USB-C"

### Requirement: Visualização detalhada por perfil (F02, RN03, RN08, RN10)
The system SHALL exibir as informações do objeto necessárias para identificação e acompanhamento, incluindo descrição completa, local encontrado, data, foto e situação atual. The system SHALL bloquear o acesso ao detalhe de item que não esteja `DISPONIVEL` para perfil `COMUNIDADE` e SHALL permitir que `ADMIN_SADI` acesse detalhes de itens `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`.

#### Scenario: Visualizar detalhes do objeto para identificação (R03)
- **WHEN** um usuário autenticado abre os detalhes do item "Garrafa térmica azul"
- **THEN** ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual

#### Scenario: Comunidade acadêmica é bloqueada no detalhe de item RETIRADO (R03, R07, R10)
- **WHEN** um usuário com perfil `COMUNIDADE` tenta abrir o detalhe do item "Carregador USB-C"
- **THEN** o sistema mostra a mensagem "Você não tem permissão para acessar esta tela."

#### Scenario: ADMIN_SADI abre detalhe de item RETIRADO (R03, R07, R10)
- **WHEN** um servidor do SADI autenticado abre os detalhes do item "Carregador USB-C"
- **THEN** ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual
