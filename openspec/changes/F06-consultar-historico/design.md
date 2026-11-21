# Design: F06 — Consultar Histórico

## Decisões
- **Imutabilidade garantida no banco:** Os triggers `trg_historico_sem_update` e `trg_historico_sem_delete` no SQLite impedem qualquer adulteração ou remoção do histórico (`RN12`)[cite: 10].
- **Privacidade dos dados:** A matrícula e os dados do retirante ficam restritos ao perfil `ADMIN_SADI` (`RN09`)[cite: 10].

## Riscos e Alternativas
- **Risco:** Crescimento da lista de histórico dificultar a localização de uma entrega antiga (`RN11`)[cite: 10].
- **Mitigação:** Permitir filtro por objeto ou matrícula do retirante usando os índices `idx_retirada_mat` e `idx_historico_obj`.