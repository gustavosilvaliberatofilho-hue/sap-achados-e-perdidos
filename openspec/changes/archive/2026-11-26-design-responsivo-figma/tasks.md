# Tasks

## 1. Base visual e infraestrutura de testes

- [x] 1.1 Criar a folha de estilos estática do app `src.presentation` com tokens de verde institucional, fundo claro, cartões arredondados, tipografia e breakpoint de 769px; verificar com `pytest tests/unit/test_estilos.py` que os tokens e o breakpoint estão presentes.
- [x] 1.2 Incluir a folha uma única vez em `autenticacao/base.html` sem remover o Bootstrap, o viewport ou `role="alert"`; verificar com `pytest tests/integration/test_interface_responsiva.py` que as rotas continuam respondendo e que o HTML mantém os elementos de mensagem.
- [x] 1.3 Criar `tests/e2e/features/F08-interface-responsiva.feature` e seus steps com larguras de 390px e 1280px, incluindo a troca de largura na mesma sessão; verificar com `behave -n "Interface responsiva"`.

## 2. F01 — entrada e identificação de perfil

- [x] 2.1 Aplicar o cartão de login do Figma em `autenticacao/login.html`, mantendo `#matricula`, `#senha`, `name`, texto "Entrar" e mensagens de erro; verificar com `behave -n "F01"`.
- [x] 2.2 Aplicar os cartões de perfil em `autenticacao/inicio.html` mantendo `#perfil-usuario`, `#botoes-inicio > a` e a ordem dos botões; verificar com `behave -n "F01"` que a comunidade não vê ações do SADI e o SADI vê as suas.
- [x] 2.3 Adicionar teste de integração para o HTML de entrada e da Início nas duas larguras; verificar com `pytest tests/integration/test_interface_responsiva.py`.

## 3. F02 — consulta, lista e detalhe do item

- [x] 3.1 Adaptar `consulta/consulta_itens.html` para coluna única no celular e grade de cards no computador, preservando `#q`, `#situacao`, `a.list-group-item` e os rótulos por perfil; verificar com `behave -n "F02"`.
- [x] 3.2 Organizar `consulta/detalhe_item.html` em duas colunas no computador, mantendo `#nome-objeto`, `#situacao-atual`, `#alerta-solicitado` e o texto "Nome do Objeto"; verificar com `behave -n "F02"`.
- [x] 3.3 Garantir que "Descrição" e "Local encontrado" continuem visíveis só para `ADMIN_SADI` e que o bloqueio de item não disponível permaneça; verificar com `pytest tests/integration/test_consulta_itens.py` e `behave -n "F02"`.
- [x] 3.4 Acrescentar cenário de "Para computador" (390px → 1280px → 390px) na consulta; verificar com `behave -n "Para computador"`.

## 4. F03 — registrar objeto e registros pendentes

- [x] 4.1 Adaptar `registro/novo_registro.html` para formulário em coluna no celular e duas colunas no computador, mantendo `#descricao`, `#id_local`, `#data_encontrado`, `#foto` e "Registrar objeto"; verificar com `behave -n "F03"`.
- [x] 4.2 Adaptar `registro/registros_pendentes.html` para cards em grade no computador, mantendo `article.card`, `#botao-confirmar-registro`, `#botao-recusar-registro` no mesmo cartão; verificar com `behave -n "F03"`.
- [x] 4.3 Adicionar teste de integração dos dois templates nas duas larguras; verificar com `pytest tests/integration/test_interface_responsiva.py`.

## 5. F04 — registrar devolução e agendamento visual

- [x] 5.1 Aplicar o tratamento visual de "agendamento" a `devolucao/formulario_devolucao.html`, `confirmar_devolucao.html` e `devolucao_concluida.html`, mantendo `#matricula`, `#aviso-conferencia`, `#confirmar-devolucao` e a confirmação humana; verificar com `behave -n "F04"`.
- [x] 5.2 Organizar item e formulário em colunas no computador e em coluna única no celular; verificar com `behave -n "Interface responsiva"`.
- [x] 5.3 Adicionar teste de integração das rotas de devolução nas duas larguras; verificar com `pytest tests/integration/test_devolucao.py`.

## 6. F05 — alterar situação

- [x] 6.1 Aplicar o mesmo padrão de cartão e distintivo textual a `#situacao-nova`, `#botao-alterar-situacao` e `#alerta-solicitado` sem alterar opções, rotas ou mensagens; verificar com `behave -n "F05"`.
- [x] 6.2 Garantir que "Solicitado há X dias" e "Prazo de 14 dias vencido" continuem aparecendo por escrito nas duas larguras; verificar com `behave -n "F02"` e `behave -n "F05"`.
- [x] 6.3 Adicionar teste de integração confirmando que a comunidade não vê o botão de alteração em nenhuma largura; verificar com `pytest tests/integration/test_alteracao_situacao.py`.

## 7. F06 — consultar histórico

- [x] 7.1 Adaptar `consulta/consulta_historico.html` para cards/linhas em grade no computador, mantendo `form[method="get"]`, `#campo-pesquisa-historico`, `#lista-historico-geral` e `?origem=historico`; verificar com `behave -n "F06"`.
- [x] 7.2 Adaptar `consulta/historico_item.html` para blocos e tabelas roláveis no celular e colunas no computador, preservando `#bloco-retiradas`, `#bloco-alteracoes`, cabeçalhos e ordem das células; verificar com `behave -n "F06"`.
- [x] 7.3 Adicionar teste de integração garantindo ausência de `form[method="post"]` e de ações de edição nas duas larguras; verificar com `pytest tests/integration/test_consulta_historico.py`.

## 8. F07 — editar objeto

- [x] 8.1 Organizar `registro/editar_objeto.html` em duas colunas no computador, mantendo `#descricao`, `#data_encontrado`, `#observacoes`, `#foto`, `#botao-salvar-alteracoes` e `#local-atual` somente leitura; verificar com `behave -n "F07"`.
- [x] 8.2 Garantir que não apareçam campo de local, controle de situação nem a palavra "Observações" no formulário; verificar com `pytest tests/integration/test_editar_objeto.py` e `behave -n "F07"`.
- [x] 8.3 Conferir que a data exibida continua em `dd/mm/yyyy` no texto informativo e que o histórico continua em horário de Brasília; verificar com `pytest tests/unit/test_fuso_horario.py` e `behave -n "F07"`.

## 9. Verificação integrada

- [x] 9.1 Rodar `pytest` e confirmar que todos os testes unitários e de integração passam sem alterar regras de negócio.
- [x] 9.2 Rodar `behave` e confirmar que todos os cenários F01–F07 e o novo cenário de responsividade passam nas duas larguras.
- [x] 9.3 Rodar `openspec validate --all` e confirmar que não há erros nos artefatos da change.
- [x] 9.4 Conferir que nenhum `.py` de domínio/applicação, contrato de banco ou mensagem de tela foi alterado por esta change.

## Workflow follow-up

- Arquivar a change com `openspec archive design-responsivo-figma` após a revisão e a execução dos testes.
- Atualizar `docs/design-figma.md` com os valores exatos de cor e tipografia quando os PDFs do Figma forem versionados.
