## SAP — Sistema de Achados e Perdidos

Projeto acadêmico do curso técnico de Informática (IFMA). O aplicativo ajuda o
SADI a registrar os objetos encontrados no campus, consultar os itens
disponíveis e acompanhar as devoluções aos donos.

As regras e as telas ficam descritas em `docs/` e em `openspec/`. Os testes de
ponta a ponta ficam em `tests/e2e/features/`.

## O que o sistema faz

- **F01 — Login:** acesso ao sistema conforme o perfil do usuário.
- **F02 — Consultar itens:** visualizar os itens que ainda estão marcados como
disponíveis.
- **F03 — Registrar objeto encontrado:** qualquer usuário adiciona um item ao
sistema; o registro deve ser confirmado pelo administrador do SADI.
- **F04 — Registrar devolução:** o administrador do SADI registra a devolução de
um bem a uma pessoa, salvando no histórico.
- **F05 — Alterar status:** o administrador do SADI altera o status do item de
acordo com sua situação atual.
- **F06 — Consultar histórico:** o administrador do SADI consulta o histórico de
devolução de um item devolvido.
- **F07 — Editar objeto:** o administrador do SADI corrige ou complementa os
dados de um item.

Não fazem parte deste projeto: identificação automática do proprietário,
confirmação automática de que o solicitante é o dono, decisão automática de
devolver um objeto, entrega ou transporte físico dos itens, localização de
objetos perdidos fora da instituição, reconhecimento automático de pessoas ou
objetos, notificações por WhatsApp, SMS ou e-mail e integração com outros
sistemas acadêmicos do IFMA. A conferência e a decisão continuam com os 
servidores do SADI.

## Por onde começar

Leia `AGENTS.md`.
Leia `docs/01-escopo-e-regras.md`.
Leia `docs/02-stack-tecnica.md`.
Abra a change da funcionalidade em `openspec/changes/`.
Leia o arquivo `.feature` correspondente em `tests/e2e/features/`.

## Ordem das funcionalidades

| Ordem | Change                     | O que entrega                       |
|-------|----------------------------|-------------------------------------|
| 1     | `F01-autenticacao`         | Login e permissões                  |
| 2     | `F02-consultar-itens`      | Consulta e pesquisa dos itens       |
| 3     | `F03-registrar-encontrado` | Cadastro de objetos encontrados     |
| 4     | `F04-registrar-devolucao`  | Devolução vinculada à matrícula     |
| 5     | `F05-alterar-status`       | Atualização da situação dos itens   |
| 6     | `F06-historico`            | Consulta do histórico de devoluções |
| 7     | `F07-editar-objeto`        | Correção e complemento dos dados    |

Uma funcionalidade só termina quando os cenários do `.feature` passam e as
tarefas de `tasks.md` estão concluídas.

## Como rodar

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

## Testes

```bash
source .venv/bin/activate
pytest
behave
```

## Como trabalhar com OpenSpec

```bash
openspec list
openspec status --change F01-autenticacao
openspec instructions apply --change F01-autenticacao
openspec validate --all
openspec archive F01-autenticacao
```

- Cada funcionalidade tem uma change em `openspec/changes/<change>/`.
- A implementação segue `tasks.md;` marque cada tarefa ao concluir.
- Ao terminar, arquive a change.
- As capacidades do projeto são: `autenticacao`, `consulta`, `cadastro`,
  `devolucao`, `status`, `historico` e `edicao`.

## Como usar com o OpenCode

```bash
git clone <repo> sap-achados-perdidos && cd sap-achados-perdidos
opencode
> Implemente a change F01-autenticacao seguindo
> openspec/changes/F01-autenticacao/tasks.md e
> tests/e2e/features/F01-autenticacao.feature.
```