# Design: F05 — Alterar Status do Objeto

## Decisões
- **Estados fechados via `CHECK`:** Os valores permitidos são garantidos tanto na regra de domínio quanto na restrição `CHECK` da coluna `objeto.status_atual` (`RN04`)[cite: 10].
- **Log automático:** Toda transição de status insere um registro imutável em `historico_alteracao` (`RN12`)[cite: 10].

## Riscos e Alternativas
- **Risco:** Marcar um item como `RETIRADO` pela troca simples de status sem registrar quem retirou (`RN05`)[cite: 10].
- **Mitigação:** Direcionar a transição para `RETIRADO` ao fluxo de devolução (`F04`), exigindo a matrícula do retirante[cite: 9, 10].