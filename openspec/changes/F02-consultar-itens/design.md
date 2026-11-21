# Design: F02 — Consultar e Pesquisar Itens

## Decisões
- **Consulta protegida por login:** a consulta de itens só pode ser acessada por pessoas autenticadas, conforme RN01.
- **Lista inicial de disponíveis:** a consulta exibe objetos com situação `DISPONIVEL`; itens `PENDENTE_CONFIRMACAO` não aparecem na consulta pública da comunidade, conforme RN05 e RN06.
- **Pesquisa e filtro:** a busca pode usar descrição, local ou situação, considerando as situações previstas em RN10, conforme RN07.
- **Detalhe do objeto:** a tela de detalhes mostra as informações necessárias para identificação e acompanhamento, conforme RN08. O modelo de dados segue `docs/database-schema.sql`.

## Riscos e Alternativas
- **Risco:** exibir informação demais e facilitar reivindicação indevida de um item.
- **Mitigação:** mostrar apenas as informações necessárias para identificação e manter a conferência final com o SADI.
- **Alternativa considerada:** permitir consulta sem login. Foi descartada para manter a regra de acesso autenticado.