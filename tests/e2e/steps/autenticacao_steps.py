from behave import given, when, then
from django.contrib.auth import get_user_model

from src.infrastructure.models import Perfil

Usuario = get_user_model()


def criar_usuario(matricula, senha, perfil_nome, ativo=True, nome="Usuário Teste"):
    perfil, _ = Perfil.objects.get_or_create(nome=perfil_nome)
    usuario, _ = Usuario.objects.get_or_create(
        matricula=matricula,
        defaults={
            "email": f"{matricula}@ifma.edu.br",
            "nome": nome,
            "ativo": ativo,
            "perfil": perfil,
        },
    )
    usuario.nome = nome
    usuario.ativo = ativo
    usuario.perfil = perfil
    usuario.set_password(senha)
    usuario.save()
    return usuario


@given('que existe um usuário ativo com matrícula "{matricula}", senha "{senha}" e perfil "{perfil}"')
def step_usuario_ativo(context, matricula, senha, perfil):
    criar_usuario(matricula, senha, perfil, ativo=True)
    context.credenciais = {"matricula": matricula, "senha": senha}


@given('que existe um servidor ativo do SADI com matrícula "{matricula}", senha "{senha}" e perfil "{perfil}"')
def step_servidor_ativo(context, matricula, senha, perfil):
    criar_usuario(matricula, senha, perfil, ativo=True, nome="Servidor SADI")
    context.credenciais = {"matricula": matricula, "senha": senha}


@given('que não existe um usuário cadastrado com a matrícula "{matricula}"')
def step_usuario_inexistente(context, matricula):
    assert not Usuario.objects.filter(matricula=matricula).exists()


@given('que existe um usuário inativo com matrícula "{matricula}" e senha "{senha}"')
def step_usuario_inativo(context, matricula, senha):
    criar_usuario(matricula, senha, "COMUNIDADE", ativo=False, nome="Usuário Inativo")


@given('que Gustavo entrou no sistema com perfil "{perfil}"')
@given('Gustavo entrou no sistema com perfil "{perfil}"')
def step_gustavo_logado(context, perfil):
    criar_usuario("2025101001", "Senha@123", perfil, ativo=True, nome="Gustavo")
    context.page.goto(f"{context.base_url}/")
    context.page.fill("#matricula", "2025101001")
    context.page.fill("#senha", "Senha@123")
    context.page.click("button[type='submit']")
    context.page.wait_for_url(f"{context.base_url}/inicio/")


@when("ele informa a matrícula e a senha corretas")
def step_informa_credenciais_corretas(context):
    credenciais = context.credenciais
    context.page.goto(f"{context.base_url}/")
    context.page.fill("#matricula", credenciais["matricula"])
    context.page.fill("#senha", credenciais["senha"])
    context.page.click("button[type='submit']")


@when('alguém tenta entrar com a matrícula "{matricula}" e a senha "{senha}"')
def step_tenta_entrar(context, matricula, senha):
    context.page.goto(f"{context.base_url}/")
    context.page.fill("#matricula", matricula)
    context.page.fill("#senha", senha)
    context.page.click("button[type='submit']")


@when('ele tenta entrar com a matrícula "{matricula}" e a senha "{senha}"')
def step_ele_tenta_entrar(context, matricula, senha):
    step_tenta_entrar(context, matricula, senha)


@when("alguém tenta acessar a tela de registrar objeto sem ter entrado no sistema")
def step_acessa_protegida(context):
    context.page.goto(f"{context.base_url}/registrar-objeto/")


@when("ele tenta registrar uma devolução")
def step_tenta_registrar_devolucao(context):
    context.page.goto(f"{context.base_url}/registrar-devolucao/")


@then("ele entra no sistema")
def step_entra_no_sistema(context):
    context.page.wait_for_url(f"{context.base_url}/inicio/")


@then('vê que o seu perfil é "{perfil}"')
def step_ve_perfil(context, perfil):
    conteudo = context.page.text_content("#perfil-usuario")
    assert perfil in conteudo


@then('o sistema mostra a mensagem "{mensagem}"')
def step_mostra_mensagem(context, mensagem):
    body = context.page.content()
    assert mensagem in body


@then("a pessoa continua na tela de entrada")
def step_continua_login(context):
    assert context.page.url.rstrip("/") == f"{context.base_url}"


@then("o acesso é negado")
def step_acesso_negado(context):
    assert "/inicio/" not in context.page.url


@then("o acesso à funcionalidade interna é impedido")
def step_acesso_interno_impedido(context):
    assert "/registrar-objeto/" not in context.page.url


@then("o sistema nega a ação")
def step_nega_acao(context):
    body = context.page.content()
    assert "Você não tem permissão para acessar esta tela." in body


@then('mostra a mensagem "{mensagem}"')
def step_mostra_mensagem_sem_o_sistema(context, mensagem):
    body = context.page.content()
    assert mensagem in body
