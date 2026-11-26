# Design: F07 — Editar Objeto

## Decisões

- **Abertura da tela:** no detalhe do item, o botão "Editar objeto" aparece
  somente para `ADMIN_SADI`. O caminho normal é Início → "Consultar itens" →
  detalhe do item → "Editar objeto" (RN03, RN08, RN15, RN18).
- **Campos do formulário:** "Nome do Objeto" (`descricao`), "Descrição"
  (`observacoes`), data, foto atual e local cadastrado como informação, sem
  campo editável para o local. Nome do objeto e data são obrigatórios;
  observações são opcionais e a foto atual permanece no objeto quando nenhuma
  imagem nova é enviada (RN04, RN15, RN16, RN18).
- **Visibilidade no detalhe:** o nome do objeto aparece com o rótulo "Nome do
  Objeto" para todos os perfis autorizados. As observações aparecem com o rótulo
  "Descrição" somente para `ADMIN_SADI` e são removidas do contexto enviado à
  COMUNIDADE, para não ficarem disponíveis nem no HTML (RN03, RN08, RN17, RN18).
- **Comparação campo a campo:** o serviço compara os valores atuais com os
  enviados antes de gravar. Somente `descricao`, `data_encontrado`,
  `observacoes` e `caminho_arquivo` são atualizados. `id_local` é preservado
  mesmo se enviado à força. Se nada mudou, nenhuma linha nova de histórico é
  criada e a mensagem de sucesso é a mesma (RN04, RN15, RN16).
- **Nomes da auditoria:** cada diferença gera uma linha em
  `historico_alteracao`, com `campo_alterado` igual ao nome da coluna do
  contrato (`descricao`, `data_encontrado`, `observacoes` ou `caminho_arquivo`),
  `valor_anterior`, `valor_novo`, `id_usuario` do servidor, `id_objeto` e
  `data_hora` (RN16).
- **Transação única:** a atualização do objeto e a gravação das linhas de
  histórico acontecem na mesma transação. Se qualquer gravação falhar, nenhum
  dado é alterado (RN16).
- **Foto:** a imagem atual é exibida no formulário e um campo opcional recebe
  uma nova foto. A nova imagem passa pelo mesmo tratamento da F03 e o caminho
  da mídia é atualizado; a diferença de `caminho_arquivo` entra no histórico.
  Sem nova imagem, o caminho atual é mantido (RN04, RN16).
- **Situação preservada:** a F07 não oferece campo de situação e não altera
  `status_atual`, `id_usuario_validador`, `criado_em` nem
  `id_usuario_cadastro`. Transições continuam exclusivas da F05 (RN09, RN10).
- **Edição em qualquer situação:** a RN15 não restringe a edição de dados
  cadastrais pela situação. Corrigir um item `RETIRADO` ou `RECUSADO` é
  permitido, mas não apaga a retirada nem reescreve o ocorrido: os valores
  anteriores ficam registrados no histórico (RN11, RN15, RN16).
- **Permissão na rota:** a view exige login e perfil `ADMIN_SADI` no servidor,
  não apenas escondendo o botão. A COMUNIDADE recebe "Você não tem permissão
  para acessar esta tela." e quem não entrou recebe "Entre no sistema para
  continuar." (RN01, RN03, RN17).
- **Fuso horário:** `config/settings.py` usa `TIME_ZONE = "America/Sao_Paulo"`
  com `USE_TZ = True`. Um helper compartilhado converte os valores ISO em UTC e
  os valores antigos em `dd/mm/aaaa HH:MM` para exibição em Brasília, inclusive
  no histórico de alterações da F07 e na consulta F06 (RN18).
- **Reaproveitamento:** validação segue a F03 para os campos obrigatórios do
  registro; a edição valida somente nome do objeto e data e preserva o local.
  Gravação e leitura de `historico_alteracao` seguem a F05 e a F06
  (RN04, RN15, RN16, RN18).

## Cobertura de testes

- Unitários: comparação campo a campo, campos obrigatórios, permissão de
  `ADMIN_SADI`, bloqueio da COMUNIDADE, montagem das linhas de auditoria,
  ausência de histórico quando não há mudança e manutenção da situação
  (RN03, RN09, RN15, RN16).
- Integração: abertura e envio do formulário, rótulos, mensagens exatas,
  atualização do objeto, local preservado, linhas gravadas em
  `historico_alteracao`, foto mantida ou substituída, situação inalterada,
  visibilidade de observações no detalhe e bloqueio no servidor com endereço
  forçado (RN01, RN03, RN04, RN08, RN15, RN16, RN17, RN18).
- Ponta a ponta: todos os cenários de
  `tests/e2e/features/F07-editar-objeto.feature`, reaproveitando o login e a
  navegação pelos botões já usados de F01 a F06, com cenários para rótulos,
  ocultação de observações e exibição em Brasília (RN03, RN08, RN15, RN16, RN18).

## Riscos e Alternativas

- **Risco:** a COMUNIDADE editar um objeto forçando o endereço. **Mitigação:**
  exigir `ADMIN_SADI` na rota e não exibir o botão para outros perfis (RN03, RN17).
- **Risco:** a edição parecer uma troca de situação. **Mitigação:** não
  oferecer campo de situação e manter `status_atual` e
  `id_usuario_validador` fora da F07; a F05 continua sendo o único caminho
  (RN09, RN10).
- **Risco:** corrigir um item `RETIRADO` distorcer o registro da entrega.
  **Mitigação:** manter a retirada e os valores anteriores em
  `historico_alteracao`; a trilha mostra o dado original e o dado corrigido
  (RN11, RN15, RN16).
- **Risco:** o histórico ser alterado junto com o objeto. **Mitigação:** a F07
  só acrescenta linhas e mantém os gatilhos de imutabilidade do contrato, sem
  mudar `docs/database-schema.sql` (RN16).
- **Risco:** a foto ser substituída sem rastro. **Mitigação:** registrar a
  diferença de `caminho_arquivo` com o servidor, a data e a hora (RN16).
- **Risco:** o local ser alterado por um valor enviado à força. **Mitigação:**
  não expor campo de local e ignorar `id_local` no caso de uso e no domínio
  (RN04, RN15, RN17).
- **Risco:** as observações aparecerem no HTML da comunidade. **Mitigação:**
  remover `observacoes` do contexto da view antes de renderizar o detalhe
  (RN17, RN18).
