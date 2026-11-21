# Tarefas: F03 — Registrar Objeto Encontrado

- [ ] **3.1 Testes unitários:** Validar obrigatoriedade de descrição, local e data, além da definição do status inicial por perfil (`RN01`, `RN09`)[cite: 9, 10].
- [ ] **3.2 Formulário e serviço de cadastro:** Implementar tela e rotina de gravação nas tabelas `objeto` e `midia` (`F03`, `RN01`)[cite: 9, 10].
- [ ] **3.3 Testes de integração:** Verificar persistência transacional de `objeto` + `midia` no SQLite e integridade das chaves estrangeiras (`local` e `usuario`)[cite: 10].
- [ ] **3.4 Testes ponta a ponta (E2E):** Executar e validar todos os cenários de `tests/e2e/features/F03-registrar-objeto.feature`[cite: 18, 19].