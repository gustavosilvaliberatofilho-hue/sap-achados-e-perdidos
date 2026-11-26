# interface-responsiva Specification

## Purpose

Define a apresentação das telas do SAP no celular e no computador, com a identidade visual do IFMA e disposição responsiva, preservando as regras, os textos e os caminhos das funcionalidades F01–F07.

## Requirements

### Requirement: Identidade visual do IFMA nas telas (F01–F07, RN18)

The system SHALL apresentar, em todas as telas autenticadas e na tela de entrada, a identidade visual descrita em `docs/design-figma.md`: verde institucional do IFMA, fundos claros, cartões arredondados, tipografia limpa e hierarquia entre título da tela, título de cartão, texto de apoio e rótulos. The system SHALL NOT reproduzir elementos decorativos de mockup, como barra de hora "9:41", teclado desenhado ou moldura de celular.

#### Scenario: Entrar no sistema com a identidade do IFMA (F01-autenticacao.feature)
- **WHEN** uma pessoa abre a tela de entrada em qualquer largura
- **THEN** ela vê o nome do sistema, os campos "Matrícula" e "Senha" e o botão "Entrar" em um cartão com a identidade visual do IFMA

#### Scenario: Home da comunidade com hierarquia clara (F01-autenticacao.feature)
- **WHEN** uma pessoa da comunidade entra no sistema e chega à tela Início
- **THEN** ela vê seu perfil identificado e os botões "Consultar itens" e "Registrar objeto" com a ação principal em destaque
- **AND** não vê ações exclusivas do SADI

### Requirement: Disposição vertical compacta no celular (F02, F03, F04, RN18)

The system SHALL organizar o conteúdo em uma coluna quando a largura da janela for de até 768px, mantendo cartões e botões compactos e a página sem rolagem horizontal. The system SHALL manter os mesmos textos e identificadores de cada tela, alterando apenas a disposição.

#### Scenario: Consultar itens no celular (F02-consultar-itens.feature)
- **WHEN** uma pessoa autenticada abre a consulta com largura de 390px
- **THEN** o campo "Busca por descrição" e a lista de itens aparecem empilhados em uma coluna
- **AND** a lista continua mostrando "Nenhum item encontrado." quando não há resultado

#### Scenario: Registrar objeto no celular (F03-registrar-objeto.feature)
- **WHEN** uma pessoa autenticada abre o formulário de registro com largura de 390px
- **THEN** os campos "Nome do Objeto", "Local", "Data" e "Foto do objeto" aparecem em coluna única
- **AND** o botão "Registrar objeto" continua disponível ao final do formulário

### Requirement: Adaptação para computador, inclusive no modo "Para computador" (F01–F07, RN18)

The system SHALL adotar a disposição de computador quando a largura da janela for maior que 768px, com barra de navegação superior, container largo responsivo, cards e indicadores em colunas e a mesma identidade visual do celular. The system SHALL decidir a disposição pela largura da janela, de modo que ativar "Para computador" no navegador mobile resulte na disposição de computador e voltar à largura de celular restaure a disposição compacta.

#### Scenario: Ativar "Para computador" no navegador mobile (F02-consultar-itens.feature)
- **WHEN** o navegador de um celular passa a renderizar a consulta com largura de 1280px
- **THEN** a barra de navegação superior aparece e os cards de itens são organizados em colunas
- **AND** os textos, rótulos e identificadores da tela permanecem os mesmos do celular

#### Scenario: Voltar à largura de celular (F01-autenticacao.feature)
- **WHEN** a janela do navegador volta para 390px depois de exibir a tela de computador
- **THEN** a tela volta à disposição vertical compacta do celular
- **AND** o botão "Entrar" permanece com o mesmo texto e a mesma ação

#### Scenario: Painel SADI em colunas no computador (F03-registrar-objeto.feature, F06-consultar-historico.feature)
- **WHEN** um servidor do SADI abre "Registros pendentes" ou "Consultar histórico" com largura de 1280px
- **THEN** os cards ou indicadores aparecem em grade com colunas
- **AND** os botões "Confirmar registro" e "Recusar registro" continuam no cartão de cada registro

### Requirement: Detalhe do item e formulários organizados em colunas (F02, F04, F07, RN08, RN15)

The system SHALL mostrar, em largura acima de 768px, foto e informações do item em colunas no detalhe e nos formulários de devolução e edição; em largura de até 768px, SHALL empilhar esse conteúdo. The system SHALL manter o rótulo "Nome do Objeto", exibir "Descrição" e "Local encontrado" somente para `ADMIN_SADI` e SHALL NOT oferecer campo para alterar o local cadastrado na edição.

#### Scenario: Detalhe do item para a comunidade (F02-consultar-itens.feature)
- **WHEN** uma pessoa da comunidade abre o detalhe de item disponível em 1280px
- **THEN** a foto fica em uma coluna e "Nome do Objeto", data e situação na outra
- **AND** não aparecem "Descrição", "Local encontrado" nem ações do SADI

#### Scenario: Detalhe do item para o SADI (F02-consultar-itens.feature)
- **WHEN** um servidor do SADI abre o detalhe de item em 1280px
- **THEN** ele vê "Descrição" com as observações detalhadas e "Local encontrado" na coluna de informações
- **AND** as ações "Editar objeto", "Alterar situação", "Registrar devolução" e "Ver histórico" continuam disponíveis quando permitidas

