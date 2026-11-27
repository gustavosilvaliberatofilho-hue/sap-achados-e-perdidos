# Registro Objeto Specification

## Purpose
Permitir o cadastro de objetos encontrados com foto obrigatória e manter a confirmação do SADI antes de o item aparecer como disponível (F03, RN04, RN05, RN10).

## Requirements

### Requirement: Campos obrigatórios do cadastro (F03, RN04, RN10)
The system SHALL registrar um objeto encontrado com descrição, data em que foi encontrado, local escolhido entre os locais cadastrados na tabela `local` (não digitado livremente) e foto obrigatória. A situação gravada SHALL ser sempre `PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO` ou `RETIRADO` (RN10).

#### Scenario: Validação de campos obrigatórios
- **WHEN** o usuário tenta registrar um objeto sem descrição ou local
- **THEN** o sistema bloqueia o salvamento e mostra "Preencha a descrição, o local e a data."

#### Scenario: Registro sem foto
- **WHEN** o usuário tenta registrar um objeto sem foto
- **THEN** o sistema bloqueia o salvamento e mostra "Adicione uma foto do objeto."

### Requirement: Nome do Objeto com até 150 caracteres (F03, RN04, RN18)

O formulário "Novo registro" SHALL apresentar o campo `descricao` com o rótulo "Nome do Objeto", `maxlength="150"` e a ajuda visual "Até 150 caracteres.". O servidor SHALL rejeitar nomes com mais de 150 caracteres com a mensagem "O nome do objeto deve ter no máximo 150 caracteres.", sem gravar objeto nem mídia (RN04).

#### Scenario: Limite visível no formulário de registro
- **WHEN** uma pessoa autenticada abre a tela "Novo registro"
- **THEN** o campo "Nome do Objeto" informa `maxlength="150"` e mostra "Até 150 caracteres."

#### Scenario: Nome do Objeto acima do limite
- **WHEN** uma pessoa envia um registro com mais de 150 caracteres no nome do objeto
- **THEN** o sistema mostra "O nome do objeto deve ter no máximo 150 caracteres."
- **AND** nenhum objeto e nenhuma mídia são gravados

### Requirement: Descrição detalhada preenchida por ambos os perfis (F03, RN04, RN08, RN17, RN18)
O formulário "Novo registro" SHALL apresentar `observacoes` com o rótulo "Descrição" e a ajuda "Detalhes opcionais visíveis apenas para o SADI." para `ADMIN_SADI` e `COMUNIDADE`. O servidor SHALL gravar o valor preenchido por qualquer um dos dois perfis; a consulta, a lista, o detalhe e o histórico SHALL exibir ou retornar `observacoes` somente para `ADMIN_SADI`.

#### Scenario: ADMIN_SADI vê o campo de descrição no cadastro
- **WHEN** um `ADMIN_SADI` abre a tela "Novo registro"
- **THEN** ele vê o campo "Descrição" com o id `observacoes` ao lado do campo "Nome do Objeto"
- **AND** a ajuda "Detalhes opcionais visíveis apenas para o SADI." aparece no formulário

#### Scenario: COMUNIDADE vê o campo de descrição no cadastro
- **WHEN** uma pessoa `COMUNIDADE` abre a tela "Novo registro"
- **THEN** ela vê o campo "Descrição" com o id `observacoes` ao lado do campo "Nome do Objeto"
- **AND** a ajuda "Detalhes opcionais visíveis apenas para o SADI." aparece no formulário

#### Scenario: Descrição preenchida pela COMUNIDADE fica restrita ao SADI
- **WHEN** uma pessoa `COMUNIDADE` envia um registro com `observacoes` preenchidas
- **THEN** o sistema grava o objeto com `observacoes` preenchidas
- **AND** consulta, detalhe e histórico não exibem nem retornam `observacoes` para `COMUNIDADE`

### Requirement: Contrato de dados do registro (F03, RN04)
O registro SHALL gravar em `objeto` os campos `descricao`, `observacoes`, `data_encontrado`, `id_local`, `id_usuario_cadastro` e `status_atual`, e SHALL gravar em `midia` uma mídia do tipo `FOTO` com `id_objeto` e `caminho_arquivo`.

#### Scenario: Gravação do objeto e da foto
- **WHEN** a COMUNIDADE salva um objeto com descrição "Estojo preto com canetas", local cadastrado "Sala 12", data "08/10/2026" e foto "estojo.jpg"
- **THEN** o sistema grava o objeto com `descricao`, `observacoes`, `data_encontrado`, `id_local`, `id_usuario_cadastro` e `status_atual`, e grava a mídia `FOTO` com `id_objeto` e `caminho_arquivo`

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

### Requirement: Situação inicial conforme o perfil (F03, RN03, RN05, RN10)
The system SHALL gravar o registro feito pela COMUNIDADE com `status_atual` `PENDENTE_CONFIRMACAO`, aguardando confirmação do `ADMIN_SADI`. The system SHALL gravar o registro feito pelo `ADMIN_SADI` já como `DISPONIVEL`, com `id_usuario_validador` preenchido com o servidor que registrou. A COMUNIDADE SHALL NOT confirmar registros, pois confirmar registro é ação exclusiva do `ADMIN_SADI` (RN03).

#### Scenario: Comunidade registra objeto encontrado
- **WHEN** a COMUNIDADE salva um objeto com descrição "Estojo preto com canetas", local cadastrado "Sala 12", data "08/10/2026" e foto "estojo.jpg"
- **THEN** o sistema grava o objeto com `status_atual` `PENDENTE_CONFIRMACAO` e mostra "Objeto enviado. Ele aparecerá na lista depois da confirmação do SADI."

#### Scenario: Servidor do SADI registra objeto encontrado
- **WHEN** o `ADMIN_SADI` salva um objeto com descrição "Chaveiro com duas chaves", local cadastrado "Pátio Central", data "08/10/2026" e foto "chave.jpg"
- **THEN** o sistema grava o objeto com `status_atual` `DISPONIVEL` e `id_usuario_validador` preenchido com o servidor do SADI

### Requirement: Tela de registros pendentes (F03, RN03, RN05)
The system SHALL exibir a tela "Registros pendentes" apenas para `ADMIN_SADI`, com foto, nome do objeto, descrição detalhada quando houver, local e data de cada registro aguardando confirmação. A COMUNIDADE SHALL NOT acessar essa tela e SHALL receber "Você não tem permissão para acessar esta tela." (RN03).

#### Scenario: Comunidade não confirma registro
- **WHEN** a COMUNIDADE tenta abrir a tela "Registros pendentes"
- **THEN** o sistema mostra "Você não tem permissão para acessar esta tela." e nenhum registro é confirmado

### Requirement: Confirmação de registro pendente (F03, RN05, RN10, RN16)
The system SHALL permitir que o `ADMIN_SADI` use o botão "Confirmar registro" para mudar o `status_atual` do objeto para `DISPONIVEL`, preencher o `id_usuario_validador` e gravar a alteração em `historico_alteracao` com usuário, data, hora e o que mudou (RN16).

#### Scenario: Servidor do SADI confirma um registro pendente
- **WHEN** o `ADMIN_SADI` abre a tela "Registros pendentes" e confirma o registro pendente com o botão "Confirmar registro"
- **THEN** o objeto passa a `DISPONIVEL`, o `id_usuario_validador` fica preenchido com o servidor e a mudança fica registrada em `historico_alteracao`
- **AND** o sistema mostra "Registro confirmado. O item está disponível."
