import base64
from datetime import datetime
from io import BytesIO

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from src.domain.registro_objeto import LIMITE_NOME_OBJETO
from src.infrastructure.armazenamento import PREFIXO_DATA_URI, converter_para_data_uri
from src.infrastructure.models import (
    HistoricoAlteracao,
    Local,
    Midia,
    Objeto,
    Retirada,
    SolicitacaoRetirada,
)

CAMINHO_ANTERIOR = converter_para_data_uri(Image.new("RGB", (10, 10), "yellow"))


@pytest.fixture
def local_patio(db):
    return Local.objects.create(nome="Pátio Central")


@pytest.fixture
def media_root(tmp_path, settings):
    destino = tmp_path / "media"
    destino.mkdir()
    settings.MEDIA_ROOT = destino
    return destino


@pytest.fixture
def objeto_edicao(db, usuario_comunidade, usuario_admin, local_biblioteca, media_root):
    objeto = Objeto.objects.create(
        descricao="Garrafa azul",
        data_encontrado="2026-10-05",
        observacoes="",
        status_atual="DISPONIVEL",
        local=local_biblioteca,
        usuario_cadastro=usuario_comunidade,
        usuario_validador=usuario_admin,
        criado_em="2026-10-05T00:00:00Z",
    )
    Midia.objects.create(
        objeto=objeto,
        tipo_midia="FOTO",
        caminho_arquivo=CAMINHO_ANTERIOR,
        data_envio="2026-10-05T00:00:00Z",
    )
    return objeto


def mensagens(resposta):
    return [mensagem.message for mensagem in get_messages(resposta.wsgi_request)]


def historicos(objeto):
    return list(HistoricoAlteracao.objects.filter(objeto=objeto).order_by("id_historico"))


def dados_edicao(**alteracoes):
    dados = {
        "descricao": "Garrafa azul",
        "data_encontrado": "2026-10-05",
        "observacoes": "",
    }
    dados.update(alteracoes)
    return dados


def foto_upload(nome="garrafa-nova.jpg"):
    imagem = BytesIO()
    Image.new("RGB", (10, 10), "green").save(imagem, format="JPEG")
    return SimpleUploadedFile(nome, imagem.getvalue(), content_type="image/jpeg")


def estado_preservado(objeto):
    objeto.refresh_from_db()
    return (
        objeto.status_atual,
        objeto.usuario_validador_id,
        objeto.usuario_cadastro_id,
        objeto.criado_em,
    )


@pytest.mark.django_db
def test_rota_de_edicao_exige_login_e_admin(client, usuario_comunidade, objeto_edicao):
    # RN01, RN03 - bloqueio no servidor, inclusive com endereço forçado
    url = reverse("editar_objeto", args=[objeto_edicao.id_objeto])

    anonimo = client.get(url, follow=True)
    assert anonimo.redirect_chain[0][0] == reverse("login")
    assert "Entre no sistema para continuar." in mensagens(anonimo)

    client.force_login(usuario_comunidade)
    negado = client.get(url, follow=True)
    assert negado.redirect_chain[0][0] == reverse("inicio")
    assert "Você não tem permissão para acessar esta tela." in mensagens(negado)

    client.post(url, dados_edicao(descricao="Alteração forçada"))
    objeto_edicao.refresh_from_db()
    assert objeto_edicao.descricao == "Garrafa azul"
    assert not historicos(objeto_edicao)


@pytest.mark.django_db
@pytest.mark.parametrize("fixture_perfil, mostra_botao", [("usuario_comunidade", False), ("usuario_admin", True)])
def test_botao_editar_aparece_somente_para_admin(client, request, fixture_perfil, mostra_botao, objeto_edicao):
    # RN03, RN15 - a ação de edição não aparece para a comunidade
    client.force_login(request.getfixturevalue(fixture_perfil))
    conteudo = client.get(reverse("detalhe_item", args=[objeto_edicao.id_objeto])).content.decode()
    assert ('id="botao-editar-objeto"' in conteudo) is mostra_botao
    assert ("Editar objeto" in conteudo) is mostra_botao


@pytest.mark.django_db
def test_formulario_abre_com_dados_atuais_e_sem_campo_de_local(client, usuario_admin, objeto_edicao):
    # RN04, RN15, RN18 - mostra nome, descrição, data, foto e local somente leitura
    client.force_login(usuario_admin)
    conteudo = client.get(reverse("editar_objeto", args=[objeto_edicao.id_objeto])).content.decode()

    assert "Editar objeto" in conteudo
    assert 'id="foto-atual"' in conteudo
    assert CAMINHO_ANTERIOR in conteudo
    assert "Nome do Objeto" in conteudo
    assert 'maxlength="150"' in conteudo
    assert "Até 150 caracteres." in conteudo
    assert 'value="Garrafa azul"' in conteudo
    assert 'id="local-atual"' in conteudo
    assert "Biblioteca" in conteudo
    assert 'name="id_local"' not in conteudo
    assert 'id="id_local"' not in conteudo
    assert 'value="2026-10-05"' in conteudo
    assert "05/10/2026" in conteudo
    assert "Descrição" in conteudo
    assert 'id="observacoes"' in conteudo
    assert "Observações" not in conteudo
    assert 'id="botao-salvar-alteracoes"' in conteudo
    assert "Salvar alterações" in conteudo
    assert "status_atual" not in conteudo
    assert 'name="situacao"' not in conteudo


