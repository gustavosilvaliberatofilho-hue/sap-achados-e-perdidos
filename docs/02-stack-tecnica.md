# 02 — Tecnologias do projeto (versão site)

## O que usamos

- **Python 3.12** para escrever o sistema.
- **Django 5** para cuidar das páginas, do banco e das regras de acesso.
- **SQLite** como banco de dados, guardado no arquivo `db.sqlite3`.
- **Django Templates** para montar as páginas em HTML.
- **Bootstrap 5** para o visual das telas.
- **Pillow** para receber e guardar as fotos dos objetos.
- **pytest** para os testes automáticos.
- **Behave + Playwright** para os testes de ponta a ponta.

## Como o sistema é organizado

```text
src/
├── domain/          # regras do negócio (item, retirada, situação, histórico)
├── application/     # ações do sistema (registrar objeto, registrar devolução)
├── infrastructure/  # banco de dados e acesso aos dados
├── presentation/    # telas, rotas e controle de acesso
└── shared/          # coisas usadas por várias partes
```

- As regras ficam separadas das telas e do banco.
- As regras de negócio devem citar a RN correspondente.
- Os nomes do domínio ficam em português; nomes técnicos ficam em inglês.
- As fotos são convertidas para JPEG e gravadas em `midia.caminho_arquivo` como
  Data URI `data:image/jpeg;base64,...`, sem depender de arquivos locais em
  `media/` (importante em produção no Render, com `DEBUG=False`).

## Cuidados importantes

- **RN19** — as telas principais devem responder em tempo adequado.
- **RN01** — todas as páginas protegidas exigem login, menos a tela de entrada.
- **RN03** — ações do SADI ficam bloqueadas para a comunidade acadêmica, na rota
  e não só no botão escondido.
- **RN16** — o histórico de mudanças não pode ser apagado nem alterado.

## Banco de dados

- O contrato do banco fica em `docs/database-schema.sql`.
- Não altere esse arquivo sem aprovação e sem criar a migração correspondente.
- Senhas nunca são guardadas como texto.
- Toda alteração nos dados de objetos e de retiradas deve guardar quem mudou,
  quando e o que mudou (RN16).

## Comandos do dia a dia

```bash
python manage.py runserver
python manage.py migrate
python manage.py seed
pytest
behave
```
