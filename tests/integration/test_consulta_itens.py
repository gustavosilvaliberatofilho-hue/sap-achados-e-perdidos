import pytest
from django.urls import reverse
from PIL import Image

from src.application.consulta_itens import buscar_itens, listar_itens, obter_detalhe_item
from src.infrastructure.armazenamento import PREFIXO_DATA_URI, converter_para_data_uri
from src.infrastructure.models import Local, Midia, Objeto, Usuario


def foto_data_uri(cor):
    # RN04, RN08 - a consulta recebe a imagem embutida pela mídia
    return converter_para_data_uri(Image.new("RGB", (8, 8), cor))


FOTO_GARRAFA = foto_data_uri("blue")
FOTO_CARREGADOR = foto_data_uri("black")


@pytest.fixture
def dados_consulta_perfis(db, perfis):
    comunidade = Usuario.objects.create_user(
        matricula="2025101001",
        email="c@ifma.edu.br",
        nome="Comunidade",
        senha="Senha@123",
        perfil=perfis["COMUNIDADE"],
    )
    admin = Usuario.objects.create_user(
        matricula="1987654",
        email="admin@ifma.edu.br",
        nome="Servidor SADI",
        senha="Senha@123",
        perfil=perfis["ADMIN_SADI"],
    )
    biblioteca = Local.objects.create(nome="Biblioteca")
    sala = Local.objects.create(nome="Sala 04")
    refeitorio = Local.objects.create(nome="Refeitório")
    portaria = Local.objects.create(nome="Portaria")

    def cria(descricao, data, status, local, foto, observacoes=""):
        obj = Objeto.objects.create(
            descricao=descricao,
            data_encontrado=data,
            status_atual=status,
            local=local,
            observacoes=observacoes,
            usuario_cadastro=comunidade,
            criado_em=f"{data}T00:00:00Z",
        )
        Midia.objects.create(objeto=obj, tipo_midia="FOTO", caminho_arquivo=foto, data_envio=f"{data}T00:00:00Z")
        return obj

    cria(
        "Garrafa térmica azul",
        "2026-10-05",
        "DISPONIVEL",
        biblioteca,
        FOTO_GARRAFA,
        "Encontrada ao lado da biblioteca",
    )
    cria("Caderno de Informática", "2026-10-06", "DISPONIVEL", sala, foto_data_uri("brown"))
    cria("Chave com chaveiro verde", "2026-10-07", "SOLICITADO", portaria, foto_data_uri("green"))
    cria("Carregador USB-C", "2026-10-01", "RETIRADO", refeitorio, FOTO_CARREGADOR)
    cria("Mochila preta", "2026-10-08", "PENDENTE_CONFIRMACAO", portaria, foto_data_uri("gray"))
    return {"comunidade": comunidade, "admin": admin}


@pytest.fixture
def dados_consulta(dados_consulta_perfis):
    return dados_consulta_perfis["comunidade"]


@pytest.mark.django_db
def test_consulta_exige_login(client):
    # RN01 - ver docs/01-escopo-e-regras.md
    resp = client.get(reverse("consulta_itens"), follow=True)
    assert resp.redirect_chain[0][0] == reverse("login")


@pytest.mark.django_db
def test_lista_apenas_disponiveis(client, dados_consulta):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta)
    resp = client.get(reverse("consulta_itens"))
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" in conteudo
    assert "Carregador USB-C" not in conteudo
    assert "Chave com chaveiro verde" not in conteudo
    assert "Mochila preta" not in conteudo
    # RN03, RN06, RN07, RN08 - a comunidade não vê o local na lista
    assert "Local:" not in conteudo
    assert "Biblioteca" not in conteudo


@pytest.mark.django_db
def test_admin_pesquisa_por_local(client, dados_consulta_perfis):
    # RN03, RN06, RN07 - somente o ADMIN_SADI pesquisa pelo local
    client.force_login(dados_consulta_perfis["admin"])
    resp = client.get(reverse("consulta_itens"), {"q": "Biblioteca"})
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" not in conteudo


@pytest.mark.django_db
def test_comunidade_nao_pesquisa_por_local(client, dados_consulta):
    # RN03, RN06, RN07 - um nome de local não encontra o item por esse local
    client.force_login(dados_consulta)
    resp = client.get(reverse("consulta_itens"), {"q": "Biblioteca"})
    conteudo = resp.content.decode()
    assert "Garrafa térmica azul" not in conteudo
    assert "Nenhum item encontrado." in conteudo


@pytest.mark.django_db
def test_comunidade_ignora_parametro_de_local_pelo_endereco(client, dados_consulta):
    # RN03, RN06, RN07 - o servidor ignora qualquer parâmetro de local da URL
    client.force_login(dados_consulta)
    conteudo = client.get(reverse("consulta_itens"), {"local": "Biblioteca"}).content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" in conteudo
    assert "Local:" not in conteudo


@pytest.mark.django_db
def test_filtro_por_situacao(client, dados_consulta_perfis):
    # RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["admin"])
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
    # RN08, RN18 - o nome do objeto é rotulado de forma clara
    assert "Nome do Objeto" in conteudo
    assert "Descrição completa" not in conteudo
    # RN03, RN08, RN17 - o detalhe da comunidade não mostra local nem observações
    assert "Local encontrado" not in conteudo
    assert "Biblioteca" not in conteudo
    assert "Descrição" not in conteudo
    assert "Encontrada ao lado da biblioteca" not in conteudo
    assert "2026-10-05" in conteudo
    assert FOTO_GARRAFA in conteudo
    assert PREFIXO_DATA_URI in conteudo
    assert "DISPONIVEL" in conteudo


@pytest.mark.django_db
def test_comunidade_nao_ve_controle_de_filtro_por_situacao(client, dados_consulta_perfis):
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["comunidade"])
    conteudo = client.get(reverse("consulta_itens")).content.decode()
    assert 'id="situacao"' not in conteudo
    assert 'name="situacao"' not in conteudo
    # RN03, RN07 - a comunidade vê somente a busca por descrição
    assert "Busca por descrição" in conteudo
    assert "Busca por descrição ou local" not in conteudo


@pytest.mark.django_db
def test_admin_ve_filtro_com_apenas_tres_situacoes(client, dados_consulta_perfis):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["admin"])
    conteudo = client.get(reverse("consulta_itens")).content.decode()
    assert 'id="situacao"' in conteudo
    # RN03, RN07 - o ADMIN_SADI continua buscando por descrição ou local
    assert "Busca por descrição ou local" in conteudo
    for situacao in ("DISPONIVEL", "SOLICITADO", "RETIRADO"):
        assert f'value="{situacao}"' in conteudo
    assert 'value="PENDENTE_CONFIRMACAO"' not in conteudo


@pytest.mark.django_db
def test_admin_ve_disponivel_solicitado_e_retirado(client, dados_consulta_perfis):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["admin"])
    conteudo = client.get(reverse("consulta_itens")).content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Chave com chaveiro verde" in conteudo
    assert "Carregador USB-C" in conteudo
    assert "Mochila preta" not in conteudo


@pytest.mark.django_db
def test_comunidade_ignora_situacao_forcada_pelo_endereco(client, dados_consulta_perfis):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["comunidade"])
    conteudo = client.get(reverse("consulta_itens"), {"situacao": "RETIRADO"}).content.decode()
    assert "Garrafa térmica azul" in conteudo
    assert "Caderno de Informática" in conteudo
    assert "Carregador USB-C" not in conteudo
    assert "RETIRADO" not in conteudo


@pytest.mark.django_db
def test_admin_nao_ve_pendente_mesmo_forcando_pelo_endereco(client, dados_consulta_perfis):
    # RN06, RN07 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["admin"])
    conteudo = client.get(reverse("consulta_itens"), {"situacao": "PENDENTE_CONFIRMACAO"}).content.decode()
    assert "Mochila preta" not in conteudo
    assert "Nenhum item encontrado." in conteudo


@pytest.mark.django_db
def test_comunidade_e_bloqueada_no_detalhe_de_item_nao_disponivel(client, dados_consulta_perfis):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["comunidade"])
    obj = Objeto.objects.get(descricao="Carregador USB-C")
    resp = client.get(reverse("detalhe_item", args=[obj.id_objeto]), follow=True)
    conteudo = resp.content.decode()
    assert "Você não tem permissão para acessar esta tela." in conteudo
    assert "Nome do Objeto" not in conteudo
    assert "Descrição" not in conteudo
    assert resp.redirect_chain[0][0] == reverse("inicio")


@pytest.mark.django_db
def test_admin_abre_detalhe_de_item_retirado(client, dados_consulta_perfis):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis["admin"])
    obj = Objeto.objects.get(descricao="Carregador USB-C")
    resp = client.get(reverse("detalhe_item", args=[obj.id_objeto]))
    conteudo = resp.content.decode()
    assert "Carregador USB-C" in resp.content.decode()
    assert "Nome do Objeto" in conteudo
    assert "Refeitório" in conteudo
    assert FOTO_CARREGADOR in conteudo
    assert "RETIRADO" in conteudo


@pytest.mark.django_db
def test_admin_ve_descricao_detalhada_no_detalhe(client, dados_consulta_perfis):
    # RN08, RN17 - as observações detalhadas aparecem somente para o ADMIN_SADI
    client.force_login(dados_consulta_perfis["admin"])
    obj = Objeto.objects.get(descricao="Garrafa térmica azul")
    conteudo = client.get(reverse("detalhe_item", args=[obj.id_objeto])).content.decode()
    assert "Nome do Objeto" in conteudo
    assert "Descrição" in conteudo
    assert "Encontrada ao lado da biblioteca" in conteudo


@pytest.mark.django_db
def test_aplicacao_nao_devolve_dados_restritos_para_a_comunidade(dados_consulta_perfis):
    # RN03, RN06, RN07, RN08, RN17 - local e observações não vazam para a apresentação
    assert all("local_nome" not in item for item in listar_itens("COMUNIDADE"))
    assert all("observacoes" not in item for item in listar_itens("COMUNIDADE"))
    assert all("local_nome" not in item for item in buscar_itens(perfil="COMUNIDADE"))
    assert all("observacoes" not in item for item in buscar_itens(perfil="COMUNIDADE"))
    objeto = Objeto.objects.get(descricao="Garrafa térmica azul")
    comunidade = obter_detalhe_item(objeto.id_objeto, "COMUNIDADE")
    assert "local_nome" not in comunidade
    assert "observacoes" not in comunidade
    admin = obter_detalhe_item(objeto.id_objeto, "ADMIN_SADI")
    assert admin["local_nome"] == "Biblioteca"
    assert admin["observacoes"] == "Encontrada ao lado da biblioteca"


@pytest.mark.django_db
@pytest.mark.parametrize("perfil", ["comunidade", "admin"])
def test_inicio_tem_botao_consultar_itens_para_ambos_perfis(client, dados_consulta_perfis, perfil):
    # RN03 - ver docs/01-escopo-e-regras.md
    client.force_login(dados_consulta_perfis[perfil])
    conteudo = client.get(reverse("inicio")).content.decode()
    url_consulta = reverse("consulta_itens")
    assert "Consultar itens" in conteudo
    assert f'href="{url_consulta}"' in conteudo


@pytest.mark.django_db
def test_admin_ve_todas_as_opcoes_de_local_na_consulta(client, dados_consulta_perfis):
    client.force_login(dados_consulta_perfis["admin"])
    conteudo = client.get(reverse("consulta_itens")).content.decode()
    assert '<select id="local" name="local" class="form-select sap-select">' in conteudo
    assert '<option value="">Todos os locais</option>' in conteudo
    for local in Local.objects.all():
        assert f'<option value="{local.id_local}"' in conteudo
        assert f'>{local.nome}</option>' in conteudo


@pytest.mark.django_db
@pytest.mark.parametrize(
    "dados, cabecalhos",
    [
        ({"origem": "pendentes"}, {}),
        ({"next": "/registros-pendentes/"}, {}),
        ({}, {"HTTP_REFERER": "http://testserver/registros-pendentes/"}),
    ],
)
def test_detalhe_volta_para_pendentes_quando_vem_da_lista(
    client, dados_consulta_perfis, dados, cabecalhos
):
    client.force_login(dados_consulta_perfis["admin"])
    obj = Objeto.objects.get(descricao="Garrafa térmica azul")
    resp = client.get(reverse("detalhe_item", args=[obj.id_objeto]), dados, **cabecalhos)
    conteudo = resp.content.decode()
    assert resp.context["voltar_url"] == reverse("registros_pendentes")
    assert f'href="{reverse("registros_pendentes")}"' in conteudo
    assert ">Registros pendentes</a> / Detalhe do objeto" in conteudo


@pytest.mark.django_db
@pytest.mark.parametrize(
    "dados, cabecalhos",
    [
        ({}, {}),
        ({"next": "https://example.com/registros-pendentes/"}, {}),
        ({}, {"HTTP_REFERER": "https://example.com/registros-pendentes/"}),
    ],
)
def test_detalhe_volta_para_consulta_fora_de_pendentes(
    client, dados_consulta_perfis, dados, cabecalhos
):
    client.force_login(dados_consulta_perfis["admin"])
    obj = Objeto.objects.get(descricao="Garrafa térmica azul")
    resp = client.get(reverse("detalhe_item", args=[obj.id_objeto]), dados, **cabecalhos)
    conteudo = resp.content.decode()
    assert resp.context["voltar_url"] == reverse("consulta_itens")
    assert f'href="{reverse("consulta_itens")}"' in conteudo
    assert ">Consulta</a> / Detalhe do objeto" in conteudo
