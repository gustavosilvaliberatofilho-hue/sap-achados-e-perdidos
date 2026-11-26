import pytest
from django.db import connection, transaction
from django.db.utils import DatabaseError
from django.urls import reverse

from src.infrastructure.models import (
    HistoricoAlteracao,
    Local,
    Objeto,
    Retirada,
    SolicitacaoRetirada,
)


@pytest.fixture
def dados_historico(db, perfis, usuario_comunidade, usuario_admin, local_biblioteca):
    refeitorio = Local.objects.create(nome="Refeitório")
    retirado = Objeto.objects.create(
        descricao="Carregador USB-C",
        data_encontrado="2026-10-01",
        status_atual="RETIRADO",
        local=refeitorio,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-01T00:00:00Z",
    )
    disponivel = Objeto.objects.create(
        descricao="Garrafa térmica azul",
        data_encontrado="2026-10-05",
        status_atual="DISPONIVEL",
        local=local_biblioteca,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-05T00:00:00Z",
        observacoes="Detalhes internos do item.",
    )
    recusado = Objeto.objects.create(
        descricao="Fone de ouvido recusado",
        data_encontrado="2026-10-03",
        status_atual="RECUSADO",
        local=local_biblioteca,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-03T00:00:00Z",
    )
    sem_historico = Objeto.objects.create(
        descricao="Caderno sem histórico",
        data_encontrado="2026-10-04",
        status_atual="DISPONIVEL",
        local=local_biblioteca,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-04T00:00:00Z",
    )
    solicitacao = SolicitacaoRetirada.objects.create(
        data_solicitacao="2026-10-07T14:30:00+00:00",
        status_solicitacao="CONCLUIDA",
        objeto=retirado,
        usuario_solicitando=usuario_comunidade,
        usuario_analista=usuario_admin,
    )
    retirada = Retirada.objects.create(
        data_hora_retirada="07/10/2026 14:30",
        solicitacao=solicitacao,
        objeto=retirado,
        matricula_retirante="2025101001",
        usuario_sadi=usuario_admin,
    )
    alteracao_antiga = HistoricoAlteracao.objects.create(
        data_hora="06/10/2026 10:00",
        campo_alterado="descricao",
        valor_anterior="Carregador USB",
        valor_novo="Carregador USB-C",
        usuario=usuario_admin,
        objeto=retirado,
    )
    alteracao_nova = HistoricoAlteracao.objects.create(
        data_hora="07/10/2026 14:30",
        campo_alterado="status_atual",
        valor_anterior="SOLICITADO",
        valor_novo="RETIRADO",
        usuario=usuario_admin,
        objeto=retirado,
    )
    alteracao_disponivel = HistoricoAlteracao.objects.create(
        data_hora="08/10/2026 09:00",
        campo_alterado="descricao",
        valor_anterior="Garrafa térmica",
        valor_novo="Garrafa térmica azul",
        usuario=usuario_admin,
        objeto=disponivel,
    )
    alteracao_recusado = HistoricoAlteracao.objects.create(
        data_hora="09/10/2026 11:00",
        campo_alterado="status_atual",
        valor_anterior="PENDENTE_CONFIRMACAO",
        valor_novo="RECUSADO",
        usuario=usuario_admin,
        objeto=recusado,
    )
    return {
        "admin": usuario_admin,
        "comunidade": usuario_comunidade,
        "retirado": retirado,
        "disponivel": disponivel,
        "recusado": recusado,
        "sem_historico": sem_historico,
        "retirada": retirada,
        "alteracao_antiga": alteracao_antiga,
        "alteracao_nova": alteracao_nova,
        "alteracao_disponivel": alteracao_disponivel,
        "alteracao_recusado": alteracao_recusado,
    }


def _url_item(item):
    return reverse("historico_item", args=[item.id_objeto])


def _url_geral():
    return reverse("consulta_historico_geral")


@pytest.mark.django_db
def test_historico_exige_login(client, dados_historico):
    # RN01, RN03 - sem login o sistema pede entrada antes de mostrar o histórico
    resp = client.get(_url_item(dados_historico["retirado"]), follow=True)
    conteudo = resp.content.decode()
    assert resp.redirect_chain[0][0] == reverse("login")
    assert "Entre no sistema para continuar." in conteudo
    assert "Histórico do item" not in conteudo


