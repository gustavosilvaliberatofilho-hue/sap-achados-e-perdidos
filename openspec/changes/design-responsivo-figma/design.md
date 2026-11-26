# Design

## Context

Ver `proposal.md` para a motivação e `docs/design-figma.md` para a referência visual. O projeto usa Django 5 com Django Templates, Bootstrap 5.3.3 carregado por CDN no template base e nenhuma folha de estilos própria. O viewport já está declarado, as mensagens usam `role="alert"` e o layout atual depende das classes `col-md-*` do Bootstrap.

A implementação é limitada à apresentação: `src/domain/`, `src/application/`, `src/infrastructure/`, `docs/database-schema.sql` e `config/settings.py` não mudam. Os testes de ponta a ponta usam Playwright e localizam elementos por IDs, papéis acessíveis, texto exato, classes específicas (`a.list-group-item`, `article.card`), filhos diretos (`#botoes-inicio > a`) e ordem de linhas/células. Qualquer mudança estrutural precisa preservar esse contrato (F01–F07, RN01–RN19).

## Goals / Non-Goals

**Goals:**

- Aplicar tokens visuais do Figma sem alterar textos nem comportamento.
- Ter uma única base de estilos para celular, com incrementos para computador a partir de 769px.
- Reagir à largura da janela, cobrindo o modo "Para computador" do navegador mobile sem detectar aparelho.
- Organizar cards/indicadores em grade e detalhes/formulários em colunas no computador.
- Manter os seletores, as rotas, os textos, a visibilidade por perfil e o fuso de Brasília exigidos pelos testes.

**Non-Goals:**

- Criar rotas, trocar perfil, agendar retirada ou alterar mensagens.
- Introduzir dependência de JavaScript, fonte externa ou framework novo.
- Alterar regras de negócio, banco de dados ou auditoria (RN16).
- Mostrar ações ou dados do SADI para a comunidade (RN03, RN08, RN14, RN17).

## Decisions

### 1. Responsividade por largura, sem detecção de aparelho

Estilos-base seguem o celular (coluna única); uma consulta de mídia para `min-width: 769px` aplica o layout de computador. Assim, ativar "Para computador" no navegador do celular basta para mudar a disposição, e reduzir a janela restaura o layout compacto.

Alternativa descartada: detectar o agente do navegador ou guardar preferência do usuário. Isso criaria um comportamento novo, exigiria estado extra e poderia divergir da largura real da janela.

### 2. Folha de estilos única, carregada pelo template base

Os tokens de cor, raio de borda, espaçamento e tipografia ficam em uma folha de estilos estática do app `src.presentation`, incluída uma vez em `autenticacao/base.html`. O Bootstrap existente permanece como base de formulários, botões e tabelas; a folha nova ajusta a identidade visual e a grade.

Alternativas descartadas: repetir `<style>` em cada template (duplicação e risco de divergência) e substituir o Bootstrap por outro framework (trabalho desnecessário e risco nos testes).

### 3. Mudança de HTML com preservação do contrato

A aplicação da grade usa classes adicionais nos containers já existentes. Não são trocadas tags, IDs, `name`, `href`, textos nem a ordem dos elementos. Em especial, permanecem `#botoes-inicio > a`, `article.card`, `a.list-group-item`, a ordem das células das tabelas de histórico e os formulários `method="get"`/`method="post"` atuais.

Alternativa descartada: reestruturar os templates em componentes novos. O ganho visual não compensaria o risco de quebrar seletores usados por F01–F07.

### 4. Mapeamento das telas do Figma para telas existentes

"Seleção de perfil" é representada pela identificação do perfil ativo (`#perfil-usuario`) com a linguagem visual dos cartões do Figma, sem escolha de perfil (RN02). "Agendamento" usa o mesmo tratamento visual das etapas de devolução (F04), sem nova rota. O painel SADI reutiliza a Início com os botões "Registros pendentes" e "Consultar histórico" (RN03, RN14). A edição mantém o local como informação (RN15).

Alternativa descartada: criar telas novas para esses nomes do Figma, o que mudaria rotas e regras e exigiria uma change separada.

### 5. Acessibilidade e fuso horário intactos

Os rótulos, o foco visível, `role="alert"`, os nomes acessíveis e o contraste são tratados na folha de estilos e nos atributos já existentes, sem esconder informação por largura. Situação continua acompanhada de texto (RN10) e datas/horas continuam sendo formatadas pela aplicação em `America/Sao_Paulo` (RN18); a camada visual não reformata valores.

Alternativa descartada: formatar datas no template ou usar cor como único indicador de situação.

### 6. Verificação em duas larguras

Os cenários existentes permanecem e novos cenários verificam 390px e 1280px, incluindo a troca de largura na mesma sessão. Testes de integração conferem status das rotas e invariantes do HTML; os testes de ponta a ponta conferem que os fluxos F01–F07 continuam funcionando nos dois tamanhos. Nenhum caso de uso novo é introduzido, portanto não há nova regra de domínio para testar unitariamente; a suíte `pytest` existente continua cobrindo as regras.

## Risks / Trade-offs

- [Os códigos exatos de cor e a fonte do Figma não estão versionados] → usar tokens nomeados em `docs/design-figma.md` e confirmar os valores nos PDFs antes de fixá-los; não inventar hexadecimal.
- [Testes exigem filhos diretos e contagem de elementos] → preservar `#botoes-inicio > a`, `article.card`, `a.list-group-item` e tabelas; rodar `pytest` e `behave` após cada grupo de tarefas.
- [Testes negam textos como "Descrição" e "Local encontrado" para a comunidade] → não adicionar legendas, títulos ou textos alternativos com essas palavras nas telas da comunidade.
- [Modo "Para computador" pode provocar rolagem horizontal no celular] → usar container fluido e tabelas com rolagem apenas dentro do bloco, nunca na página inteira.
- [Dependência do CDN do Bootstrap] → manter o link atual e não acrescentar novos recursos externos, evitando mudanças no comportamento de carregamento dos testes.
- [Mudança visual pode sugerir nova funcionalidade] → limitar "seleção de perfil" e "agendamento" à apresentação, conforme a decisão 4.

## Migration Plan

Não há migração de banco nem mudança de dados. A implementação é aditiva: incluir a folha de estilos no template base e aplicar classes nos templates, na ordem F01 → F02 → F03 → F04 → F05 → F06 → F07. Reverter significa remover o `<link>` da folha e as classes adicionadas; rotas, mensagens e registros permanecem os mesmos. Ao final, rodar `openspec validate --all`, `pytest` e `behave`.

## Open Questions

- Os valores exatos do verde institucional e da família tipográfica dos PDFs do Figma ainda não foram transcritos. Isso altera apenas os valores dos tokens, não a estrutura, os requisitos nem as tarefas.
