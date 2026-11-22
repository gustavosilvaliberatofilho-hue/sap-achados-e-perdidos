from behave import given, when, then
from django.contrib.auth import get_user_model

from src.infrastructure.models import Local, Midia, Objeto, Perfil

Usuario = get_user_model()


def entrar_no_sistema(context, matricula, perfil_nome, nome):
    # RN01, RN03 - ver docs/01-escopo-e-regras.md
    perfil, _ = Perfil.objects.get_or_create(nome=perfil_nome)
    usuario, _ = Usuario.objects.get_or_create(
        matricula=matricula,
        defaults={
            "email": f"{matricula}@ifma.edu.br",
            "nome": nome,
            "ativo": True,
            "perfil": perfil,
        },
    )
    usuario.set_password("Senha@123")
    usuario.ativo = True
    usuario.perfil = perfil
    usuario.save()
    context.page.goto(f"{context.base_url}/")
    context.page.fill("#matricula", matricula)
    context.page.fill("#senha", "Senha@123")
    context.page.click("button[type='submit']")
    context.page.wait_for_url(f"{context.base_url}/inicio/")


@given("que existem objetos cadastrados e validados no sistema:")
def step_objetos_cadastrados(context):
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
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
        dia, mes, ano = row["data"].split("/")
        local, _ = Local.objects.get_or_create(nome=row["local"])
        obj = Objeto.objects.create(
            descricao=row["descricao"],
            data_encontrado=f"{ano}-{mes}-{dia}",
            status_atual=row["status"],
            local=local,
            usuario_cadastro=usuario,
            criado_em=f"{ano}-{mes}-{dia}T00:00:00Z",
        )
        Midia.objects.create(
            objeto=obj,
            tipo_midia="FOTO",
            caminho_arquivo=f"/media/{obj.id_objeto}.jpg",
            data_envio=f"{ano}-{mes}-{dia}T00:00:00Z",
        )


@given("que um usuário entrou no sistema")
def step_usuario_entrou(context):
    # RN03, RN06 - acesso com perfil COMUNIDADE
    entrar_no_sistema(context, "2025101001", "COMUNIDADE", "Usuário Comunidade")


@given("que um servidor do SADI entrou no sistema")
@given("um servidor do SADI entrou no sistema")
def step_servidor_sadi_entrou(context):
    # RN03, RN07 - acesso com perfil ADMIN_SADI para usar o filtro de situação
    entrar_no_sistema(context, "1987654", "ADMIN_SADI", "Servidor SADI")


@when("ele acessa a consulta de achados e perdidos")
def step_acessa_consulta(context):
    context.page.goto(f"{context.base_url}/consulta/")


@then('ele vê os itens marcados como "DISPONIVEL" com descrição, local e data')
def step_ve_disponiveis(context):
    # RN06 - ver docs/01-escopo-e-regras.md
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "Biblioteca" in body
    assert "Caderno de Informática" in body
    assert "DISPONIVEL" in body


@when('ele pesquisa pelo termo "{termo}"')
def step_pesquisa_termo(context, termo):
    # RN07 - ver docs/01-escopo-e-regras.md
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
    # RN07 - ver docs/01-escopo-e-regras.md
    context.page.goto(f"{context.base_url}/consulta/")
    context.page.select_option("#situacao", situacao)
    context.page.click("button[type='submit']")


@then('o sistema exibe apenas o item "{descricao}"')
def step_exibe_apenas(context, descricao):
    body = context.page.content()
    assert descricao in body
    assert "Garrafa térmica azul" not in body
    assert "Caderno de Informática" not in body


@then('ele não vê o item "{descricao}"')
def step_nao_ve_item(context, descricao):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    assert descricao not in context.page.content()


@then("ele não vê controle de filtro por situação")
def step_nao_ve_filtro(context):
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
    assert context.page.locator("#situacao").count() == 0
    assert context.page.locator('label[for="situacao"]').count() == 0


@when('ele força a situação "{situacao}" pelo endereço da consulta')
def step_forca_situacao(context, situacao):
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
    context.page.goto(f"{context.base_url}/consulta/?situacao={situacao}")


@then('ele vê apenas itens com situação "DISPONIVEL"')
def step_ve_apenas_disponiveis(context):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "Caderno de Informática" in body
    assert "Carregador USB-C" not in body
    assert "RETIRADO" not in body


@when('ele abre os detalhes do item "{descricao}"')
def step_abre_detalhe(context, descricao):
    # RN08 - ver docs/01-escopo-e-regras.md
    context.item_detalhe = descricao
    context.page.goto(f"{context.base_url}/consulta/")
    context.page.click(f"text={descricao}")


@when('ele tenta abrir o detalhe do item "{descricao}"')
def step_tenta_abrir_detalhe(context, descricao):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    context.item_detalhe = descricao
    obj = Objeto.objects.get(descricao=descricao)
    context.page.goto(f"{context.base_url}/itens/{obj.id_objeto}/")


@then("ele vê a descrição completa, o local encontrado, a data, a foto e a situação atual")
def step_ve_detalhes(context):
    # RN08 - ver docs/01-escopo-e-regras.md
    obj = Objeto.objects.get(descricao=context.item_detalhe)
    body = context.page.content()
    assert obj.descricao in body
    assert obj.local.nome in body
    assert obj.data_encontrado in body
    assert obj.status_atual in body
    assert "<img" in body
