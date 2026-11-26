import pytest
from django.contrib.messages import get_messages
from django.urls import reverse

from src.infrastructure.models import (
    HistoricoAlteracao,
    Objeto,
    Retirada,
    SolicitacaoRetirada,
)


def mensagens(resposta):
    return [mensagem.message for mensagem in get_messages(resposta.wsgi_request)]


def url_formulario(objeto):
    return reverse("formulario_devolucao", args=[objeto.id_objeto])


def url_confirmar(objeto):
    return reverse("confirmar_devolucao", args=[objeto.id_objeto])


def url_concluida(objeto):
    return reverse("devolucao_concluida", args=[objeto.id_objeto])


def sem_registros(objeto):
    return (
        not SolicitacaoRetirada.objects.filter(objeto=objeto).exists()
        and not Retirada.objects.filter(objeto=objeto).exists()
        and not HistoricoAlteracao.objects.filter(objeto=objeto).exists()
    )


@pytest.mark.django_db
def test_rotas_de_devolucao_exigem_login(client, objeto_devolucao):
    # RN01 - ver docs/01-escopo-e-regras.md
    for url in (
        url_formulario(objeto_devolucao),
        url_confirmar(objeto_devolucao),
        url_concluida(objeto_devolucao),
    ):
        resposta = client.get(url, follow=True)
        assert resposta.redirect_chain[0][0] == reverse("login")

    resposta = client.post(url_confirmar(objeto_devolucao), follow=True)
    assert resposta.redirect_chain[0][0] == reverse("login")
    assert sem_registros(objeto_devolucao)


@pytest.mark.django_db
def test_comunidade_e_bloqueada_no_servidor(client, usuario_comunidade, objeto_devolucao):
    # RN01, RN03 - bloqueio na rota, não apenas no botão escondido
    client.force_login(usuario_comunidade)

    resposta = client.get(url_formulario(objeto_devolucao), follow=True)
    assert "Você não tem permissão para acessar esta tela." in resposta.content.decode()

    resposta = client.post(
        url_confirmar(objeto_devolucao), {"matricula": "2025101001"}, follow=True
    )
    assert "Você não tem permissão para acessar esta tela." in resposta.content.decode()

    conteudo = client.get(reverse("detalhe_item", args=[objeto_devolucao.id_objeto])).content.decode()
    assert "Registrar devolução" not in conteudo
    assert sem_registros(objeto_devolucao)
    objeto_devolucao.refresh_from_db()
    assert objeto_devolucao.status_atual == "DISPONIVEL"


@pytest.mark.django_db
def test_admin_ve_botao_apenas_em_itens_disponivel_e_solicitado(
    client, usuario_admin, objeto_devolucao
):
    # RN03, RN08, RN11 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    url_detalhe = reverse("detalhe_item", args=[objeto_devolucao.id_objeto])

    conteudo = client.get(url_detalhe).content.decode()
    assert "Registrar devolução" in conteudo

    objeto_devolucao.status_atual = "SOLICITADO"
    objeto_devolucao.save(update_fields=["status_atual"])
    assert "Registrar devolução" in client.get(url_detalhe).content.decode()

    objeto_devolucao.status_atual = "RETIRADO"
    objeto_devolucao.save(update_fields=["status_atual"])
    assert "Registrar devolução" not in client.get(url_detalhe).content.decode()

    objeto_devolucao.status_atual = "PENDENTE_CONFIRMACAO"
    objeto_devolucao.save(update_fields=["status_atual"])
    assert "Registrar devolução" not in client.get(url_detalhe, follow=True).content.decode()


@pytest.mark.django_db
def test_telas_de_devolucao_separam_nome_e_descricao(client, usuario_admin, objeto_devolucao):
    # RN08, RN17 - o SADI vê o nome do objeto e as observações detalhadas
    objeto_devolucao.observacoes = "Garrafa com tampa azul e etiqueta da biblioteca."
    objeto_devolucao.save(update_fields=["observacoes"])
    client.force_login(usuario_admin)

    formulario = client.get(url_formulario(objeto_devolucao)).content.decode()
    assert "Nome do Objeto:" in formulario
    assert "Garrafa térmica azul" in formulario
    assert "Descrição:" in formulario
    assert "Garrafa com tampa azul e etiqueta da biblioteca." in formulario

    client.post(url_formulario(objeto_devolucao), {"matricula": "2025101001"})
    confirmacao = client.get(url_confirmar(objeto_devolucao)).content.decode()
    assert "Nome do Objeto:" in confirmacao
    assert "Descrição:" in confirmacao
    assert "Garrafa com tampa azul e etiqueta da biblioteca." in confirmacao


