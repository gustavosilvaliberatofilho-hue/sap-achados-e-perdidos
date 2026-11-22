# Design: F02 — Consultar e Pesquisar Itens

## Decisões
- **Consulta protegida por login:** a consulta de itens só pode ser acessada por pessoas autenticadas, conforme RN01.
- **Visibilidade por perfil:** a comunidade acadêmica vê apenas itens `DISPONIVEL`. O `ADMIN_SADI` pode consultar itens `DISPONIVEL`, `SOLICITADO` e `RETIRADO`. Itens `PENDENTE_CONFIRMACAO` não aparecem na consulta, conforme RN03, RN05 e RN06.
- **Pesquisa e filtro:** a busca pode usar descrição ou local para todos os perfis autenticados. O filtro por situação está disponível apenas para `ADMIN_SADI`. Se a comunidade acadêmica forçar situação pelo endereço, o sistema ignora a situação forçada e mantém apenas `DISPONIVEL`, conforme RN03 e RN07.
- **Detalhe do objeto:** a tela de detalhes mostra as informações necessárias para identificação e acompanhamento. A comunidade acadêmica só acessa detalhe de item `DISPONIVEL`; detalhe de item em outra situação é bloqueado. O `ADMIN_SADI` pode abrir detalhe de itens `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`, conforme RN03 e RN08. O modelo de dados segue `docs/database-schema.sql`.

## Riscos e Alternativas
- **Risco:** exibir informação demais e facilitar reivindicação indevida de um item.
- **Mitigação:** mostrar apenas as informações necessárias para identificação, limitar a visibilidade da comunidade a itens `DISPONIVEL` e manter a conferência final com o SADI.
- **Alternativa considerada:** permitir que a comunidade filtre por qualquer situação. Foi descartada para reduzir exposição de informações operacionais do SADI.