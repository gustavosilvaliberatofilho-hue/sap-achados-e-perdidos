import pytest
from django.urls import reverse


CSS_LINK = 'href="/static/presentation/estilos.css"'


@pytest.mark.django_db
def test_tela_de_entrada_carrega_estilos_e_mantem_campos(client):
    # RN18 - ver docs/01-escopo-e-regras.md
    resp = client.get(reverse("login"))
    conteudo = resp.content.decode()
    assert resp.status_code == 200
    assert CSS_LINK in conteudo
    assert 'id="matricula"' in conteudo
    assert 'id="senha"' in conteudo
    assert ">Entrar</button>" in conteudo
    assert 'class="barra-sistema"' in conteudo


@pytest.mark.django_db
def test_folha_de_estilos_e_carregada_em_todas_as_telas_protegidas(
    client, usuario_admin, objeto_devolucao
):
    # RN01, RN18 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    id_objeto = objeto_devolucao.id_objeto
    sessao = client.session
    sessao["devolucao_pendente"] = {"id_objeto": id_objeto, "matricula": "2025101001"}
    sessao.save()

    rotas = [
        reverse("inicio"),
        reverse("consulta_itens"),
        reverse("detalhe_item", args=[id_objeto]),
        reverse("editar_objeto", args=[id_objeto]),
        reverse("consulta_historico_geral"),
        reverse("historico_item", args=[id_objeto]),
        reverse("registrar_objeto"),
        reverse("registros_pendentes"),
        reverse("registrar_devolucao"),
        reverse("formulario_devolucao", args=[id_objeto]),
        reverse("confirmar_devolucao", args=[id_objeto]),
        reverse("devolucao_concluida", args=[id_objeto]),
    ]

    for url in rotas:
        resp = client.get(url)
        assert resp.status_code == 200, url
        assert CSS_LINK in resp.content.decode(), url


@pytest.mark.django_db
def test_barra_de_navegacao_nao_adiciona_forms_na_tela_somente_leitura(
    client, usuario_admin, objeto_devolucao
):
    # RN14, RN16, RN18 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    resp = client.get(reverse("historico_item", args=[objeto_devolucao.id_objeto]))
    conteudo = resp.content.decode()
    assert 'class="barra-sistema"' in conteudo
    assert "ADMIN_SADI" in conteudo
    assert "<form" not in conteudo
