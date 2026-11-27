# Design: Fotos dos objetos como Data URI

## Decisões
- **Um único formato:** `midia.caminho_arquivo` passa a guardar a própria imagem
  em Data URI JPEG, aproveitando a coluna `TEXT` existente. Não há mudança em
  `docs/database-schema.sql` nem nova migração (RN04).
- **Validação mantida:** o mesmo fluxo com Pillow continua verificando se o
  arquivo enviado é uma imagem antes de converter para RGB/JPEG. A conversão
  gera bytes em memória e codifica em Base64 (RN04).
- **Cadastro e edição iguais:** os dois casos de uso chamam o mesmo serviço de
  foto, portanto recebem o mesmo Data URI. Sem nova imagem na edição, o valor
  anterior é mantido (RN15, RN16).
- **Seed sem disco:** cada item do seed recebe uma imagem pequena, gerada em
  memória com uma cor própria e convertida pelo mesmo serviço. Rodar o seed
  novamente não cria arquivos nem duplica fotos ou histórico.
- **Auditoria preservada:** quando o seed encontra uma mídia antiga com caminho
  de arquivo local, ele registra uma linha em `historico_alteracao` com o valor
  anterior, o novo valor, o servidor do seed e a data/hora (RN16).
- **Rotas:** a exibição sai diretamente do valor de `caminho_arquivo`; a rota de
  `media/` é removida porque não há mais arquivo local para servir (RN08, RN19).

## Riscos e Alternativas
- **Risco:** Base64 aumenta o tamanho gravado no banco e no histórico. Para o
  volume deste projeto isso é aceitável; as imagens do seed são bem pequenas e
  não há serviço externo no escopo.
- **Risco:** itens antigos com `/media/...` continuam quebrados até o seed ser
  executado. O seed converte esses valores e registra a mudança (RN16).
- **Alternativa descartada:** manter arquivos em `media/`; no Render isso some a
  cada deploy e a rota estática não funciona com `DEBUG=False`.
- **Alternativa fora de escopo:** salvar em armazenamento de objetos ou CDN.
