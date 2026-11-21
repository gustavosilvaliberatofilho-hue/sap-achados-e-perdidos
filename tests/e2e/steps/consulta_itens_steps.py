from behave import given, when, then
from django.contrib.auth import get_user_model

from src.infrastructure.models import Local, Midia, Objeto, Perfil

Usuario = get_user_model()


@given("que existem objetos cadastrados e validados no sistema:")
def step_objetos_cadastrados(context,):
    perfil_comunidade, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    usuario, _ = Usuario.objects.get_or_create(
        matricula="2025101001",
        defaults={
            "email": "2025101001@ifma.edu.br",
            "nome": "Usuário Comunidade",
            "ativo": True,
            "perfil": perfil_comunidade,
        },
    )
    if not usuario.has_usable_password():
        usuario.set_password("Senha@123")
        usuario.save()

    for row in context.table:
        local, _ = Local.objects.get_or_create(nome=row["local"])
        obj = Objeto.objects.create(
            descricao=row["descricao"],
            data_encontrado="2026-10-05",
            status_atual=row["status"],
            local=local,
            usuario_cadastro=usuario,
            criado_em="2026-10-05T00:00:00Z",
        )
        Midia.objects.create(
            objeto=obj,
            tipo_midia="FOTO",
            caminho_arquivo=f"/media/{obj.id_objeto}.jpg",
            data_envio="2026-10-05T00:00:00Z",
        )


@given("que um usuário entrou no sistema")
def step_usuario_entrou(context):
    perfil, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    usuario, _ = Usuario.objects.get_or_create(
        matricula="2025101001",
        defaults={
            "email": "2025101001@ifma.edu.br",
            "nome": "Usuário Comunidade",
            "ativo": True,
            "perfil": perfil,
        },
    )
    usuario.set_password("Senha@123")
    usuario.ativo = True
    usuario.perfil = perfil
    usuario.save()
    context.page.goto(f"{context.base_url}/")
    context.page.fill("#matricula", "2025101001")
    context.page.fill("#senha", "Senha@123")
    context.page.click("button[type='submit']")
    context.page.wait_for_url(f"{context.base_url}/inicio/")


@when("ele acessa a consulta de achados e perdidos")
def step_acessa_consulta(context):
    context.page.goto(f"{context.base_url}/consulta/")


@then('ele vê os itens marcados como "DISPONIVEL" com descrição, local e data')
def step_ve_disponiveis(context):
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "Biblioteca" in body
    assert "Caderno de Informática" in body
    assert "DISPONIVEL" in body


@when('ele pesquisa pelo termo "{termo}"')
def step_pesquisa_termo(context, termo):
    context.page.goto(f"{context.base_url}/consulta/")
    context.page.fill("#q", termo)
    context.page.click("button[type='submit']")


@then('o sistema exibe o item "{descricao}"')
def step_exibe_item(context, descricao):
    assert descricao in context.page.content()


@then("não exibe os itens de outros locais")
def step_nao_exibe_outros(context):
    body = context.page.content()
    assert "Caderno de Informática" not in body
    assert "Carregador USB-C" not in body


@when('ele filtra os objetos pela situação "{situacao}"')
def step_filtra_situacao(context, situacao):
    context.page.goto(f"{context.base_url}/consulta/")
    context.page.select_option("#situacao", situacao)
    context.page.click("button[type='submit']")


@then('o sistema exibe apenas o item "{descricao}"')
def step_exibe_apenas(context, descricao):
    body = context.page.content()
    assert descricao in body
    assert "Garrafa térmica azul" not in body
    assert "Caderno de Informática" not in body


@when('ele abre os detalhes do item "{descricao}"')
def step_abre_detalhe(context, descricao):
    context.page.goto(f"{context.base_url}/consulta/")
    context.page.click(f"text={descricao}")


@then("ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual")
def step_ve_detalhes(context):
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "Biblioteca" in body
    assert "2026-10-05" in body
    assert "DISPONIVEL" in body
    assert "<img" in body
