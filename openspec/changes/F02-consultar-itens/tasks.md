# Tarefas: F02 — Consultar e Pesquisar Itens

- [ ] **2.1 Testes unitários:** Cobrir listagem de itens `DISPONIVEL`, exclusão de `PENDENTE_CONFIRMACAO` da consulta, pesquisa por descrição/local e filtro por situação, conforme RN05, RN06, RN07 e RN10. O modelo de dados segue `docs/database-schema.sql`.
- [ ] **2.2 Seed de consulta:** Atualizar o seed para criar locais e itens em todas as situações (`PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO` e `RETIRADO`), ligados a um local e a um usuário cadastrante, podendo rodar várias vezes sem duplicar.
- [ ] **2.3 Consultas e interface de busca:** Implementar a consulta protegida por login, a listagem de itens disponíveis, a pesquisa, o filtro por situação e a tela de detalhes com as informações do objeto, conforme RN01, RN05, RN06, RN07, RN08 e RN10.
- [ ] **2.4 Testes de integração:** Verificar consultas e filtros com dados reais de objetos, locais e mídias, garantindo que a consulta respeite autenticação e situações.
- [ ] **2.5 Testes de ponta a ponta (E2E):** Executar e validar todos os cenários de `tests/e2e/features/F02-consultar-itens.feature`.