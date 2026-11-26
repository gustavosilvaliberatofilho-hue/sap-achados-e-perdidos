# 01 — Escopo, Glossário e Regras de Negócio

## Objetivo

Centralizar o registro dos objetos achados e perdidos do campus e acompanhar a
retirada de cada item, de forma rastreável e auditável, reduzindo a entrega do
objeto à pessoa errada e aumentando a confiança da comunidade na recuperação
dos seus pertences.

## Problema

Sem um registro centralizado de itens e de um histórico de retiradas, a
verificação da relação entre o objeto e seu possível dono é frágil: depende
apenas das informações dadas por quem procura o item. Isso gera erros de
entrega, dificuldade de gerenciar muitos itens e de rastrear o destino dos
objetos após a retirada.

## Perfis e permissões

| Perfil                | Ações no escopo                                                        |
|-----------------------|------------------------------------------------------------------------|
| Comunidade acadêmica  | Consultar itens, registrar objeto encontrado, acompanhar a situação    |
| Administrador do SADI | Confirmar registros, registrar devolução, alterar status, consultar histórico, editar objeto |

## Glossário

| Termo                     | Definição                                                              |
|---------------------------|------------------------------------------------------------------------|
| **SADI**                  | Setor responsável por guardar e administrar os achados e perdidos.     |
| **Comunidade Acadêmica**  | Alunos, docentes e demais pessoas que frequentam o campus.             |
| **Objeto (Item)**         | Pertence encontrado no campus e registrado no sistema.                 |
| **Registro**              | Cadastro de um objeto: descrição, local, data e foto.                  |
| **Situação (Status)**     | Estado do item: `PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO`, `RETIRADO` ou `RECUSADO`.  |
| **Matrícula**             | Matrícula acadêmica da pessoa responsável pela retirada do item.       |
| **Retirada (Devolução)**  | Entrega de um item a uma pessoa, registrada pelo SADI.                 |
| **Histórico**             | Conjunto de retiradas registradas, com os responsáveis e as informações da retirada. |

## Regras de Negócio

Toda implementação deve referenciar a RN em comentário.

### Autenticação e autorização
- **RN01** — Acesso só mediante autenticação válida.
- **RN02** — Cada usuário possui um perfil ativo: `COMUNIDADE` ou `ADMIN_SADI`.
- **RN03** — Confirmar registros, registrar devolução, alterar status, consultar
  histórico e editar objeto são ações exclusivas do `ADMIN_SADI`. Na consulta de
  itens, a comunidade acadêmica vê apenas itens `DISPONIVEL`, sem filtro de
  situação, e não acessa detalhes de itens que não estejam `DISPONIVEL`.

### Cadastro de objetos
- **RN04** — Um objeto encontrado deve ser registrado com descrição, local, data
  e foto. No cadastro, a descrição curta é apresentada como "Nome do Objeto" e
  aceita no máximo 150 caracteres. Tanto o `ADMIN_SADI` quanto a `COMUNIDADE`
  podem preencher a "Descrição" com observações e características detalhadas;
  esse campo é opcional. Depois do cadastro, a "Descrição" fica visível somente
  para o `ADMIN_SADI` em consulta, lista, detalhe e histórico (RN03, RN17).
- **RN05** — Um registro feito pela comunidade só passa a constar como
  `DISPONIVEL` após confirmação do `ADMIN_SADI`; até lá fica `PENDENTE_CONFIRMACAO`.
  Pela tela de status da F05, o `ADMIN_SADI` pode confirmar o registro
  (`PENDENTE_CONFIRMACAO` → `DISPONIVEL`) ou recusá-lo
  (`PENDENTE_CONFIRMACAO` → `RECUSADO`) quando o registro não foi recebido ou é
  inválido.

### Consulta
- **RN06** — A consulta de itens exibe para a comunidade acadêmica apenas
  objetos com situação `DISPONIVEL`, sem mostrar o local na lista. O
  `ADMIN_SADI` pode consultar objetos com situação `DISPONIVEL`, `SOLICITADO`
  ou `RETIRADO` e vê o local na lista; itens `PENDENTE_CONFIRMACAO` não aparecem
  na consulta.
