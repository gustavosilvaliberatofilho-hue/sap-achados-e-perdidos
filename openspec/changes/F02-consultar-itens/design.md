# Design: F02 — Consultar e Pesquisar Itens

## Decisões
- **Consultas indexadas:** Utilizar os índices `idx_objeto_status` e `idx_objeto_local` no SQLite para garantir respostas rápidas nas buscas e filtros (`RN11`)[cite: 10].
- **Apresentação simples:** Exibir cartões ou tabela objetiva com foto principal, descrição, local, data e situação (`RN10`)[cite: 10].
- **Visibilidade de pendentes:** Objetos com status `PENDENTE_CONFIRMACAO` ficam visíveis para conferência do `ADMIN_SADI` antes da publicação geral[cite: 9].

## Riscos e Alternativas
- **Risco:** Exibir detalhes sensíveis demais que permitam alguém reivindicar um item sem conhecê-lo.
- **Mitigação:** Manter a conferência presencial/documental como responsabilidade do servidor do SADI no momento da retirada[cite: 8, 9].