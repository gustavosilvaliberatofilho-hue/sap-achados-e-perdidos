# Proposta: Fotos dos objetos como Data URI

## Por quê
Em produção no Render com `DEBUG=False`, o disco local é efêmero e a rota
`static(settings.MEDIA_URL, ...)` não serve os arquivos gravados em `media/`.
Assim, as fotos cadastradas e as fotos dos itens do seed não aparecem.

## O que muda
- A foto enviada no cadastro e na edição passa a ser validada, convertida para
  JPEG e gravada em `midia.caminho_arquivo` como Data URI
  `data:image/jpeg;base64,...` (RN04, RN15, RN19).
- O seed passa a gerar as imagens dos itens em memória, sem ler arquivos de
  `media/` e sem depender da rota de arquivos estáticos (RN04).
- As telas continuam exibindo a foto a partir de `caminho_arquivo`, agora com a
  imagem embutida no próprio valor (RN08).
- A rota de `media/` sai de `config/urls.py`, pois nenhuma foto nova depende dela.
- Capacidades modificadas: `registro-objeto`, `edicao-objeto`, `consulta-itens`.
- Referências: F02, F03, F07, RN04, RN08, RN15, RN16, RN19,
  `tests/e2e/features/F02-consultar-itens.feature`,
  `tests/e2e/features/F03-registrar-objeto.feature` e
  `tests/e2e/features/F07-editar-objeto.feature`.

## Fora de escopo
- Contrato de banco e migrações: a coluna `caminho_arquivo` já é `TEXT`.
- Armazenamento externo (S3, CDN ou outro serviço de objetos).
- Mudança no formato das mensagens ou nos rótulos das telas.
- Mudança na regra de auditoria: a diferença de `caminho_arquivo` continua em
  `historico_alteracao` com quem mudou, quando e o que mudou (RN16).
