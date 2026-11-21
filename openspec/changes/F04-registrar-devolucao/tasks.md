# Tarefas: F04 — Registrar Devolução

- [ ] **4.1 Testes unitários:** Validar obrigatoriedade da matrícula do retirante, bloqueio para itens já `RETIRADO` e restrição ao perfil `ADMIN_SADI` (`RN05`, `RN09`)[cite: 9, 10].
- [ ] **4.2 Serviço e tela de devolução:** Implementar fluxo de baixa/devolução pelo SADI com gravação automática no histórico (`F04`, `RN05`, `RN06`, `RN12`)[cite: 9, 10].
- [ ] **4.3 Testes de integração:** Confirmar transação conjunta nas tabelas `retirada`, `objeto` e `historico_alteracao` no SQLite[cite: 10].
- [ ] **4.4 Testes ponta a ponta (E2E):** Executar e validar todos os cenários de `tests/e2e/features/F04-registrar-devolucao.feature`[cite: 18, 19].