@pytest.mark.django_db
def test_comunidade_e_bloqueada_mesmo_forcando_o_endereco(client, dados_historico):
    # RN03, RN14 - o bloqueio é do servidor, não só do botão escondido
    client.force_login(dados_historico["comunidade"])
    resp = client.get(_url_item(dados_historico["retirado"]), follow=True)
    conteudo = resp.content.decode()
    assert resp.redirect_chain[0][0] == reverse("inicio")
    assert "Você não tem permissão para acessar esta tela." in conteudo
    assert "bloco-retiradas" not in conteudo
    assert "2025101001" not in conteudo
    # RN08, RN17 - a descrição detalhada não vaza para a comunidade
    assert "Descrição" not in conteudo
    assert "Detalhes internos do item." not in conteudo


@pytest.mark.django_db
def test_admin_ve_botao_ver_historico_no_detalhe(client, dados_historico):
    # RN03, RN14 - o botão aparece no detalhe somente para o ADMIN_SADI
    client.force_login(dados_historico["admin"])
    url = reverse("detalhe_item", args=[dados_historico["retirado"].id_objeto])
    conteudo = client.get(url).content.decode()
    assert 'id="botao-ver-historico"' in conteudo
    assert "Ver histórico" in conteudo
    assert _url_item(dados_historico["retirado"]) in conteudo


@pytest.mark.django_db
def test_comunidade_nao_ve_botao_ver_historico(client, dados_historico):
    # RN03, RN14 - a comunidade não vê ação de histórico nem no item disponível
    client.force_login(dados_historico["comunidade"])
    url = reverse("detalhe_item", args=[dados_historico["disponivel"].id_objeto])
    conteudo = client.get(url).content.decode()
    assert 'id="botao-ver-historico"' not in conteudo
    assert "Ver histórico" not in conteudo


@pytest.mark.django_db
def test_admin_ve_bloco_retiradas_com_campos_do_contrato(client, dados_historico):
    # RN13, RN14 - matrícula, servidor, data/hora e situação da solicitação
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_item(dados_historico["retirado"])).content.decode()
    assert 'id="bloco-retiradas"' in conteudo
    for campo in (
        "matricula_retirante",
        "id_usuario_sadi",
        "data_hora_retirada",
        "status_solicitacao",
    ):
        assert campo in conteudo
    assert "2025101001" in conteudo
    assert "1987654 (Servidor SADI)" in conteudo
    assert "07/10/2026 14:30" in conteudo
    assert "CONCLUIDA" in conteudo


@pytest.mark.django_db
def test_item_sem_retirada_mostra_mensagem(client, dados_historico):
    # RN14 - item sem retirada mostra a mensagem exata
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_item(dados_historico["disponivel"])).content.decode()
    assert "Nenhuma retirada registrada para este item." in conteudo
    assert "2025101001" not in conteudo


@pytest.mark.django_db
def test_admin_ve_descricao_detalhada_no_historico(client, dados_historico):
    # RN08, RN17 - a descrição detalhada aparece apenas na tela restrita ao SADI
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_item(dados_historico["disponivel"])).content.decode()
    assert "Descrição" in conteudo
    assert "Detalhes internos do item." in conteudo


@pytest.mark.django_db
def test_admin_ve_alteracoes_da_mais_recente_para_a_mais_antiga(client, dados_historico):
    # RN16 - trilha somente leitura com campo, valores, usuário e data/hora
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_item(dados_historico["retirado"]))
    conteudo = resp.content.decode()
    assert 'id="bloco-alteracoes"' in conteudo
    for campo in ("campo_alterado", "valor_anterior", "valor_novo", "id_usuario", "data_hora"):
        assert campo in conteudo
    assert "status_atual" in conteudo
    assert "SOLICITADO" in conteudo
    assert "RETIRADO" in conteudo
    assert "descricao" in conteudo
    assert "1987654 (Servidor SADI)" in conteudo
    assert [a["data_hora"] for a in resp.context["alteracoes"]] == [
        "07/10/2026 14:30",
        "06/10/2026 10:00",
    ]


