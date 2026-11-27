import base64
from io import BytesIO

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from src.domain.registro_objeto import LIMITE_NOME_OBJETO
from src.infrastructure.armazenamento import PREFIXO_DATA_URI, converter_para_data_uri
from src.infrastructure.models import HistoricoAlteracao, Local, Midia, Objeto


@pytest.fixture
def local_registro(db):
    return Local.objects.create(nome="Sala 12")


@pytest.fixture
def media_root(tmp_path, settings):
    destino = tmp_path / "media"
    destino.mkdir()
    settings.MEDIA_ROOT = destino
    return destino


def foto_upload(nome="estojo.jpg"):
    imagem = BytesIO()
    Image.new("RGB", (8, 8), "black").save(imagem, format="JPEG")
    return SimpleUploadedFile(nome, imagem.getvalue(), content_type="image/jpeg")


def foto_data_uri(cor="purple"):
    # RN04 - o seed usa o mesmo formato gravado no cadastro
    return converter_para_data_uri(Image.new("RGB", (8, 8), cor))


def dados_registro(local):
    return {
        "descricao": "Estojo preto com canetas",
        "data_encontrado": "2026-10-08",
        "id_local": str(local.id_local),
        "foto": foto_upload(),
    }


def mensagens(resposta):
    return [mensagem.message for mensagem in get_messages(resposta.wsgi_request)]


def criar_pendente(local, usuario, descricao, observacoes=""):
    objeto = Objeto.objects.create(
        descricao=descricao,
        observacoes=observacoes,
        data_encontrado="2026-10-08",
        status_atual="PENDENTE_CONFIRMACAO",
        local=local,
        usuario_cadastro=usuario,
        criado_em="2026-10-08T00:00:00Z",
    )
    Midia.objects.create(
        objeto=objeto,
        tipo_midia="FOTO",
        caminho_arquivo=foto_data_uri(),
        data_envio="2026-10-08T00:00:00Z",
    )
    return objeto


@pytest.mark.django_db
def test_telas_de_registro_exigem_login(client):
    # RN01 - ver docs/01-escopo-e-regras.md
    for url in (reverse("registrar_objeto"), reverse("registros_pendentes")):
        resposta = client.get(url, follow=True)
        assert resposta.redirect_chain[0][0] == reverse("login")

    for url in (
        reverse("confirmar_registro", args=[1]),
        reverse("recusar_registro", args=[1]),
    ):
        resposta = client.post(url, follow=True)
        assert resposta.redirect_chain[0][0] == reverse("login")


@pytest.mark.django_db
@pytest.mark.parametrize("perfil", ["usuario_comunidade", "usuario_admin"])
def test_formulario_oferece_locais_cadastrados(client, request, perfil, local_registro):
    # RN04 - ver docs/01-escopo-e-regras.md
    outro_local = Local.objects.create(nome="Pátio Central")
    client.force_login(request.getfixturevalue(perfil))
    conteudo = client.get(reverse("registrar_objeto")).content.decode()
    assert "Novo registro" in conteudo
    assert f'value="{local_registro.id_local}"' in conteudo
    assert f'value="{outro_local.id_local}"' in conteudo
    assert "Sala 12" in conteudo
    assert "Pátio Central" in conteudo
    assert 'id="foto"' in conteudo
    assert "Nome do Objeto" in conteudo
    assert 'maxlength="150"' in conteudo
    assert "Até 150 caracteres." in conteudo
    assert "Registrar objeto" in conteudo


@pytest.mark.django_db
@pytest.mark.parametrize("fixture_perfil", ["usuario_comunidade", "usuario_admin"])
def test_formulario_de_registro_mostra_descricao_para_ambos_os_perfis(
    client, request, fixture_perfil, local_registro
):
    # RN04, RN17 - ambos os perfis preenchem; a leitura posterior é restrita ao SADI
    client.force_login(request.getfixturevalue(fixture_perfil))
    conteudo = client.get(reverse("registrar_objeto")).content.decode()
    assert 'id="observacoes"' in conteudo
    assert '<label for="observacoes" class="form-label">Descrição</label>' in conteudo
    assert "Detalhes opcionais visíveis apenas para o SADI." in conteudo


@pytest.mark.django_db
def test_comunidade_registra_pendente_com_foto(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    resposta = client.post(reverse("registrar_objeto"), dados_registro(local_registro))

    assert resposta.status_code == 302
    assert resposta.url == reverse("inicio")
    assert "Objeto enviado. Ele aparecerá na lista depois da confirmação do SADI." in mensagens(resposta)

    objeto = Objeto.objects.get(descricao="Estojo preto com canetas")
    assert objeto.status_atual == "PENDENTE_CONFIRMACAO"
    assert objeto.data_encontrado == "2026-10-08"
    assert objeto.local_id == local_registro.id_local
    assert objeto.usuario_cadastro_id == usuario_comunidade.id_usuario
    assert objeto.usuario_validador_id is None

    midia = Midia.objects.get(objeto=objeto)
    assert midia.tipo_midia == "FOTO"
    assert midia.caminho_arquivo.startswith(PREFIXO_DATA_URI)
    with Image.open(BytesIO(base64.b64decode(midia.caminho_arquivo.split(",", 1)[1]))) as imagem:
        assert imagem.format == "JPEG"
    assert not (media_root / "objetos").exists()


@pytest.mark.django_db
def test_admin_registra_disponivel_com_validador(
    client, usuario_admin, local_registro, media_root
):
    # RN03, RN05, RN10 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_admin)
    resposta = client.post(reverse("registrar_objeto"), dados_registro(local_registro))

    assert resposta.status_code == 302
    objeto = Objeto.objects.get(descricao="Estojo preto com canetas")
    assert objeto.status_atual == "DISPONIVEL"
    assert objeto.usuario_validador_id == usuario_admin.id_usuario
    assert Midia.objects.filter(objeto=objeto, tipo_midia="FOTO").exists()


@pytest.mark.django_db
@pytest.mark.parametrize("fixture_perfil", ["usuario_admin", "usuario_comunidade"])
def test_perfis_registram_descricao_detalhada(
    client, request, fixture_perfil, local_registro, media_root
):
    # RN04, RN17 - ambos os perfis gravam a descrição detalhada no cadastro
    client.force_login(request.getfixturevalue(fixture_perfil))
    dados = dados_registro(local_registro)
    dados["observacoes"] = "Estojo com canetas azuis e vermelhas."
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert resposta.status_code == 302
    objeto = Objeto.objects.get(descricao="Estojo preto com canetas")
    assert objeto.observacoes == "Estojo com canetas azuis e vermelhas."


@pytest.mark.django_db
def test_comunidade_nao_ve_descricao_que_preenceu_no_cadastro(
    client, usuario_comunidade, local_registro, media_root
):
    # RN08, RN17 - a comunidade preenche, mas não vê a descrição depois do cadastro
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados["observacoes"] = "Detalhe preenchido pela comunidade."
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert resposta.status_code == 302
    objeto = Objeto.objects.get(descricao="Estojo preto com canetas")
    assert objeto.observacoes == "Detalhe preenchido pela comunidade."
    objeto.status_atual = "DISPONIVEL"
    objeto.save(update_fields=["status_atual"])

    detalhe = client.get(reverse("detalhe_item", args=[objeto.id_objeto])).content.decode()
    assert "Descrição" not in detalhe
    assert "Detalhe preenchido pela comunidade." not in detalhe
    consulta = client.get(reverse("consulta_itens")).content.decode()
    assert "Descrição" not in consulta
    assert "Detalhe preenchido pela comunidade." not in consulta


@pytest.mark.django_db
@pytest.mark.parametrize("campo", ["descricao", "data_encontrado", "id_local"])
def test_campos_obrigatorios_bloqueiam_salvamento(
    client, usuario_comunidade, local_registro, media_root, campo
):
    # RN04, RN10 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados[campo] = ""
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert resposta.status_code == 200
    assert "Preencha a descrição, o local e a data." in resposta.content.decode()
    assert not Objeto.objects.exists()
    assert not Midia.objects.exists()


@pytest.mark.django_db
def test_nome_objeto_no_limite_e_aceito(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    nome = "N" * LIMITE_NOME_OBJETO
    dados["descricao"] = nome

    resposta = client.post(reverse("registrar_objeto"), dados)

    assert resposta.status_code == 302
    assert Objeto.objects.filter(descricao=nome).exists()


@pytest.mark.django_db
def test_nome_objeto_acima_do_limite_bloqueia_salvamento(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados["descricao"] = "N" * (LIMITE_NOME_OBJETO + 1)

    resposta = client.post(reverse("registrar_objeto"), dados)

    assert resposta.status_code == 200
    assert "O nome do objeto deve ter no máximo 150 caracteres." in resposta.content.decode()
    assert not Objeto.objects.exists()
    assert not Midia.objects.exists()


@pytest.mark.django_db
def test_local_inexistente_bloqueia_salvamento(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados["id_local"] = "9999"
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert "Preencha a descrição, o local e a data." in resposta.content.decode()
    assert not Objeto.objects.exists()


@pytest.mark.django_db
def test_registro_sem_foto_e_bloqueado(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados.pop("foto")
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert "Adicione uma foto do objeto." in resposta.content.decode()
    assert not Objeto.objects.exists()


@pytest.mark.django_db
def test_arquivo_que_nao_e_imagem_e_bloqueado(
    client, usuario_comunidade, local_registro, media_root
):
    # RN04 - ver docs/01-escopo-e-regras.md
    client.force_login(usuario_comunidade)
    dados = dados_registro(local_registro)
    dados["foto"] = SimpleUploadedFile("falso.jpg", b"nao sou uma imagem", content_type="image/jpeg")
    resposta = client.post(reverse("registrar_objeto"), dados)

    assert "Adicione uma foto do objeto." in resposta.content.decode()
    assert not Objeto.objects.exists()


@pytest.mark.django_db
def test_comunidade_nao_acessa_registros_pendentes_nem_confirma(
    client, usuario_comunidade, local_registro
):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    objeto = criar_pendente(local_registro, usuario_comunidade, "Mochila pendente")
    client.force_login(usuario_comunidade)

    resposta = client.get(reverse("registros_pendentes"), follow=True)
    assert "Você não tem permissão para acessar esta tela." in resposta.content.decode()
    assert resposta.redirect_chain[0][0] == reverse("inicio")

    client.post(reverse("confirmar_registro", args=[objeto.id_objeto]))
    objeto.refresh_from_db()
    assert objeto.status_atual == "PENDENTE_CONFIRMACAO"
    assert not HistoricoAlteracao.objects.exists()


@pytest.mark.django_db
def test_admin_ve_apenas_registros_pendentes(client, usuario_admin, usuario_comunidade, local_registro):
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    pendente = criar_pendente(
        local_registro,
        usuario_comunidade,
        "Mochila pendente",
        observacoes="Mochila preta com alça rasgada.",
    )
    Objeto.objects.create(
        descricao="Item já disponível",
        data_encontrado="2026-10-08",
        status_atual="DISPONIVEL",
        local=local_registro,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-08T00:00:00Z",
    )
    client.force_login(usuario_admin)
    conteudo = client.get(reverse("registros_pendentes")).content.decode()

    assert "Registros pendentes" in conteudo
    assert "Mochila pendente" in conteudo
    assert "Descrição: Mochila preta com alça rasgada." in conteudo
    assert "Sala 12" in conteudo
    assert "2026-10-08" in conteudo
    assert pendente.midias.get().caminho_arquivo in conteudo
    assert "Item já disponível" not in conteudo
    assert f'href="{reverse("detalhe_item", args=[pendente.id_objeto])}"' in conteudo
    assert "Confirmar registro" in conteudo
    assert "Recusar registro" in conteudo


@pytest.mark.django_db
def test_admin_confirma_registro_e_grava_historico(
    client, usuario_admin, usuario_comunidade, local_registro
):
    # RN03, RN05, RN10, RN16 - ver docs/01-escopo-e-regras.md
    objeto = criar_pendente(local_registro, usuario_comunidade, "Mochila pendente")
    client.force_login(usuario_admin)

    resposta = client.post(reverse("confirmar_registro", args=[objeto.id_objeto]))
    assert resposta.status_code == 302
    assert resposta.url == reverse("registros_pendentes")
    assert "Registro confirmado. O item está disponível." in mensagens(resposta)

    objeto.refresh_from_db()
    assert objeto.status_atual == "DISPONIVEL"
    assert objeto.usuario_validador_id == usuario_admin.id_usuario

    alteracoes = HistoricoAlteracao.objects.filter(objeto=objeto).order_by("id_historico")
    assert [alteracao.campo_alterado for alteracao in alteracoes] == [
        "status_atual",
        "id_usuario_validador",
    ]
    assert alteracoes[0].valor_anterior == "PENDENTE_CONFIRMACAO"
    assert alteracoes[0].valor_novo == "DISPONIVEL"
    assert all(alteracao.usuario_id == usuario_admin.id_usuario for alteracao in alteracoes)
    assert all(alteracao.data_hora for alteracao in alteracoes)

    client.post(reverse("confirmar_registro", args=[objeto.id_objeto]))
    assert HistoricoAlteracao.objects.filter(objeto=objeto).count() == 2


@pytest.mark.django_db
@pytest.mark.parametrize(
    "fixture_perfil, mostra_pendentes",
    [("usuario_comunidade", False), ("usuario_admin", True)],
)
def test_botoes_da_tela_inicial_por_perfil(
    client, request, fixture_perfil, mostra_pendentes
):
    # RN02, RN03 - ver docs/01-escopo-e-regras.md
    client.force_login(request.getfixturevalue(fixture_perfil))
    conteudo = client.get(reverse("inicio")).content.decode()
    assert "Registrar objeto" in conteudo
    assert f'href="{reverse("registrar_objeto")}"' in conteudo
    assert ('Registros pendentes' in conteudo) is mostra_pendentes
