# Spec Delta

## Purpose
Permitir que pessoas autenticadas consultem, pesquisem e visualizem os detalhes dos objetos encontrados no campus de forma clara e rápida.

## ADDED Requirements

### Requirement: Consulta de itens disponíveis com autenticação (F02, RN01, RN05, RN06)
The system SHALL exigir autenticação para acesso à consulta e SHALL exibir na consulta os objetos com situação `DISPONIVEL`, sem incluir itens com situação `PENDENTE_CONFIRMACAO`.

#### Scenario: Visualizar lista de itens disponíveis (RN01, RN05, RN06)
- **WHEN** um usuário autenticado acessa a consulta de achados e perdidos
- **THEN** ele vê os itens marcados como `DISPONIVEL` com descrição, local e data

### Requirement: Pesquisa e filtro de objetos (F02, RN07, RN10)
The system SHALL permitir pesquisar objetos por descrição ou local e filtrar pela situação atual do item (`PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`).

#### Scenario: Pesquisar item por descrição ou local (RN07)
- **WHEN** um usuário autenticado pesquisa pelo termo "Biblioteca"
- **THEN** o sistema exibe o item "Garrafa térmica azul"
- **AND** não exibe os itens de outros locais

#### Scenario: Filtrar itens pela situação (RN07, RN10)
- **WHEN** um usuário autenticado filtra os objetos pela situação "RETIRADO"
- **THEN** o sistema exibe apenas o item "Carregador USB-C"

### Requirement: Visualização detalhada para identificação (F02, RN08)
The system SHALL exibir as informações do objeto necessárias para identificação e acompanhamento, incluindo descrição completa, local encontrado, data, foto e situação atual.

#### Scenario: Visualizar detalhes do objeto para identificação (RN08)
- **WHEN** um usuário autenticado abre os detalhes do item "Garrafa térmica azul"
- **THEN** ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual