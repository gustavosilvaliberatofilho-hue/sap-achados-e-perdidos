# Interface do sistema

Este documento descreve as telas do SAP em linguagem simples. O objetivo é que
cada tela seja fácil de usar e mostre apenas o que a pessoa pode ver e fazer.

## Regras gerais

- O idioma da interface é o português do Brasil.
- Datas e horas exibidas são convertidas para `America/Sao_Paulo` (horário de
  Brasília), inclusive no histórico de alterações e nas consultas.
- Cada tela tem uma ação principal bem visível.
- Antes de salvar, o sistema confere os dados e mostra uma mensagem clara.
- A pessoa vê apenas as telas e ações permitidas para o seu perfil.
- Ações do SADI (confirmar registro, devolução, status, histórico e edição) não
  aparecem para a comunidade acadêmica.
- Não usar apenas cor para indicar a situação de um item; usar também texto.
- Toda tela deve funcionar com teclado e leitor de tela.

## Tela de entrada (F01)

**O que mostra:**

- Nome do sistema.
- Campo de acesso *(a confirmar: e-mail ou matrícula)*.
- Campo de senha.
- Botão "Entrar".
- Espaço para mensagens de erro.

**Mensagens:**

| Situação | Mensagem |
| --- | --- |
| Dados de acesso errados | "Dados de acesso inválidos." |
| Matrícula ou senha inválidos | "Matrícula ou senha inválidos." |
| Usuário inativo | "Usuário inativo." |
| Falha ao entrar | "Não foi possível entrar. Tente novamente." |

Depois de entrar, a pessoa vai para a tela inicial do seu perfil.

## Consultar itens (F02)

### Lista de itens

- Mostra foto, nome do objeto, data e situação de cada item; o local aparece somente para o `ADMIN_SADI`.
- Para a comunidade acadêmica, mostra apenas itens com situação "Disponível", sem filtro de situação e sem "Local:" na lista.
- Para o `ADMIN_SADI`, mostra itens com situação "Disponível", "Solicitado" ou "Retirado", com filtro de situação e com "Local:" na lista. Item "Solicitado" exibe "Solicitado há X dias" e, se X passar de 14, também "Prazo de 14 dias vencido".
- Itens com situação "Pendente de confirmação" não aparecem na consulta.
- Campo "Busca por descrição" para a comunidade acadêmica; para o `ADMIN_SADI`, busca por descrição ou local. O servidor ignora parâmetro de local enviado pelo endereço pela comunidade acadêmica.
- Se uma situação for forçada pelo endereço pela comunidade acadêmica, o sistema mantém apenas itens "Disponível".
- Se não houver item, mostrar: "Nenhum item encontrado."

### Detalhe do item

- Mostra foto, o rótulo "Nome do Objeto" com a descrição curta, data e situação; o local aparece somente para o `ADMIN_SADI`. A comunidade acadêmica não vê "Local:" no detalhe.
- O campo "Descrição", com as observações e características detalhadas do objeto, aparece somente para o `ADMIN_SADI`. A comunidade acadêmica não vê esse campo.
- A situação aparece em texto: "Disponível", "Solicitado" ou "Retirado".
  Em item "Solicitado", mostrar também "Solicitado há X dias" e, se X passar
  de 14, "Prazo de 14 dias vencido", nunca apenas cor. X vem do último registro
  de histórico em que a situação passou a "Solicitado"; essa contagem não muda a
  situação sozinha.
- A pessoa da comunidade acadêmica só acessa detalhe de item "Disponível"; se tentar abrir detalhe de item em outra situação, o sistema mostra "Você não tem permissão para acessar esta tela."
- O `ADMIN_SADI` pode abrir o detalhe de itens "Disponível", "Solicitado" ou "Retirado".
- A pessoa acompanha a situação do item até a retirada.

## Registrar objeto encontrado (F03)

### Novo registro (comunidade acadêmica e SADI)

- Campo "Nome do Objeto" (descrição curta), com até 150 caracteres e ajuda
  visual discreta.
- Campo "Descrição" (observações e características detalhadas), opcional para a
  comunidade acadêmica e para o `ADMIN_SADI`, com a ajuda "Detalhes opcionais
  visíveis apenas para o SADI." O valor preenchido aparece somente para o
  `ADMIN_SADI` nas telas seguintes.
- Campo de local onde o objeto foi encontrado.
- Campo de data.
- Campo para enviar a foto do objeto.
- Botão "Registrar objeto".
- Ao salvar, mostrar: "Objeto enviado. Ele aparecerá na lista depois da
  confirmação do SADI."

**Mensagens:**

| Situação | Mensagem |
| --- | --- |
| Campo obrigatório vazio | "Preencha a descrição, o local e a data." |
| Nome do Objeto com mais de 150 caracteres | "O nome do objeto deve ter no máximo 150 caracteres." |
| Sem foto | "Adicione uma foto do objeto." |

### Registros pendentes (SADI)

- A tela é aberta pelo botão "Registros pendentes" da tela Início, navegando pelos botões, sem abrir endereço direto.
- Lista os registros aguardando confirmação, com foto, nome do objeto, descrição
  detalhada quando houver, local e data.
- Botões "Confirmar registro" e, ao lado dele, "Recusar registro" em cada item, visíveis somente para `ADMIN_SADI`.
- Ao confirmar, mostrar: "Registro confirmado. O item está disponível."
- Ao recusar, usar o mesmo serviço de situação da F05, mostrar "Registro recusado.", remover o item da lista e registrar a mudança em `historico_alteracao` na mesma operação.
- A comunidade acadêmica não vê os botões e recebe "Você não tem permissão para acessar esta tela."

## Registrar devolução (F04)

- Tela do SADI, aberta a partir do detalhe do item.
- Mostra foto, nome do objeto, descrição detalhada quando houver e situação do item.
- Campo de matrícula da pessoa responsável pela retirada.
- Botão "Registrar devolução".
- Aviso: "A conferência do dono do objeto é feita por você. O sistema não
  confirma sozinho."
- A pessoa precisa confirmar antes de registrar.
- Ao salvar, mostrar: "Devolução registrada com sucesso."

**Mensagens:**

| Situação | Mensagem |
| --- | --- |
| Matrícula vazia | "Informe a matrícula da pessoa responsável pela retirada." |
| Matrícula não encontrada | "Matrícula não encontrada." |
| Item já retirado | "Este item já foi retirado." |
| Item pendente de confirmação | "Este item ainda não foi confirmado pelo SADI." |

## Alterar status (F05)

- Tela do SADI, aberta a partir do detalhe do item, com o botão "Alterar situação" visível só para `ADMIN_SADI`.
- Mostra a situação atual do item.
- Em item "Pendente de confirmação", oferece só as opções "Disponível" e "Recusado". "Disponível" usa a confirmação da F03, sem caminho paralelo, gravando o validador, a situação e o histórico na mesma operação; "Recusado" marca o registro como não recebido ou inválido, grava o histórico e não mostra o item na consulta pública. A tela "Registros pendentes" da F03 continua existindo.
- Em item "Disponível", oferece só a opção "Solicitado".
- Em item "Solicitado", oferece só a opção "Disponível".
- Em item "Retirado" ou "Recusado", não mostra o botão "Alterar situação"; "Recusado" é situação final.
- Ao confirmar item "Pendente de confirmação", mostrar: "Registro confirmado. O item está disponível."
- Ao recusar item "Pendente de confirmação", mostrar: "Registro recusado."
- Nas demais transições, ao salvar, mostrar: "Situação atualizada com sucesso."

**Mensagens:**

| Situação | Mensagem |
| --- | --- |
| Situação fora das transições permitidas, inclusive enviada à força pelo endereço | "Esta situação não pode ser alterada por esta tela." |
| Comunidade tentando abrir tela do SADI | "Você não tem permissão para acessar esta tela." |

## Consultar histórico (F06)

### Botão na tela Início (SADI)

- O botão "Consultar histórico" aparece na tela Início, ao lado de "Registros
  pendentes", somente para o `ADMIN_SADI`.
- A COMUNIDADE não vê o botão. Se abrir o endereço da tela diretamente, recebe a
  mensagem "Você não tem permissão para acessar esta tela.".
- Caminho de uso normal: tela Início → botão "Consultar histórico".

### Tela geral "Consultar histórico" (SADI)

- A tela é somente leitura: não há ações de editar, apagar ou salvar dados.
- Mostra os itens que possuem pelo menos uma alteração registrada em
  `historico_alteracao`, em qualquer situação, inclusive "Recusado" e
  "Retirado".
- Itens sem alteração registrada não aparecem na lista.
- A lista vai da modificação mais recente para a mais antiga, usando a data/hora
  da última alteração de cada item.
- Campo de pesquisa pelo nome/descrição do objeto; a pesquisa não altera os
  registros de histórico.
- Cada item da lista abre a tela "Histórico do item" com `?origem=historico`,
  para que o botão "Voltar" saiba onde retornar.

### Histórico do item (SADI)

- O botão "Ver histórico" continua no detalhe do item e aparece somente para o
  `ADMIN_SADI`.
- Outro caminho de uso: tela Início → botão "Consultar itens" → detalhe do
  item → botão "Ver histórico", sem abrir endereço direto.
- O botão "Voltar" retorna para a tela geral "Consultar histórico" quando o
  histórico foi aberto pela lista (`?origem=historico`). Se o acesso veio do
  detalhe do item ou da URL direta, o botão retorna para o detalhe do item.
- A tela "Histórico do item" é somente leitura e tem os blocos "Retiradas" e
  "Alterações". O campo "Descrição" com as observações do objeto aparece nessa
  tela somente para o `ADMIN_SADI`.
- Bloco "Retiradas": mostra, para cada retirada, a matrícula do retirante em
  `matricula_retirante`, o servidor que entregou em `id_usuario_sadi`, a data e
  a hora em `data_hora_retirada` e a situação da solicitacao_retirada em
  `status_solicitacao` (por exemplo, "CONCLUIDA").
- Bloco "Alterações": mostra, de `historico_alteracao` pelo `id_objeto`, o campo
  alterado (`campo_alterado`), o valor anterior (`valor_anterior`), o valor novo
  (`valor_novo`), o usuário (`id_usuario`) e a data/hora (`data_hora`), da mais
  recente para a mais antiga, convertida para o horário de Brasília
  (`America/Sao_Paulo`).
- Se não houver retirada, mostrar: "Nenhuma retirada registrada para este item."
- A COMUNIDADE não vê o botão "Ver histórico" e, se forçar o endereço, recebe a
  mensagem "Você não tem permissão para acessar esta tela.".
- Sem login, mostrar: "Entre no sistema para continuar.".
- O histórico não pode ser alterado nem apagado.

## Editar objeto (F07)

- Tela do SADI, aberta a partir do detalhe do item.
- Mostra o campo "Nome do Objeto", com até 150 caracteres, o campo "Descrição"
  com as observações detalhadas, a data e a foto atual já preenchidos.
- Mostra o local cadastrado apenas como informação, sem campo para alterá-lo.
- Botão "Salvar alterações".
- Ao salvar, mostrar: "Objeto atualizado com sucesso."
- Se o nome do objeto ou a data ficar vazio, mostrar: "Preencha o nome do objeto
  e a data."

## Mensagens de permissão

| Situação | Mensagem |
| --- | --- |
| Comunidade tentando abrir tela do SADI | "Você não tem permissão para acessar esta tela." |
| Pessoa sem login tentando abrir uma tela | "Entre no sistema para continuar." |

## Cuidados com acessibilidade

- Todo campo tem um nome visível.
- O foco do teclado é sempre visível.
- Mensagens de erro aparecem perto do campo com problema.
- Botões e fotos têm texto ou nome acessível.
- Listas e tabelas têm cabeçalhos claros.
- A pessoa consegue usar o sistema sem depender do mouse.
