# Proposal

## Why

As telas atendem às regras de negócio, mas ainda usam o visual padrão do Bootstrap, sem a identidade verde do IFMA apresentada nos PDFs do Figma "Achados e perdidos - IFMA". Consolidar essa referência em `docs/design-figma.md` e aplicá-la de forma responsiva dá ao estudante e ao servidor do SADI a mesma experiência no celular e no computador, inclusive quando o navegador mobile ativa "Para computador".

A referência visual foi enviada na conversa e não está versionada; `docs/design-figma.md` registra a direção recebida para orientar esta change sem inventar valores ausentes dos arquivos originais.

## What Changes

- Aplicar a identidade visual do Figma às telas de login e identificação de perfil, home da comunidade, busca/consulta, detalhe do item, painel SADI, gerenciar itens, registrar item e agendamento/devolução, nas funcionalidades F01–F07 e conforme `docs/03-interface.md` e `docs/design-figma.md`.
- Manter o layout vertical compacto do Figma em larguras até 768px.
- Adaptar o mesmo conteúdo para larguras acima de 768px, inclusive no modo "Para computador" do navegador mobile: navegação superior, container largo responsivo, grades de cards e indicadores e colunas em detalhes e formulários.
- Preservar integralmente rotas, identificadores, nomes de campos, textos e mensagens exigidos pelos testes; a visibilidade por perfil e as regras RN01–RN03, RN08, RN14–RN16 e RN18 continuam sendo as mesmas.
- Preservar o rótulo "Nome do Objeto", o campo "Descrição" preenchível por ambos os perfis no cadastro e visível apenas para `ADMIN_SADI` em consulta, detalhe e histórico, a edição sem alterar o local cadastrado e a exibição de datas e horas no fuso de Brasília.
- Adicionar verificações de interface para os cenários de F01–F07 em `tests/e2e/features/`, sem alterar o comportamento dos cenários existentes.

**BREAKING**: nenhuma. Rotas, contratos de dados e textos dos testes permanecem inalterados.

## Capabilities

### New Capabilities

- `interface-responsiva`: apresentação consistente das telas do SAP no celular e no computador, com identidade visual do IFMA, disposição responsiva e preservação do contrato observável das funcionalidades F01–F07.

### Modified Capabilities

Nenhuma. As regras e os requisitos existentes de `autenticacao`, `consulta-itens`, `registro-objeto`, `registro-devolucao`, `alteracao-status`, `consulta-historico` e `edicao-objeto` não mudam; apenas a apresentação passa a ter uma especificação própria.

## Impact

- Telas e layout: `src/presentation/templates/` e folha de estilos estática do app `src.presentation`; nenhuma regra em `src/domain/` ou `src/application/` é alterada.
- Banco de dados: nenhuma mudança em `docs/database-schema.sql` e nenhuma migração.
- Configuração: `config/settings.py` permanece com `LANGUAGE_CODE = "pt-br"`, `TIME_ZONE = "America/Sao_Paulo"` e `USE_TZ = True`; o CSS existente é o Bootstrap 5 já carregado pelo template base.
- Testes: cenários em `tests/e2e/features/F01-autenticacao.feature` a `F07-editar-objeto.feature` continuam válidos; verificações de largura e disposição são acrescentadas sem trocar seletores ou textos.
- Fora de escopo: novas rotas, troca de perfil, agendamento real de retirada, confirmação automática de dono, alteração de mensagens e reprodução de elementos decorativos de mockup.

## Referências

- Funcionalidades F01–F07 e regras RN01–RN19: `docs/01-escopo-e-regras.md`.
- Telas e textos: `docs/03-interface.md`.
- Direção visual: `docs/design-figma.md`.
- Cenários de aceite: `tests/e2e/features/F01-autenticacao.feature` a `tests/e2e/features/F07-editar-objeto.feature`.