@pytest.mark.django_db
def test_data_hora_registrada_em_utc_aparece_em_brasilia(client, dados_historico):
    # RN16, RN18 - histórico individual e lista geral usam America/Sao_Paulo
    client.force_login(dados_historico["admin"])
    HistoricoAlteracao.objects.create(
        data_hora="2026-10-09T11:00:00+00:00",
        campo_alterado="observacoes",
        valor_anterior="",
        valor_novo="Com tampa",
        usuario=dados_historico["admin"],
        objeto=dados_historico["disponivel"],
    )

    individual = client.get(_url_item(dados_historico["disponivel"]))
    assert "09/10/2026 08:00" in individual.content.decode()
    assert "09/10/2026 11:00" not in individual.content.decode()

    geral = client.get(_url_geral())
    item = next(
        item for item in geral.context["itens"] if item["id_objeto"] == dados_historico["disponivel"].id_objeto
    )
    assert item["data_hora_ultima_alteracao"] == "09/10/2026 08:00"


@pytest.mark.django_db
def test_tela_de_historico_e_somente_leitura(client, dados_historico):
    # RN14, RN16 - a tela não oferece salvar, editar, excluir nem formulário
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_item(dados_historico["retirado"])).content.decode()
    assert "<form" not in conteudo
    for acao in ("Salvar", "Editar", "Excluir", "Apagar"):
        assert acao not in conteudo


@pytest.mark.django_db
def test_migracoes_recriam_os_gatilhos_de_imutabilidade(dados_historico):
    # RN16 - os gatilhos do contrato existem depois das migrações do Django
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'trigger' "
            "AND name IN ('trg_historico_sem_update', 'trg_historico_sem_delete')"
        )
        nomes = {linha[0] for linha in cursor.fetchall()}
    assert nomes == {"trg_historico_sem_update", "trg_historico_sem_delete"}


@pytest.mark.django_db
def test_update_e_delete_em_historico_alteracao_sao_rejeitados(dados_historico):
    # RN16 - UPDATE e DELETE falham no banco e o registro original permanece
    registro = dados_historico["alteracao_nova"]

    with pytest.raises(DatabaseError):
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE historico_alteracao SET valor_novo = 'ADULTERADO' "
                    "WHERE id_historico = %s",
                    [registro.id_historico],
                )

    registro.refresh_from_db()
    assert registro.valor_novo == "RETIRADO"
    assert registro.campo_alterado == "status_atual"

    with pytest.raises(DatabaseError):
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM historico_alteracao WHERE id_historico = %s",
                    [registro.id_historico],
                )

    assert HistoricoAlteracao.objects.filter(id_historico=registro.id_historico).exists()


@pytest.mark.django_db
def test_admin_ve_botao_consultar_historico_ao_lado_de_registros_pendentes(client, dados_historico):
    # RN03, RN14 - o botão da tela Início é exclusivo do ADMIN_SADI
    client.force_login(dados_historico["admin"])
    conteudo = client.get(reverse("inicio")).content.decode()
    assert 'id="botao-consultar-historico"' in conteudo
    assert 'id="botao-registros-pendentes"' in conteudo
    assert conteudo.index('id="botao-registros-pendentes"') < conteudo.index(
        'id="botao-consultar-historico"'
    )
    assert _url_geral() in conteudo


@pytest.mark.django_db
def test_comunidade_nao_ve_botao_consultar_historico_na_inicio(client, dados_historico):
    # RN03, RN14 - a comunidade não vê a ação de histórico na tela Início
    client.force_login(dados_historico["comunidade"])
    conteudo = client.get(reverse("inicio")).content.decode()
    assert 'id="botao-consultar-historico"' not in conteudo
    assert "Consultar histórico" not in conteudo


@pytest.mark.django_db
def test_tela_geral_exige_login(client, dados_historico):
    # RN01, RN03 - a tela geral pede login antes de mostrar qualquer histórico
    resp = client.get(_url_geral(), follow=True)
    conteudo = resp.content.decode()
    assert resp.redirect_chain[0][0] == reverse("login")
    assert "Entre no sistema para continuar." in conteudo
    assert 'id="lista-historico-geral"' not in conteudo


@pytest.mark.django_db
def test_comunidade_e_bloqueada_na_tela_geral_mesmo_forcando_endereco(client, dados_historico):
    # RN03, RN14 - o bloqueio da tela geral acontece no servidor
    client.force_login(dados_historico["comunidade"])
    resp = client.get(_url_geral(), follow=True)
    conteudo = resp.content.decode()
    assert resp.redirect_chain[0][0] == reverse("inicio")
    assert "Você não tem permissão para acessar esta tela." in conteudo
    assert 'id="lista-historico-geral"' not in conteudo
    assert "Carregador USB-C" not in conteudo