@pytest.mark.django_db
def test_devolucao_grava_solicitacao_retirada_objeto_e_historico(
    client, usuario_admin, objeto_devolucao
):
    # RN03, RN11, RN12, RN16 - tudo na mesma operação
    client.force_login(usuario_admin)

    formulario = client.get(url_formulario(objeto_devolucao)).content.decode()
    assert "Registrar devolução" in formulario
    assert "Matrícula da pessoa responsável pela retirada" in formulario
    assert (
        "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho."
        in formulario
    )

    resposta = client.post(url_formulario(objeto_devolucao), {"matricula": "2025101001"})
    assert resposta.status_code == 302
    assert resposta.url == url_confirmar(objeto_devolucao)

    confirmacao = client.get(url_confirmar(objeto_devolucao)).content.decode()
    assert "Confirmar devolução" in confirmacao
    assert "2025101001" in confirmacao
    assert "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho." in confirmacao

    resposta = client.post(url_confirmar(objeto_devolucao))
    assert resposta.status_code == 302
    assert resposta.url == url_concluida(objeto_devolucao)
    assert "Devolução registrada com sucesso." in mensagens(resposta)

    concluida = client.get(resposta.url).content.decode()
    assert "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho." in concluida
    assert "Devolução registrada com sucesso." in concluida

    solicitacao = SolicitacaoRetirada.objects.get(objeto=objeto_devolucao)
    assert solicitacao.status_solicitacao == "CONCLUIDA"
    assert solicitacao.usuario_solicitando.matricula == "2025101001"
    assert solicitacao.usuario_analista_id == usuario_admin.id_usuario
    assert solicitacao.data_solicitacao

    retirada = Retirada.objects.get(solicitacao=solicitacao)
    assert retirada.objeto_id == objeto_devolucao.id_objeto
    assert retirada.matricula_retirante == "2025101001"
    assert retirada.usuario_sadi_id == usuario_admin.id_usuario
    assert retirada.data_hora_retirada == solicitacao.data_solicitacao

    objeto_devolucao.refresh_from_db()
    assert objeto_devolucao.status_atual == "RETIRADO"

    alteracoes = HistoricoAlteracao.objects.filter(objeto=objeto_devolucao).order_by("id_historico")
    assert [alteracao.campo_alterado for alteracao in alteracoes] == [
        "status_atual",
        "matricula_retirante",
        "id_usuario_sadi",
    ]
    assert alteracoes[0].valor_anterior == "DISPONIVEL"
    assert alteracoes[0].valor_novo == "RETIRADO"
    assert alteracoes[1].valor_novo == "2025101001"
    assert all(alteracao.usuario_id == usuario_admin.id_usuario for alteracao in alteracoes)
    assert all(alteracao.data_hora for alteracao in alteracoes)
    assert all(alteracao.id_retirada == retirada.id_retirada for alteracao in alteracoes)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "situacao, matricula, mensagem",
    [
        ("DISPONIVEL", "", "Informe a matrícula da pessoa responsável pela retirada."),
        ("DISPONIVEL", "0000000", "Matrícula não encontrada."),
        ("RETIRADO", "2025101001", "Este item já foi retirado."),
        (
            "PENDENTE_CONFIRMACAO",
            "2025101001",
            "Este item ainda não foi confirmado pelo SADI.",
        ),
    ],
)
def test_validacoes_bloqueiam_devolucao(
    client, usuario_admin, objeto_devolucao, situacao, matricula, mensagem
):
    # RN05, RN09, RN11 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    objeto_devolucao.status_atual = situacao
    objeto_devolucao.save(update_fields=["status_atual"])

    resposta = client.post(url_formulario(objeto_devolucao), {"matricula": matricula})

    assert resposta.status_code == 200
    assert mensagem in resposta.content.decode()
    assert sem_registros(objeto_devolucao)
    objeto_devolucao.refresh_from_db()
    assert objeto_devolucao.status_atual == situacao


@pytest.mark.django_db
def test_confirmacao_e_exigida_antes_de_salvar(client, usuario_admin, objeto_devolucao):
    # RN03, RN12 - não há gravação sem a confirmação da tela
    client.force_login(usuario_admin)

    resposta = client.post(url_confirmar(objeto_devolucao))
    assert resposta.status_code == 302
    assert resposta.url == url_formulario(objeto_devolucao)
    assert sem_registros(objeto_devolucao)


@pytest.mark.django_db
def test_transacao_desfaz_tudo_se_historico_falha(
    client, usuario_admin, objeto_devolucao, monkeypatch
):
    # RN11, RN16 - se qualquer parte falhar, nada é gravado
    client.force_login(usuario_admin)
    client.post(url_formulario(objeto_devolucao), {"matricula": "2025101001"})

    def falha_na_auditoria(**kwargs):
        raise RuntimeError("falha ao gravar histórico")

    monkeypatch.setattr(HistoricoAlteracao.objects, "create", falha_na_auditoria)

    with pytest.raises(RuntimeError):
        client.post(url_confirmar(objeto_devolucao))

    assert sem_registros(objeto_devolucao)
    objeto = Objeto.objects.get(id_objeto=objeto_devolucao.id_objeto)
    assert objeto.status_atual == "DISPONIVEL"
