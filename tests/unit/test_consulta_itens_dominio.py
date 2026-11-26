import pytest

from src.domain.consulta_itens import (
    CriteriosConsulta,
    filtrar_itens,
    listar_itens_disponiveis,
    listar_itens_visiveis,
    permite_busca_por_local,
    permite_filtro_situacao,
    pode_acessar_detalhe,
    pode_ver_local,
    pode_ver_observacoes,
)


ITENS = [
    {"descricao": "Garrafa térmica azul", "local_nome": "Biblioteca", "status_atual": "DISPONIVEL"},
    {"descricao": "Caderno de Informática", "local_nome": "Sala 04", "status_atual": "DISPONIVEL"},
    {"descricao": "Chave com chaveiro verde", "local_nome": "Portaria", "status_atual": "SOLICITADO"},
    {"descricao": "Carregador USB-C", "local_nome": "Refeitório", "status_atual": "RETIRADO"},
    {"descricao": "Mochila preta", "local_nome": "Portaria", "status_atual": "PENDENTE_CONFIRMACAO"},
]


def test_lista_apenas_disponiveis():
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_disponiveis(ITENS)
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul", "Caderno de Informática"]


def test_pendente_confirmacao_nao_aparece_na_lista_disponiveis():
    # RN05 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_disponiveis(ITENS)
    assert all(i["status_atual"] != "PENDENTE_CONFIRMACAO" for i in resultado)


def test_admin_pesquisa_por_local():
    # RN03, RN06, RN07 - a busca por local continua disponível somente ao SADI
    resultado = filtrar_itens(ITENS, CriteriosConsulta(termo="Biblioteca"), "ADMIN_SADI")
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul"]


def test_comunidade_nao_pesquisa_por_local():
    # RN03, RN06, RN07 - nome de local não encontra item por esse local
    resultado = filtrar_itens(ITENS, CriteriosConsulta(termo="Biblioteca"), "COMUNIDADE")
    assert resultado == []


def test_pesquisa_por_descricao():
    # RN07 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(termo="Caderno"), "ADMIN_SADI")
    assert [i["descricao"] for i in resultado] == ["Caderno de Informática"]


def test_filtro_por_situacao():
    # RN07, RN10 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(situacao="RETIRADO"), "ADMIN_SADI")
    assert [i["descricao"] for i in resultado] == ["Carregador USB-C"]


def test_comunidade_ve_apenas_itens_disponiveis():
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_visiveis(ITENS, "COMUNIDADE")
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul", "Caderno de Informática"]


def test_admin_ve_disponivel_solicitado_e_retirado():
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_visiveis(ITENS, "ADMIN_SADI")
    assert [i["descricao"] for i in resultado] == [
        "Garrafa térmica azul",
        "Caderno de Informática",
        "Chave com chaveiro verde",
        "Carregador USB-C",
    ]


@pytest.mark.parametrize("perfil", ["COMUNIDADE", "ADMIN_SADI"])
def test_pendente_confirmacao_nunca_aparece_na_consulta(perfil):
    # RN06 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_visiveis(ITENS, perfil)
    assert all(i["status_atual"] != "PENDENTE_CONFIRMACAO" for i in resultado)


def test_filtro_por_situacao_apenas_admin():
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
    assert permite_filtro_situacao("COMUNIDADE") is False
    assert permite_filtro_situacao("ADMIN_SADI") is True


@pytest.mark.parametrize("perfil, esperado", [("COMUNIDADE", False), ("ADMIN_SADI", True)])
def test_local_e_busca_por_local_restritos_ao_sadi(perfil, esperado):
    # RN03, RN06, RN07, RN08 - o local do achado não é informação pública
    assert pode_ver_local(perfil) is esperado
    assert permite_busca_por_local(perfil) is esperado


@pytest.mark.parametrize("perfil, esperado", [("COMUNIDADE", False), ("ADMIN_SADI", True)])
def test_observacoes_detalhadas_restritas_ao_sadi(perfil, esperado):
    # RN08, RN17 - as observações detalhadas não são exibidas para a comunidade
    assert pode_ver_observacoes(perfil) is esperado


def test_comunidade_ignora_situacao_forcada_pela_url():
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(situacao="RETIRADO"), "COMUNIDADE")
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul", "Caderno de Informática"]
    assert all(i["status_atual"] == "DISPONIVEL" for i in resultado)


def test_admin_nao_ve_pendente_mesmo_forcando_situacao():
    # RN06, RN07 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(situacao="PENDENTE_CONFIRMACAO"), "ADMIN_SADI")
    assert resultado == []


@pytest.mark.parametrize("perfil", ["COMUNIDADE", "ADMIN_SADI"])
def test_pesquisa_respeita_a_restricao_do_local(perfil):
    # RN03, RN06, RN07 - descrição para todos; local apenas para o ADMIN_SADI
    por_local = filtrar_itens(ITENS, CriteriosConsulta(termo="Biblioteca"), perfil)
    assert [i["descricao"] for i in por_local] == (
        ["Garrafa térmica azul"] if perfil == "ADMIN_SADI" else []
    )

    por_descricao = filtrar_itens(ITENS, CriteriosConsulta(termo="Garrafa"), perfil)
    assert [i["descricao"] for i in por_descricao] == ["Garrafa térmica azul"]


@pytest.mark.parametrize("situacao", ["SOLICITADO", "RETIRADO", "PENDENTE_CONFIRMACAO"])
def test_comunidade_nao_acessa_detalhe_de_item_nao_disponivel(situacao):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    assert pode_acessar_detalhe("COMUNIDADE", situacao) is False


def test_comunidade_acessa_detalhe_de_item_disponivel():
    # RN03, RN08 - ver docs/01-escopo-e-regras.md
    assert pode_acessar_detalhe("COMUNIDADE", "DISPONIVEL") is True


@pytest.mark.parametrize("situacao", ["DISPONIVEL", "SOLICITADO", "RETIRADO"])
def test_admin_acessa_detalhe_de_itens_da_consulta(situacao):
    # RN03, RN06, RN08 - ver docs/01-escopo-e-regras.md
    assert pode_acessar_detalhe("ADMIN_SADI", situacao) is True


@pytest.mark.parametrize("situacao", ["PENDENTE_CONFIRMACAO", "RECUSADO"])
def test_admin_acessa_detalhe_de_item_pendente_ou_recusado(situacao):
    # RN09, RN10 - a tela de status do SADI precisa abrir pendentes e recusados;
    # RN03, RN06 - a consulta continua sem essas situações
    assert pode_acessar_detalhe("ADMIN_SADI", situacao) is True