@pytest.mark.django_db
def test_admin_altera_nome_do_objeto_e_preserva_local_com_historico(
    client, usuario_admin, objeto_edicao, local_patio
):
    # RN03, RN04, RN15, RN16 - local enviado à força é ignorado; só o nome é auditado
    antes = estado_preservado(objeto_edicao)
    local_anterior_id = objeto_edicao.local_id
    caminho_midia = Midia.objects.get(objeto=objeto_edicao).caminho_arquivo
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(
            descricao="Garrafa térmica azul", id_local=str(local_patio.id_local)
        ),
    )

    assert resposta.status_code == 302
    assert resposta.url == reverse("detalhe_item", args=[objeto_edicao.id_objeto])
    assert "Objeto atualizado com sucesso." in mensagens(resposta)
    objeto_edicao.refresh_from_db()
    assert objeto_edicao.descricao == "Garrafa térmica azul"
    assert objeto_edicao.local_id == local_anterior_id
    assert objeto_edicao.local_id != local_patio.id_local
    assert estado_preservado(objeto_edicao) == antes
    assert Midia.objects.get(objeto=objeto_edicao).caminho_arquivo == caminho_midia

    registros = historicos(objeto_edicao)
    assert [(r.campo_alterado, r.valor_anterior, r.valor_novo) for r in registros] == [
        ("descricao", "Garrafa azul", "Garrafa térmica azul"),
    ]
    assert registros[0].valor_anterior == "Garrafa azul"
    assert all(
        r.usuario_id == usuario_admin.id_usuario
        and r.objeto_id == objeto_edicao.id_objeto
        and datetime.fromisoformat(r.data_hora)
        for r in registros
    )


@pytest.mark.django_db
def test_salvar_sem_alteracao_nao_cria_historico(client, usuario_admin, objeto_edicao):
    # RN16 - nenhuma linha nova quando os valores enviados são os atuais
    antes = estado_preservado(objeto_edicao)
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(),
    )

    assert "Objeto atualizado com sucesso." in mensagens(resposta)
    assert not historicos(objeto_edicao)
    assert estado_preservado(objeto_edicao) == antes


@pytest.mark.django_db
@pytest.mark.parametrize("alteracoes", [{"descricao": ""}, {"data_encontrado": ""}])
def test_campos_obrigatorios_bloqueiam_edicao(client, usuario_admin, objeto_edicao, alteracoes):
    # RN04, RN15, RN18 - mensagem exata e nenhuma alteração gravada
    antes = estado_preservado(objeto_edicao)
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(**alteracoes),
    )

    assert resposta.status_code == 200
    assert "Preencha o nome do objeto e a data." in mensagens(resposta)
    assert "Preencha o nome do objeto e a data." in resposta.content.decode()
    objeto_edicao.refresh_from_db()
    assert objeto_edicao.descricao == "Garrafa azul"
    assert not historicos(objeto_edicao)
    assert estado_preservado(objeto_edicao) == antes


@pytest.mark.django_db
def test_nome_objeto_acima_do_limite_bloqueia_edicao(client, usuario_admin, objeto_edicao):
    # RN04, RN16 - o limite do cadastro também vale na edição, sem gravar histórico
    antes = estado_preservado(objeto_edicao)
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(descricao="N" * (LIMITE_NOME_OBJETO + 1)),
    )

    assert resposta.status_code == 200
    assert "O nome do objeto deve ter no máximo 150 caracteres." in mensagens(resposta)
    objeto_edicao.refresh_from_db()
    assert objeto_edicao.descricao == "Garrafa azul"
    assert not historicos(objeto_edicao)
    assert estado_preservado(objeto_edicao) == antes


@pytest.mark.django_db
def test_observacoes_opcionais_sao_auditadas(client, usuario_admin, objeto_edicao):
    # RN15, RN16 - complementar observações gera uma linha com valor anterior vazio
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(observacoes="Encontrada ao lado da biblioteca"),
    )

    assert "Objeto atualizado com sucesso." in mensagens(resposta)
    objeto_edicao.refresh_from_db()
    assert objeto_edicao.observacoes == "Encontrada ao lado da biblioteca"
    registro = historicos(objeto_edicao)[0]
    assert (registro.campo_alterado, registro.valor_anterior, registro.valor_novo) == (
        "observacoes",
        "",
        "Encontrada ao lado da biblioteca",
    )


