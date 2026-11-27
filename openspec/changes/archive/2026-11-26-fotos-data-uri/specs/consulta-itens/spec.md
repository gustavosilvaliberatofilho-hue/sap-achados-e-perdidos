# Delta de Especificação: exibição de fotos embutidas

## ADDED Requirements

### Requirement: Exibição da foto embutida (F02, RN08, RN19)
O sistema SHALL exibir a foto no detalhe e nas telas restritas diretamente a partir do valor de `midia.caminho_arquivo`, aceitando Data URI sem solicitar arquivo ao servidor e sem depender da rota de `media/`.

#### Scenario: Visualizar detalhes do objeto com foto
- **WHEN** uma pessoa autenticada abre o detalhe de um item disponível
- **THEN** a foto aparece a partir do Data URI gravado na mídia
- **AND** a tela não depende de arquivo local em `media/`
