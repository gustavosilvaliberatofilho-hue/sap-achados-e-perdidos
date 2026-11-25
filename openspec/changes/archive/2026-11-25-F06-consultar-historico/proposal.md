# Proposta: F06 — Consultar Histórico

## Por quê
O SADI precisa acompanhar o destino dos objetos após a retirada e auditar as alterações feitas nos registros, com dados rastreáveis e histórico imutável[cite: 3, 4, 10].

## O que muda
- Adiciona na tela Início o botão "Consultar histórico", ao lado de "Registros pendentes", exclusivamente para o `ADMIN_SADI`. A COMUNIDADE não vê o botão e, se abrir o endereço da tela diretamente, recebe "Você não tem permissão para acessar esta tela." (RN03, RN14).
- Adiciona a tela geral "Consultar histórico", somente leitura, com os itens que possuem pelo menos um registro em `historico_alteracao`, em qualquer situação (inclusive `RECUSADO` e `RETIRADO`), ordenados da modificação mais recente para a mais antiga. A tela tem pesquisa pelo nome/descrição do objeto e cada item abre a tela individual "Histórico do item" com `?origem=historico` (RN14, RN16, RN18).
- Mantém o botão "Ver histórico" no detalhe do item, com o caminho Início → "Consultar itens" → detalhe → "Ver histórico", além de permitir chegar ao histórico individual pela tela geral (RN03, RN14).
- Ajusta o botão "Voltar" da tela "Histórico do item": volta para a tela geral quando o acesso veio de `?origem=historico`; volta para o detalhe do item quando o acesso veio do detalhe ou da URL direta. O servidor aceita apenas o marcador conhecido e nunca usa um endereço externo enviado pelo usuário (RN14, RN18).
- Adiciona a capacidade `consulta-historico`: o `ADMIN_SADI` abre o detalhe de um item pelos botões Início → "Consultar itens" → detalhe e usa o botão "Ver histórico", que aparece somente para esse perfil (RN03, RN14).
- A tela "Histórico do item" é somente leitura e tem os blocos "Retiradas" e "Alterações". "Retiradas" mostra `retirada.matricula_retirante`, `retirada.id_usuario_sadi`, `retirada.data_hora_retirada` e a situação de `solicitacao_retirada` ligada por `retirada.id_solicitacao`; item sem retirada mostra "Nenhuma retirada registrada para este item." (RN13, RN14).
- "Alterações" mostra, de `historico_alteracao` pelo `id_objeto`, `campo_alterado`, `valor_anterior`, `valor_novo`, `id_usuario` e `data_hora`, da mais recente para a mais antiga, sem ação de edição ou exclusão (RN16).
- A COMUNIDADE não vê o botão "Ver histórico" e é bloqueada no servidor mesmo forçando o endereço, com "Você não tem permissão para acessar esta tela."; sem login, "Entre no sistema para continuar." (RN03).
- Nenhuma funcionalidade altera ou apaga o histórico. `UPDATE` e `DELETE` em `historico_alteracao` falham nos gatilhos do contrato, e uma tarefa verifica se as migrações do Django recriam esses gatilhos; se não recriarem, cria migração equivalente e teste que prova as duas falhas, sem alterar `docs/database-schema.sql` (RN16).
- Testes unitários, de integração e ponta a ponta cobrem os blocos, a ordem, a mensagem de item sem retirada, os bloqueios, a imutabilidade, o botão da tela Início, a lista geral, a pesquisa, o acesso ao histórico individual pela lista e o retorno contextual do botão "Voltar" (RN03, RN13, RN14, RN16, RN18).
- Referências: `F06`, `RN03`, `RN13`, `RN14`, `RN16`, `tests/e2e/features/F06-consultar-historico.feature`, `docs/01-escopo-e-regras.md` e `docs/03-interface.md`[cite: 9, 10].

## Capacidades
- `consulta-historico` (adicionada): acesso restrito ao `ADMIN_SADI`, botão e tela geral na tela Início, lista ordenada com pesquisa, histórico individual com os blocos "Retiradas" e "Alterações" e imutabilidade do histórico.

## Fora de escopo
- Edição ou exclusão manual de registros do histórico de retiradas ou de alterações (RN16).
- Alteração de `docs/database-schema.sql`, de retiradas ou da situação dos itens nesta funcionalidade.
