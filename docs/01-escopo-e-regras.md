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
| **Situação (Status)**     | Estado do item: `PENDENTE_CONFIRMACAO`, `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`.  |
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
  e foto.
- **RN05** — Um registro feito pela comunidade só passa a constar como
  `DISPONIVEL` após confirmação do `ADMIN_SADI`; até lá fica `PENDENTE_CONFIRMACAO`
  *(a confirmar)*.

### Consulta
- **RN06** — A consulta de itens exibe para a comunidade acadêmica apenas
  objetos com situação `DISPONIVEL`. O `ADMIN_SADI` pode consultar objetos com
  situação `DISPONIVEL`, `SOLICITADO` ou `RETIRADO`; itens
  `PENDENTE_CONFIRMACAO` não aparecem na consulta.
- **RN07** — A pesquisa de objetos pode usar descrição ou local para todos os
  perfis autenticados. O filtro por situação está disponível apenas para o
  `ADMIN_SADI`; para a comunidade acadêmica, a consulta considera apenas itens
  `DISPONIVEL`, mesmo que uma situação seja forçada pelo endereço.
- **RN08** — O sistema exibe as informações do objeto necessárias para que o
  possível dono o identifique e acompanhe sua situação até a retirada. O detalhe
  de item que não esteja `DISPONIVEL` é bloqueado para a comunidade acadêmica.

### Situação do item
- **RN09** — A situação de um item só pode ser alterada pelo `ADMIN_SADI`.
- **RN10** — A situação de um item é sempre uma de: `PENDENTE_CONFIRMACAO`, `DISPONIVEL`,
  `SOLICITADO` ou `RETIRADO` *(a confirmar)*.

### Retirada
- **RN11** — Toda retirada é vinculada à matrícula da pessoa responsável e
  salva no histórico. A matrícula informada deve ser de um usuário cadastrado.
  Ao registrar a devolução, o sistema cria, na mesma operação, uma
  `solicitacao_retirada` com status `CONCLUIDA` para esse usuário e liga a
  `retirada` a essa solicitação.
- **RN12** — O sistema não confirma o dono nem decide a devolução: a conferência
  e a autorização da retirada são decisão do `ADMIN_SADI`.

### Histórico
- **RN13** — O histórico mantém, para cada retirada, o responsável e as
  informações relacionadas.
- **RN14** — O histórico de um item só é consultado pelo `ADMIN_SADI` e
  refere-se a itens `RETIRADO`.

### Edição
- **RN15** — O `ADMIN_SADI` pode corrigir ou complementar os dados de um objeto.

### Auditoria
- **RN16** — Toda alteração nos dados de objetos e de retiradas gera um registro
  com usuário, data, hora e o que foi alterado. Esse registro não pode ser
  alterado nem apagado.

### Segurança e qualidade
- **RN17** — Dados de objetos e retiradas ficam armazenados com proteção contra
  alterações e acessos não autorizados.
- **RN18** — As informações são apresentadas de forma clara e simples.
- **RN19** — Consultas e operações principais respondem em tempo adequado em
  condições normais de uso.
