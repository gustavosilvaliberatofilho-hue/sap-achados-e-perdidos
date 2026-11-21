import pytest
from django.urls import reverse

from src.infrastructure.models import Local, Midia, Objeto, Perfil, Usuario


@pytest.fixture
def dados_consulta(db):
    perfil_comunidade, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    usuario = Usuario.objects.create_user(
        matricula="2025101001",
        email="c@ifma.edu.br",
        nome="Comunidade",
        senha="Senha@123",
        perfil=perfil_comunidade,
    )
    biblioteca = Local.objects.create(nome="Biblioteca")
    sala = Local.objects.create(nome="Sala 04")
    refeitorio = Local.objects.create(nome="Refeitório")
    portaria = Local.objects.create(nome="Portaria")

    def cria(descricao, data, status, local, foto):
        obj = Objeto.objects.create(
            descricao=descricao,
            data_encontrado=data,
            status_atual=status,
            local=local,
            usuario_cadastro=usuario,
            criado_em=f"{data}T00:00:00Z",
        )
        Midia.objects.create(objeto=obj, tipo_midia="FOTO", caminho_arquivo=foto, data_envio=f"{data}T00:00:00Z")
        return obj

    cria("Garrafa térmica azul", "2026-10-05", "DISPONIVEL", biblioteca, "/media/g.jpg")
    cria("Caderno de Informática", "2026-10-06", "DISPONIVEL", sala, "/media/c.jpg")
    cria("Carregador USB-C", "2026-10-01", "RETIRADO", refeitorio, "/media/u.jpg")
    cria("Mochila preta", "2026-10-08", "PENDENTE_CONFIRMACAO", portaria, "/media/m.jpg")
    return usuario


@pytest.mark.django_db
def test_consulta_exige_login(client):
    # RN01 - ver docs/01-escopo-e-regras.md
    resp = client.get(reverse("consulta_itens"), follow=True)
    assert resp.redirect_chain[0][0] == reverse("login")


@pytest.mark.django_db
def test_lista_apenas_disponiveis(client, dados_consulta):
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta)
    resp = client.get(reverse("consulta_itens"))
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" in conteudo
    assert "Carregador USB-C" not in conteudo
    assert "Mochila preta" not in conteudo


@pytest.mark.django_db
def test_pesquisa_por_local(client, dados_consulta):
    # RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta)
    resp = client.get(reverse("consulta_itens"), {"q": "Biblioteca"})
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" not in conteudo


@pytest.mark.django_db
def test_filtro_por_situacao(client, dados_consulta):
    # RN07, RN10 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta)
    resp = client.get(reverse("consulta_itens"), {"situacao": "RETIRADO"})
    conteudo = resp.content.decode()
    assert "Carregador USB-C" in conteudo
    assert "Garrafa térmica azul" not in conteudo


@pytest.mark.django_db
def test_detalhe_item(client, dados_consulta):
    # RN08 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta)
    obj = Objeto.objects.get(descricao="Garrafa térmica azul")
    resp = client.get(reverse("detalhe_item", args=[obj.id_objeto]))
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Biblioteca" in conteudo
    assert "2026-10-05" in conteudo
    assert "/media/g.jpg" in conteudo
    assert "DISPONIVEL" in conteudo
