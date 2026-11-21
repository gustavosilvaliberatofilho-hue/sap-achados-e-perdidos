# Design: F01 — Login e Controle de Acesso

## Decisões
- **Entrada por matrícula e senha:** a pessoa informa matrícula e senha para entrar no sistema. O acesso só é permitido quando os dados estão corretos e a pessoa está ativa. O modelo de usuário segue `docs/database-schema.sql`.
- **Perfis de acesso:** cada pessoa autenticada tem um perfil ativo, `COMUNIDADE` ou `ADMIN_SADI`. O sistema usa esse perfil para liberar apenas as ações permitidas.
- **Proteção das ações do SADI:** ações exclusivas do SADI só podem ser executadas por pessoas com perfil `ADMIN_SADI`. A verificação deve acontecer antes de permitir a ação, não apenas na apresentação da tela.
- **Colunas extras do Django:** os campos e estruturas extras exigidos pelo Django para autenticação e permissões (`last_login`, `is_staff`, `is_superuser`, grupos e permissões) permanecem no modelo por necessidade técnica, sem alterar o contrato de dados da F01.

## Riscos e Alternativas
- **Risco:** bloquear uma ação apenas escondendo um botão ou link na interface.
- **Mitigação:** verificar a autenticação e o perfil em toda ação protegida antes de permitir o acesso.
- **Alternativa considerada:** usar login integrado a outro sistema do IFMA. Ficou fora do escopo inicial desta versão.