- **RN07** — A pesquisa de objetos usa descrição para todos os perfis
  autenticados e pode usar local apenas para o `ADMIN_SADI`. Para a comunidade
  acadêmica, o campo de busca tem o rótulo "Busca por descrição" e o servidor
  ignora parâmetro de local enviado pelo endereço. O filtro por situação está
  disponível apenas para o `ADMIN_SADI`; para a comunidade acadêmica, a consulta
  considera apenas itens `DISPONIVEL`, mesmo que uma situação seja forçada pelo
  endereço.
- **RN08** — O sistema exibe as informações do objeto necessárias para que o
  possível dono o identifique e acompanhe sua situação até a retirada. O detalhe
  mostra a descrição curta com o rótulo "Nome do Objeto". As observações com
  características detalhadas do objeto aparecem com o rótulo "Descrição"
  somente para o `ADMIN_SADI`; para a comunidade acadêmica, esse campo fica
  oculto. O detalhe de item que não esteja `DISPONIVEL` é bloqueado para a
  comunidade acadêmica. O local de achado aparece no detalhe somente para o
  `ADMIN_SADI`.

### Situação do item
- **RN09** — Somente o `ADMIN_SADI` pode alterar a situação pela tela de F05
  (RN03), e apenas nas transições `PENDENTE_CONFIRMACAO` → `DISPONIVEL` (quando
  recebe o objeto fisicamente), `PENDENTE_CONFIRMACAO` → `RECUSADO` (quando o
  registro não foi recebido ou é inválido), `DISPONIVEL` → `SOLICITADO` e
  `SOLICITADO` → `DISPONIVEL` (desistência ou prazo de 14 dias vencido), sem
  rotina automática. A confirmação de `PENDENTE_CONFIRMACAO` na F05 reaproveita
  o serviço de confirmação da F03, sem criar um caminho paralelo: na mesma
  transação grava `id_usuario_validador`, muda para `DISPONIVEL`, registra em
  `historico_alteracao` (RN16) e mostra "Registro confirmado. O item está
  disponível."; a tela "Registros pendentes" da F03 continua existindo e mostra,
  ao lado de "Confirmar registro", o botão "Recusar registro" somente para
  `ADMIN_SADI`, que chega à tela pelo botão da tela Início, navegando pelos
  botões. A recusa usa o mesmo serviço de situação da F05, na mesma transação,
  muda para `RECUSADO`, registra em `historico_alteracao` (RN16), mostra
  "Registro recusado." e remove o item da lista; a COMUNIDADE fica bloqueada.
  `RETIRADO` e `RECUSADO` nunca mudam por esta tela:
  `RETIRADO` só a devolução da F04 define; `RECUSADO` é situação final. O
  servidor recusa qualquer outra transição, inclusive `PENDENTE_CONFIRMACAO` →
  `SOLICITADO` ou `RETIRADO` e as enviadas à força pelo endereço, com a mensagem
  "Esta situação não pode ser alterada por esta tela."; a tela oferece só as
  opções válidas para a situação atual ("Disponível" e "Recusado" em
  `PENDENTE_CONFIRMACAO`, "Solicitado" em `DISPONIVEL`, "Disponível" em
  `SOLICITADO`) e não mostra o botão "Alterar situação" em `RETIRADO` ou
  `RECUSADO`. Cada mudança grava `historico_alteracao` com `campo_alterado`,
  `valor_anterior`, `valor_novo`, `id_usuario` e `id_objeto` (RN16).
