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
def test_tela_de_entrada_usa_teclado_de_texto(client):
    # RN01, RN18 - ver docs/01-escopo-e-regras.md
    conteudo = client.get(reverse("login")).content.decode()
    assert 'type="text"' in conteudo
    assert 'type="password"' in conteudo
    assert 'type="number"' not in conteudo
    assert conteudo.count('inputmode="text"') == 2
    assert 'inputmode="numeric"' not in conteudo
    assert "Apenas números" not in conteudo
    assert "Letras, números e símbolos são aceitos." in conteudo


@pytest.mark.django_db
def test_formulario_devolucao_usa_teclado_de_texto_para_matricula(
    client, usuario_admin, objeto_devolucao
):
    # RN11, RN18 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    conteudo = client.get(
        reverse("formulario_devolucao", args=[objeto_devolucao.id_objeto])
    ).content.decode()
    assert 'id="matricula"' in conteudo
    assert 'inputmode="text"' in conteudo
    assert 'inputmode="numeric"' not in conteudo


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


def _bloco_acoes(conteudo, classe):
    inicio = conteudo.index(f'class="bloco-acoes {classe}"')
    return conteudo[inicio : conteudo.index("</section>", inicio)]


@pytest.mark.django_db
def test_detalhe_organiza_acoes_em_blocos_para_admin(
    client, usuario_admin, objeto_devolucao
):
    client.force_login(usuario_admin)
    conteudo = client.get(
        reverse("detalhe_item", args=[objeto_devolucao.id_objeto])
    ).content.decode()

    bloco_situacao = _bloco_acoes(conteudo, "bloco-acoes-situacao")
    bloco_objeto = _bloco_acoes(conteudo, "bloco-acoes-objeto")
    bloco_navegacao = _bloco_acoes(conteudo, "bloco-acoes-navegacao")

    assert conteudo.index(bloco_situacao) < conteudo.index(bloco_objeto)
    assert conteudo.index(bloco_objeto) < conteudo.index(bloco_navegacao)
    assert 'id="situacao-nova"' in bloco_situacao
    assert 'id="botao-alterar-situacao"' in bloco_situacao
    assert 'id="botao-registrar-devolucao"' in bloco_objeto
    assert 'id="botao-editar-objeto"' in bloco_objeto
    assert conteudo.index('id="botao-registrar-devolucao"') < conteudo.index(
        'id="botao-editar-objeto"'
    )
    assert 'id="botao-ver-historico"' in bloco_navegacao
    assert ">Voltar</a>" in bloco_navegacao


@pytest.mark.django_db
def test_detalhe_da_comunidade_mantem_apenas_bloco_de_navegacao(
    client, usuario_comunidade, objeto_devolucao
):
    client.force_login(usuario_comunidade)
    conteudo = client.get(
        reverse("detalhe_item", args=[objeto_devolucao.id_objeto])
    ).content.decode()

    assert "bloco-acoes-situacao" not in conteudo
    assert "bloco-acoes-objeto" not in conteudo
    assert "bloco-acoes-navegacao" in conteudo
    assert 'id="botao-ver-historico"' not in conteudo
    assert ">Voltar</a>" in conteudo
