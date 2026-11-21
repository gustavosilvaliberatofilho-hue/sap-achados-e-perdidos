# Proposta: F01 — Login e Controle de Acesso

## Por quê
O SAP precisa identificar quem está acessando o sistema para separar as ações da comunidade acadêmica das operações administrativas exclusivas do SADI, protegendo os registros contra alterações indevidas.

## O que muda
- Adiciona a capacidade `autenticacao` para entrada no sistema por matrícula e senha e controle de acesso por perfil (`COMUNIDADE` ou `ADMIN_SADI`).
- Referências: `F01`, `RN01`, `RN02`, `RN03` e `tests/e2e/features/F01-autenticacao.feature`.

## Fora de escopo
- Integração direta com o login institucional do SUAP ou outros sistemas do IFMA nesta versão.
- Recuperação de senha por e-mail, SMS ou WhatsApp.