- **RN10** — A situação de um item é sempre uma de: `PENDENTE_CONFIRMACAO`,
  `DISPONIVEL`, `SOLICITADO`, `RETIRADO` ou `RECUSADO`, conforme as transições
  da RN09; `PENDENTE_CONFIRMACAO` passa a `DISPONIVEL` pela confirmação
  reaproveitada da F03, inclusive quando feita na F05, ou a `RECUSADO` pela recusa
  na F05. `RECUSADO` é situação final, não muda mais e não aparece na consulta
  pública. Itens `SOLICITADO` exibem, no detalhe e na lista do SADI, o texto
  "Solicitado há X dias", com X calculado a partir do último registro de
  `historico_alteracao` em que `status_atual` passou a `SOLICITADO`. Quando X
  passa de 14, exibem também "Prazo de 14 dias vencido", nunca apenas cor. A
  contagem é informativa e não altera a situação automaticamente.

### Retirada
- **RN11** — Toda retirada é vinculada à matrícula da pessoa responsável e
  salva no histórico. A matrícula informada deve ser de um usuário cadastrado.
  Ao registrar a devolução, o sistema cria, na mesma operação, uma
  `solicitacao_retirada` com status `CONCLUIDA` para esse usuário e liga a
  `retirada` a essa solicitação.
- **RN12** — O sistema não confirma o dono nem decide a devolução: a conferência
  e a autorização da retirada são decisão do `ADMIN_SADI`.

### Histórico
- **RN13** — O histórico mantém, para cada retirada, a matrícula do retirante em
  `retirada.matricula_retirante`, o servidor que entregou em
  `retirada.id_usuario_sadi`, a data e a hora em `retirada.data_hora_retirada` e
  a situação da solicitação ligada por `retirada.id_solicitacao`, em
  `solicitacao_retirada.status_solicitacao` (por exemplo, `CONCLUIDA`).
- **RN14** — O histórico de retiradas de um item só é consultado pelo
  `ADMIN_SADI` e refere-se a itens `RETIRADO`. A tela "Histórico do item" é
  somente leitura, com os blocos "Retiradas" e "Alterações", e é aberta pelo
  botão "Ver histórico" no detalhe do item pelos botões Início →
  "Consultar itens" → detalhe → "Ver histórico". O botão aparece somente para o
  `ADMIN_SADI`; a COMUNIDADE não o vê e é bloqueada no servidor mesmo forçando o
  endereço, com "Você não tem permissão para acessar esta tela.". Sem login, o
  sistema mostra "Entre no sistema para continuar.". Item sem retirada mostra
  "Nenhuma retirada registrada para este item.".

### Edição
- **RN15** — O `ADMIN_SADI` pode corrigir ou complementar o nome do objeto, a
  data, a foto e as observações (características detalhadas) de um objeto. O
  formulário usa os rótulos "Nome do Objeto" e "Descrição" para esses dois
  campos. O local de achado cadastrado é preservado: a edição não oferece campo
  para alterá-lo (RN04).

### Auditoria
- **RN16** — Toda alteração nos dados de objetos e de retiradas gera em
  `historico_alteracao` um registro com `campo_alterado`, `valor_anterior`,
  `valor_novo`, `id_usuario`, `id_objeto` e `data_hora`. Esse registro não pode
  ser alterado nem apagado: nenhuma funcionalidade oferece edição ou exclusão,
  e `UPDATE` e `DELETE` em `historico_alteracao` falham nos gatilhos de
  imutabilidade do contrato em `docs/database-schema.sql`. A consulta exibe o
  registro somente para leitura, da mais recente para a mais antiga.

### Segurança e qualidade
- **RN17** — Dados de objetos e retiradas ficam armazenados com proteção contra
  alterações e acessos não autorizados. As observações detalhadas ("Descrição")
  podem ser preenchidas no cadastro por ambos os perfis, mas são exibidas e
  enviadas somente ao `ADMIN_SADI` na consulta, lista, detalhe, histórico,
  edição e telas de devolução. A comunidade não vê o valor mesmo tendo-o
  preenchido.
- **RN18** — As informações são apresentadas de forma clara e simples. Datas e
  horas exibidas, inclusive no histórico de alterações e nas consultas, são
  convertidas para `America/Sao_Paulo` (horário de Brasília), com `USE_TZ` ativo.
- **RN19** — Consultas e operações principais respondem em tempo adequado em
  condições normais de uso.
