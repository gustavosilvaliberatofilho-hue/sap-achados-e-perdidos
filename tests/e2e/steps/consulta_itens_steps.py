from behave import given, when, then
from django.contrib.auth import get_user_model

from src.infrastructure.models import Local, Midia, Objeto, Perfil

from auxiliares import abrir_consulta, abrir_detalhe_pela_lista, foto_data_uri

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
            caminho_arquivo=foto_data_uri(),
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
    # RN06 - navegação normal a partir da tela Início
    abrir_consulta(context)


@then('ele vê os itens marcados como "DISPONIVEL" com descrição e data')
def step_ve_disponiveis_sem_local(context):
    # RN03, RN06 - a comunidade vê descrição e data, sem o local
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "05/10/2026" not in body
    assert "2026-10-05" in body
    assert "Caderno de Informática" in body
    assert "2026-10-06" in body
    assert "DISPONIVEL" in body
    assert "Carregador USB-C" not in body


@then('ele não vê o rótulo "Local:" na lista')
def step_nao_ve_rotulo_local_lista(context):
    # RN03, RN06, RN07, RN08 - o local não é exibido para a comunidade
    assert "Local:" not in context.page.content()


@then('ele vê o rótulo "Local:" na lista')
def step_ve_rotulo_local_lista(context):
    # RN06, RN08 - o servidor do SADI vê o local na lista
    assert "Local:" in context.page.content()


@then('ele vê os itens marcados como "DISPONIVEL" com descrição, local e data')
def step_ve_disponiveis(context):
    # RN06 - ver docs/01-escopo-e-regras.md
    body = context.page.content()
    assert "Garrafa térmica azul" in body
    assert "Biblioteca" in body
    assert "Caderno de Informática" in body
    assert "DISPONIVEL" in body


@then('ele vê o campo de busca com o rótulo "Busca por descrição"')
def step_ve_busca_descricao(context):
    # RN03, RN06, RN07 - comunidade pesquisa somente por descrição
    assert "Busca por descrição" in context.page.content()
    assert "Busca por descrição ou local" not in context.page.content()


@when('ele pesquisa pelo termo "{termo}"')
def step_pesquisa_termo(context, termo):
    # RN07 - ver docs/01-escopo-e-regras.md
    abrir_consulta(context)
    context.page.fill("#q", termo)
    context.page.click("button[type='submit']")


@then('o sistema exibe o item "{descricao}"')
def step_exibe_item(context, descricao):
    assert descricao in context.page.content()


@then('o sistema não exibe o item "{descricao}" por esse local')
def step_nao_exibe_item_por_local(context, descricao):
    # RN07 - nome de local não encontra o item para a comunidade
    assert descricao not in context.page.content()


@then("não exibe os itens de outros locais")
def step_nao_exibe_outros(context):
    body = context.page.content()
    assert "Caderno de Informática" not in body
    assert "Carregador USB-C" not in body


@when('ele força o parâmetro de local "{local}" pelo endereço da consulta')
def step_forca_local(context, local):
    # RN03, RN07 - parâmetro enviado diretamente pelo endereço deve ser ignorado
    context.page.goto(f"{context.base_url}/consulta/?local={local}")


@then("o sistema não filtra os itens por local")
@then('ele vê os itens "{primeiro}" e "{segundo}"')
def step_ve_itens_forcados(context, primeiro="Garrafa térmica azul", segundo="Caderno de Informática"):
    # RN03, RN07 - a consulta da comunidade continua mostrando todos os disponíveis
    body = context.page.content()
    assert primeiro in body
    assert segundo in body


@when('ele filtra os objetos pela situação "{situacao}"')
def step_filtra_situacao(context, situacao):
    # RN07 - ver docs/01-escopo-e-regras.md
    abrir_consulta(context)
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
    abrir_detalhe_pela_lista(context, descricao)


@when('ele tenta abrir o detalhe do item "{descricao}"')
def step_tenta_abrir_detalhe(context, descricao):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    context.item_detalhe = descricao
    obj = Objeto.objects.get(descricao=descricao)
    context.page.goto(f"{context.base_url}/itens/{obj.id_objeto}/")


@then('ele vê o rótulo "Nome do Objeto", a data, a foto e a situação atual')
def step_ve_detalhes_sem_local(context):
    # RN08, RN18 - a comunidade vê nome do objeto, data, foto e situação, sem o local
    obj = Objeto.objects.get(descricao=context.item_detalhe)
    body = context.page.content()
    assert "Nome do Objeto" in body
    assert obj.descricao in body
    assert obj.data_encontrado in body
    assert obj.status_atual in body
    assert "<img" in body
    assert "Local encontrado" not in body
    assert obj.local.nome not in body


@then("ele não vê a descrição detalhada do item")
def step_nao_ve_descricao_detalhada(context):
    # RN17, RN18 - a comunidade não recebe o campo de observações detalhadas
    assert "Descrição" not in context.page.content()


@then('ele não vê o rótulo "Local encontrado" no detalhe')
def step_nao_ve_local_no_detalhe(context):
    # RN03, RN06, RN08 - o local não aparece no detalhe da comunidade
    assert "Local encontrado" not in context.page.content()


@then(
    'ele vê o rótulo "Nome do Objeto", o local encontrado, a data, a foto e a situação atual'
)
def step_ve_detalhes(context):
    # RN08 - ver docs/01-escopo-e-regras.md
    obj = Objeto.objects.get(descricao=context.item_detalhe)
    body = context.page.content()
    assert "Nome do Objeto" in body
    assert obj.descricao in body
    assert "Local encontrado" in body
    assert obj.local.nome in body
    assert obj.data_encontrado in body
    assert obj.status_atual in body
    assert "<img" in body


@then('ele vê o rótulo "Descrição" no detalhe')
def step_ve_descricao_no_detalhe(context):
    # RN08, RN17 - o ADMIN_SADI vê o campo de observações detalhadas
    assert "Descrição" in context.page.content()
