# Design: F03 — Registrar Objeto Encontrado

## Decisões
- **Cadastro com dados padronizados:** o formulário "Novo registro" pede descrição, data, foto obrigatória e local escolhido na lista de locais cadastrados (tabela `local`), sem campo de texto livre para o local (RN04, RN10).
- **Contrato de dados:** o registro grava um objeto (`descricao`, `data_encontrado`, `id_local`, `id_usuario_cadastro`, `status_atual`) e uma mídia do tipo `FOTO` (`id_objeto`, `caminho_arquivo`). A foto fica na pasta `media/` e o banco guarda só o caminho (RN04).
- **Nome do Objeto:** o campo `descricao` já é a descrição curta exibida como "Nome do Objeto" no detalhe e na edição (RN08, RN15). O formulário de registro usa esse mesmo rótulo e nome de campo, com `maxlength="150"`, ajuda visual e validação no domínio; não há nova coluna nem mudança no contrato do banco (RN04, RN18).
- **Descrição detalhada:** o campo `observacoes` do contrato aparece no formulário com o rótulo "Descrição" para `ADMIN_SADI` e `COMUNIDADE`, e o caso de uso grava o valor preenchido por ambos. A leitura em consulta, lista, detalhe e histórico fica restrita ao `ADMIN_SADI`; a tela "Registros pendentes" também mostra os detalhes porque é restrita ao SADI (RN04, RN08, RN17).
- **Situação por perfil:** a COMUNIDADE registra com `PENDENTE_CONFIRMACAO`; o `ADMIN_SADI` registra já como `DISPONIVEL`, com `id_usuario_validador` preenchido. Confirmar registro é ação exclusiva do SADI (RN03, RN05, RN10).
- **Confirmação:** a tela "Registros pendentes" só abre para `ADMIN_SADI`. O botão "Confirmar registro" muda o objeto para `DISPONIVEL`, preenche o `id_usuario_validador` e grava a alteração em `historico_alteracao` com usuário, data, hora e o que mudou, conforme RN16 e a seção 5 do `AGENTS.md`. Ao confirmar, aparece "Registro confirmado. O item está disponível.". Para a COMUNIDADE, a tela mostra "Você não tem permissão para acessar esta tela." (RN03, RN05).
- **Mensagens da tela:** mantidas exatamente como em `docs/03-interface.md`: "Preencha a descrição, o local e a data.", "Adicione uma foto do objeto." e "Objeto enviado. Ele aparecerá na lista depois da confirmação do SADI."

## Riscos e Alternativas
- **Risco:** arquivos inválidos ou muito pesados ocuparem o armazenamento do protótipo.
- **Mitigação:** usar Pillow para validar e tratar a imagem antes de salvar em `media/`, gravando apenas `caminho_arquivo` na tabela `midia`.
- **Alternativa descartada:** salvar a imagem dentro do banco; o contrato em `docs/database-schema.sql` prevê apenas o caminho do arquivo.
