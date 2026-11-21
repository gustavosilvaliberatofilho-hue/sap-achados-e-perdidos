# Spec Delta

## Purpose
Permitir que usuários autenticados consultem, pesquisem e visualizem os detalhes dos objetos encontrados no campus de forma clara e rápida[cite: 9, 10].

## ADDED Requirements

### Requirement: Listagem e pesquisa de objetos cadastrados (RN02, RN10, RN11)
The system SHALL permitir consultar os objetos cadastrados e filtrar ou pesquisar por descrição, local encontrado ou situação atual (`DISPONIVEL`, `SOLICITADO`, `RETIRADO`)[cite: 9, 10].

#### Scenario: Listar itens disponíveis
- **WHEN** um usuário autenticado acessa a página de consulta de itens
- **THEN** o sistema exibe de forma organizada os objetos disponíveis com descrição, local e data em que foram encontrados[cite: 9, 10]

#### Scenario: Pesquisar por descrição ou local
- **WHEN** o usuário informa um termo de busca por descrição ou local
- **THEN** o sistema retorna apenas os registros compatíveis com o filtro informado[cite: 10]

### Requirement: Visualização detalhada para identificação (RN03, RN07)
The system SHALL exibir os detalhes completos de um objeto selecionado, incluindo características, local, data, mídia associada e situação atual[cite: 10].

#### Scenario: Abrir detalhes de um objeto
- **WHEN** o usuário seleciona um objeto na listagem
- **THEN** o sistema apresenta suas informações completas e foto/mídia para auxiliar na identificação pelo possível proprietário[cite: 10]