# Delta de Especificação: fotos como Data URI na edição

## ADDED Requirements

### Requirement: Substituição da foto na edição (F07, RN04, RN15, RN16)
O sistema SHALL manter a foto atual quando nenhuma nova imagem for enviada. Quando o `ADMIN_SADI` enviar nova imagem válida, o sistema SHALL gravar o Data URI correspondente na mídia e SHALL registrar a diferença de `caminho_arquivo` em `historico_alteracao` com usuário, data, hora e id do objeto. A edição SHALL NOT gravar arquivo local em `media/`.

#### Scenario: Edição sem nova foto
- **WHEN** o `ADMIN_SADI` salva alterações sem escolher nova foto
- **THEN** o Data URI da foto atual é mantido e nenhuma linha de `caminho_arquivo` é criada

#### Scenario: Substituição da foto
- **WHEN** o `ADMIN_SADI` envia uma nova foto válida e salva
- **THEN** a mídia passa a conter o novo Data URI
- **AND** `historico_alteracao` registra `caminho_arquivo` com o valor anterior e o novo
