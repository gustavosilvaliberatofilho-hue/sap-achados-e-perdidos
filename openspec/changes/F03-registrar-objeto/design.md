# Design: F03 — Registrar Objeto Encontrado

## Decisões
- **Fluxo de validação em dois níveis:** Conforme `F03` do Documento de Visão, o registro feito por usuário comum nasce como `PENDENTE_CONFIRMACAO` e só passa a `DISPONIVEL` após confirmação do `ADMIN_SADI`[cite: 9].
- **Armazenamento de mídia:** Os metadados e caminhos dos arquivos ficam na tabela `midia` vinculados ao `id_objeto` (`RN01`)[cite: 10].

## Riscos e Alternativas
- **Risco:** Upload de arquivos inválidos ou muito pesados comprometer o armazenamento do protótipo[cite: 10].
- **Mitigação:** Restringir tipos de arquivo aceitos (imagens/vídeos padrão) e tamanho máximo no envio.