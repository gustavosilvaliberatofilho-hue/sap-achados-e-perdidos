import pytest
from django.urls import reverse

from src.infrastructure.models import Perfil, Usuario


@pytest.mark.django_db
def test_login_comunidade_redireciona_para_inicio(client, usuario_comunidade):
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    resp = client.post(reverse("login"), {"matricula": "2025101001", "senha": "Senha@123"})
    assert resp.status_code == 302
    assert resp.url == reverse("inicio")


@pytest.mark.django_db
def test_login_admin_redireciona_para_inicio(client, usuario_admin):
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    resp = client.post(reverse("login"), {"matricula": "1987654", "senha": "Senha@123"})
    assert resp.status_code == 302
    assert resp.url == reverse("inicio")


@pytest.mark.django_db
def test_login_credenciais_invalidas(client, db):
    # RN01 - ver docs/01-escopo-e-regras.md
    resp = client.post(reverse("login"), {"matricula": "0000000", "senha": "Senha@123"})
    assert resp.status_code == 200
    assert "Matrícula ou senha inválidos." in resp.content.decode()


@pytest.mark.django_db
def test_login_usuario_inativo(client, usuario_inativo):
    # RN01 - ver docs/01-escopo-e-regras.md
    resp = client.post(reverse("login"), {"matricula": "2025101099", "senha": "Senha@123"})
    assert resp.status_code == 200
    assert "Usuário inativo." in resp.content.decode()


@pytest.mark.django_db
def test_area_protegida_sem_autenticacao(client):
    # RN01 - ver docs/01-escopo-e-regras.md
    resp = client.get(reverse("registrar_objeto"), follow=True)
    assert resp.redirect_chain[0][0] == reverse("login")
    assert "Entre no sistema para continuar." in resp.content.decode()


@pytest.mark.django_db
def test_comunidade_bloqueada_em_acao_admin(client, usuario_comunidade):
    # RN01, RN03 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    resp = client.get(reverse("registrar_devolucao"), follow=True)
    assert any(url == reverse("inicio") for url, _ in resp.redirect_chain)
    assert "Você não tem permissão para acessar esta tela." in resp.content.decode()


@pytest.mark.django_db
def test_admin_acessa_acao_admin(client, usuario_admin):
    # RN03 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    resp = client.get(reverse("registrar_devolucao"))
    assert resp.status_code == 200


@pytest.mark.django_db
def test_modelo_usuario_e_perfil_segundo_contrato(perfis):
    # RN02 - ver docs/01-escopo-e-regras.md
    assert Perfil.objects.filter(nome="COMUNIDADE").exists()
    assert Perfil.objects.filter(nome="ADMIN_SADI").exists()
    usuario = Usuario.objects.create_user(
        matricula="111",
        email="u@ifma.edu.br",
        nome="U",
        senha="Senha@123",
        id_perfil=perfis["COMUNIDADE"].id_perfil,
    )
    assert usuario.perfil.nome == "COMUNIDADE"
