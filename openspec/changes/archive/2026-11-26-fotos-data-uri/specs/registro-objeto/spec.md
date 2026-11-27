# Delta de Especificação: fotos como Data URI no cadastro e seed

## ADDED Requirements

### Requirement: Foto cadastrada como Data URI (F03, RN04, RN19)
O sistema SHALL validar a foto enviada no cadastro, convertê-la para JPEG e gravar em `midia.caminho_arquivo` um Data URI `data:image/jpeg;base64,...`, sem gravar arquivo em `media/` e sem depender de rota de arquivos estáticos. O sistema SHALL continuar bloqueando arquivos que não sejam imagens com "Adicione uma foto do objeto.".

#### Scenario: Cadastro com foto válida
- **WHEN** uma pessoa registra um objeto encontrado com foto "estojo.jpg"
- **THEN** a mídia gravada contém um Data URI `data:image/jpeg;base64,...`
- **AND** nenhum arquivo local em `media/` é criado

#### Scenario: Cadastro com arquivo que não é imagem
- **WHEN** uma pessoa envia um arquivo que não é imagem no cadastro
- **THEN** o sistema mostra "Adicione uma foto do objeto." e não grava objeto nem mídia

### Requirement: Foto dos itens do seed em memória (F02, RN04, RN16, RN19)
O seed SHALL gerar as fotos dos itens em memória e SHALL gravar o mesmo formato Data URI usado no cadastro, sem ler arquivos de `media/` e sem duplicar mídias ao rodar novamente. Quando existir mídia antiga com caminho local, o seed SHALL registrar a troca em `historico_alteracao` com usuário, data, hora e id do objeto (RN16).

#### Scenario: Seed gera e reaproveita as fotos
- **WHEN** o comando `seed` é executado duas vezes
- **THEN** todos os itens do seed continuam com uma única mídia `FOTO` em Data URI
- **AND** nenhuma foto antiga em `/media/` permanece nos itens do seed

#### Scenario: Troca de foto antiga do seed é auditada
- **WHEN** o seed encontra um item com mídia antiga em `/media/`
- **THEN** a mídia passa a conter o Data URI gerado
- **AND** `historico_alteracao` registra `caminho_arquivo` com o valor anterior, o novo, o servidor, a data, a hora e o id do objeto