@pytest.mark.django_db
def test_nova_foto_substitui_atual_e_fica_registrada(client, usuario_admin, objeto_edicao, media_root):
    # RN04, RN15, RN16 - nova imagem válida atualiza a mídia e o histórico
    antes = estado_preservado(objeto_edicao)
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        {**dados_edicao(), "foto": foto_upload()},
    )

    assert "Objeto atualizado com sucesso." in mensagens(resposta)
    midia = Midia.objects.get(objeto=objeto_edicao)
    assert midia.caminho_arquivo != CAMINHO_ANTERIOR
    assert midia.caminho_arquivo.startswith(PREFIXO_DATA_URI)
    with Image.open(BytesIO(base64.b64decode(midia.caminho_arquivo.split(",", 1)[1]))) as imagem:
        assert imagem.format == "JPEG"
    assert not (media_root / "objetos").exists()
    assert estado_preservado(objeto_edicao) == antes
    registro = historicos(objeto_edicao)[0]
    assert (registro.campo_alterado, registro.valor_anterior, registro.valor_novo) == (
        "caminho_arquivo",
        CAMINHO_ANTERIOR,
        midia.caminho_arquivo,
    )


@pytest.mark.django_db
def test_falha_na_auditoria_desfaz_edicao(client, usuario_admin, objeto_edicao, local_patio, monkeypatch):
    # RN16 - se a auditoria falhar, o objeto permanece com os valores anteriores
    antes = estado_preservado(objeto_edicao)
    local_anterior_id = objeto_edicao.local_id
    caminho_midia = Midia.objects.get(objeto=objeto_edicao).caminho_arquivo
    client.force_login(usuario_admin)

    def falha_na_auditoria(**kwargs):
        raise RuntimeError("falha ao gravar histórico")

    monkeypatch.setattr(HistoricoAlteracao.objects, "create", falha_na_auditoria)
    with pytest.raises(RuntimeError):
        client.post(
            reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
            dados_edicao(descricao="Alteração que deve ser desfeita", id_local=str(local_patio.id_local)),
        )

    objeto_edicao.refresh_from_db()
    assert objeto_edicao.descricao == "Garrafa azul"
    assert objeto_edicao.local_id == local_anterior_id
    assert estado_preservado(objeto_edicao) == antes
    assert Midia.objects.get(objeto=objeto_edicao).caminho_arquivo == caminho_midia
    assert not historicos(objeto_edicao)


@pytest.mark.django_db
def test_edicao_de_item_retirado_preserva_retirada_e_historico_antigo(
    client, usuario_admin, usuario_comunidade, objeto_edicao
):
    # RN09, RN11, RN15, RN16 - editar não apaga retirada nem reescreve o ocorrido
    objeto_edicao.status_atual = "RETIRADO"
    objeto_edicao.save(update_fields=["status_atual"])
    solicitacao = SolicitacaoRetirada.objects.create(
        data_solicitacao="07/10/2026 14:30",
        status_solicitacao="CONCLUIDA",
        objeto=objeto_edicao,
        usuario_solicitando=usuario_comunidade,
        usuario_analista=usuario_admin,
    )
    retirada = Retirada.objects.create(
        data_hora_retirada="07/10/2026 14:30",
        solicitacao=solicitacao,
        objeto=objeto_edicao,
        matricula_retirante=usuario_comunidade.matricula,
        usuario_sadi=usuario_admin,
    )
    antigo = HistoricoAlteracao.objects.create(
        data_hora="06/10/2026 10:00",
        campo_alterado="descricao",
        valor_anterior="Garrafa",
        valor_novo="Garrafa azul",
        usuario=usuario_admin,
        objeto=objeto_edicao,
    )
    antes = estado_preservado(objeto_edicao)
    client.force_login(usuario_admin)

    resposta = client.post(
        reverse("editar_objeto", args=[objeto_edicao.id_objeto]),
        dados_edicao(descricao="Garrafa azul com tampa"),
    )

    assert "Objeto atualizado com sucesso." in mensagens(resposta)
    objeto_edicao.refresh_from_db()
    retirada.refresh_from_db()
    solicitacao.refresh_from_db()
    antigo.refresh_from_db()
    assert objeto_edicao.status_atual == "RETIRADO"
    assert estado_preservado(objeto_edicao) == antes
    assert retirada.objeto_id == objeto_edicao.id_objeto
    assert retirada.matricula_retirante == usuario_comunidade.matricula
    assert solicitacao.status_solicitacao == "CONCLUIDA"
    assert (antigo.valor_anterior, antigo.valor_novo) == ("Garrafa", "Garrafa azul")
    registros = historicos(objeto_edicao)
    assert len(registros) == 2
    assert (registros[1].campo_alterado, registros[1].valor_anterior) == ("descricao", "Garrafa azul")