@pytest.mark.django_db
def test_admin_ve_lista_geral_em_ordem_e_em_qualquer_situacao(client, dados_historico):
    # RN14, RN16 - itens RECUSADO e RETIRADO aparecem pela última modificação
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_geral())
    conteudo = resp.content.decode()
    assert [item["descricao"] for item in resp.context["itens"]] == [
        "Fone de ouvido recusado",
        "Garrafa térmica azul",
        "Carregador USB-C",
    ]
    for descricao in ("Fone de ouvido recusado", "Garrafa térmica azul", "Carregador USB-C"):
        assert descricao in conteudo
    assert "RECUSADO" in conteudo
    assert "RETIRADO" in conteudo
    assert "Caderno sem histórico" not in conteudo
    assert _url_item(dados_historico["retirado"]) in conteudo


@pytest.mark.django_db
def test_pesquisa_na_tela_geral_filtra_por_descricao(client, dados_historico):
    # RN14, RN18 - a pesquisa filtra os itens pelo nome/descrição do objeto
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_geral(), {"q": "carregador"})
    conteudo = resp.content.decode()
    assert [item["descricao"] for item in resp.context["itens"]] == ["Carregador USB-C"]
    assert "Garrafa térmica azul" not in conteudo
    assert 'value="carregador"' in conteudo


@pytest.mark.django_db
def test_tela_geral_e_somente_leitura(client, dados_historico):
    # RN14, RN16 - a tela geral não oferece editar, apagar ou salvar dados
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_geral()).content.decode()
    assert 'id="lista-historico-geral"' in conteudo
    for acao in ("Editar", "Excluir", "Apagar", "Salvar"):
        assert acao not in conteudo
    assert 'method="post"' not in conteudo
    assert 'method="get"' in conteudo


@pytest.mark.django_db
def test_lista_geral_passa_origem_historico_no_link_de_cada_item(client, dados_historico):
    # RN14, RN18 - o link da lista identifica a origem para o botão Voltar
    client.force_login(dados_historico["admin"])
    conteudo = client.get(_url_geral()).content.decode()
    for chave in ("retirado", "disponivel", "recusado"):
        assert f"{_url_item(dados_historico[chave])}?origem=historico" in conteudo


@pytest.mark.django_db
def test_voltar_com_origem_historico_retorna_para_a_lista_geral(client, dados_historico):
    # RN14, RN18 - o destino vem do servidor, não do valor bruto da URL
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_item(dados_historico["retirado"]), {"origem": "historico"})
    conteudo = resp.content.decode()
    url_detalhe = reverse("detalhe_item", args=[dados_historico["retirado"].id_objeto])
    assert resp.context["voltar_url"] == _url_geral()
    assert 'id="botao-voltar-historico"' in conteudo
    assert f'href="{_url_geral()}"' in conteudo
    assert f'href="{url_detalhe}"' not in conteudo


@pytest.mark.django_db
def test_voltar_sem_origem_retorna_para_o_detalhe_do_item(client, dados_historico):
    # RN14, RN18 - sem o marcador, o histórico volta ao detalhe do item
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_item(dados_historico["retirado"]))
    conteudo = resp.content.decode()
    url_detalhe = reverse("detalhe_item", args=[dados_historico["retirado"].id_objeto])
    assert resp.context["voltar_url"] == url_detalhe
    assert f'href="{url_detalhe}"' in conteudo
    assert f'href="{_url_geral()}"' not in conteudo


@pytest.mark.django_db
@pytest.mark.parametrize(
    "origem", ["https://example.com", "//example.com", "historico/../inicio", "GERAL"]
)
def test_origem_invalida_nao_gera_open_redirect(client, dados_historico, origem):
    # RN14, RN18 - valor estranho cai no destino seguro do detalhe do item
    client.force_login(dados_historico["admin"])
    resp = client.get(_url_item(dados_historico["retirado"]), {"origem": origem})
    conteudo = resp.content.decode()
    url_detalhe = reverse("detalhe_item", args=[dados_historico["retirado"].id_objeto])
    assert resp.context["voltar_url"] == url_detalhe
    assert f'href="{url_detalhe}"' in conteudo
    assert "example.com" not in conteudo
