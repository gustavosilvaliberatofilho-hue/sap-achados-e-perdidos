# Tarefas: F01 — Login e Controle de Acesso

- [x] **1.1 Testes unitários:** Cobrir entrada com credenciais válidas, recusa de credenciais inválidas, bloqueio de usuário inativo e verificação de permissão por perfil (`COMUNIDADE` e `ADMIN_SADI`), conforme RN01, RN02 e RN03. O modelo de usuário segue `docs/database-schema.sql`.
- [x] **1.2 Regras de acesso:** Implementar a entrada no sistema, o encerramento da sessão e a proteção das ações internas e administrativas, conforme RN01, RN02 e RN03.
- [x] **1.3 Testes de integração:** Verificar a autenticação e a autorização com os dados de usuários e perfis, incluindo recusa de acesso não autorizado.
- [x] **1.4 Testes de ponta a ponta:** Executar e validar todos os cenários de `tests/e2e/features/F01-autenticacao.feature`.