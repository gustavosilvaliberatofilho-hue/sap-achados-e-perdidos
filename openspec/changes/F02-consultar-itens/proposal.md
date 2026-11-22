# Proposta: F02 — Consultar e Pesquisar Itens

## Por quê
Quem perde um pertence no campus precisa de uma forma simples de consultar se o item foi encontrado e acompanhar sua situação.

## O que muda
- Adiciona a capacidade `consulta-itens` para consulta de itens por pessoas autenticadas, com regras por perfil: comunidade acadêmica vê apenas itens `DISPONIVEL`, sem filtro de situação; `ADMIN_SADI` pode consultar `DISPONIVEL`, `SOLICITADO` e `RETIRADO`, com filtro por situação. Itens `PENDENTE_CONFIRMACAO` não aparecem na consulta.
- Inclui pesquisa por descrição ou local e detalhe do objeto, com bloqueio para a comunidade ao tentar acessar detalhe de item que não esteja `DISPONIVEL`.
- Referências: `F02`, `RN01`, `RN03`, `RN05`, `RN06`, `RN07`, `RN08`, `RN10` e `tests/e2e/features/F02-consultar-itens.feature`.

## Fora de escopo
- Reconhecimento automático de imagem ou correspondência automática entre aviso de perda e objeto cadastrado.