#### Scenario: Formulário de devolução em colunas (F04-registrar-devolucao.feature)
- **WHEN** um servidor do SADI abre a etapa de matrícula da devolução em 1280px
- **THEN** o item aparece em uma coluna e o campo "Matrícula da pessoa responsável pela retirada" com o aviso na outra
- **AND** o botão "Registrar devolução" continua exigindo confirmação humana

#### Scenario: Editar objeto preservando o local (F07-editar-objeto.feature)
- **WHEN** um servidor do SADI abre o formulário de edição em 1280px
- **THEN** "Nome do Objeto", "Data" e "Descrição" aparecem organizados em colunas e o local cadastrado aparece somente como informação
- **AND** não há campo para alterar o local nem controle de situação no formulário

### Requirement: Contrato de rotas, identificadores e textos (F01–F07, RN01–RN05, RN09–RN11, RN14)

The system SHALL manter inalterados, em qualquer largura, as rotas e os nomes de rota existentes, os identificadores e nomes de campos usados pelos testes e os textos de rótulos, botões e mensagens das funcionalidades F01–F07. The system SHALL NOT renomear, esconder por largura ou substituir nenhum desses elementos por ocasião da adaptação visual.

#### Scenario: Identificadores da entrada e da busca (F01-autenticacao.feature, F02-consultar-itens.feature)
- **WHEN** um teste abre a entrada e a consulta em 390px ou em 1280px
- **THEN** encontra `#matricula`, `#senha`, `#q` e o botão de envio com os mesmos nomes e textos

#### Scenario: Identificadores das ações do SADI (F03-registrar-objeto.feature, F05-alterar-status.feature, F07-editar-objeto.feature)
- **WHEN** um servidor do SADI abre registros pendentes, detalhe do item e edição em qualquer largura
- **THEN** encontra `#botao-confirmar-registro`, `#botao-recusar-registro`, `#situacao-nova`, `#botao-alterar-situacao`, `#observacoes` e `#botao-salvar-alteracoes`

#### Scenario: Estruturas exigidas nos testes (F02-consultar-itens.feature, F06-consultar-historico.feature)
- **WHEN** um teste consulta a interface em qualquer largura
- **THEN** a lista de itens continua usando `a.list-group-item`, os botões da Início continuam em `#botoes-inicio > a` e os blocos de histórico continuam com `#bloco-retiradas` e `#bloco-alteracoes`

### Requirement: Visibilidade por perfil em qualquer largura (F02, F03, F05, F06, RN01–RN03, RN08, RN14)

The system SHALL aplicar as mesmas regras de perfil no celular e no computador: a comunidade SHALL ver apenas itens "Disponível", sem filtro de situação, sem busca por local e sem "Local:" na lista; `ADMIN_SADI` SHALL ver local, observações e ações permitidas. The system SHALL NOT mostrar histórico, matrículas de retirada nem ações do SADI para a comunidade em nenhuma largura.

#### Scenario: Comunidade sem filtro e sem local (F02-consultar-itens.feature)
- **WHEN** uma pessoa da comunidade abre a consulta em 1280px
- **THEN** não vê `#situacao`, "Busca por descrição ou local" nem "Local:" na lista

#### Scenario: Comunidade bloqueada em tela do SADI (F05-alterar-status.feature, F06-consultar-historico.feature)
- **WHEN** uma pessoa da comunidade força o endereço de uma tela do SADI em qualquer largura
- **THEN** recebe "Você não tem permissão para acessar esta tela."

#### Scenario: Botões do SADI na Início (F06-consultar-historico.feature)
- **WHEN** um servidor do SADI abre a Início em 390px
- **THEN** vê "Registros pendentes" e "Consultar histórico" na mesma ordem de sempre
- **AND** uma pessoa da comunidade não vê esses botões na mesma tela

### Requirement: Situação, auditoria e fuso horário na apresentação (F02, F05–F07, RN10, RN16, RN18)

The system SHALL exibir a situação do item com texto, incluindo "Solicitado há X dias" e "Prazo de 14 dias vencido" quando aplicável, em qualquer largura. The system SHALL apresentar datas e horas em `America/Sao_Paulo` (horário de Brasília) e SHALL manter a tela de histórico somente leitura, sem controles de edição ou exclusão.

#### Scenario: Alerta de prazo no detalhe (F02-consultar-itens.feature)
- **WHEN** um servidor do SADI abre em 1280px o detalhe de item solicitado há mais de 14 dias
- **THEN** vê "Solicitado há 20 dias" e "Prazo de 14 dias vencido" por escrito
- **AND** a situação não é indicada apenas por cor

#### Scenario: Histórico em horário de Brasília (F06-consultar-historico.feature, F07-editar-objeto.feature)
- **WHEN** uma alteração foi registrada com horário UTC de 14:30
- **THEN** a tela de histórico mostra 11:30 em `dd/mm/yyyy HH:MM`
- **AND** não apresenta controles para editar ou apagar o histórico

#### Scenario: Edição sem gerar mudança de local (F07-editar-objeto.feature)
- **WHEN** um servidor do SADI salva alterações no nome do objeto em 390px
- **THEN** a mensagem "Objeto atualizado com sucesso." aparece
- **AND** o local cadastrado continua o mesmo e nenhuma linha de `id_local` aparece no histórico
