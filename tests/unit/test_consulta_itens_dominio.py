from src.domain.consulta_itens import CriteriosConsulta, filtrar_itens, listar_itens_disponiveis


ITENS = [
    {"descricao": "Garrafa térmica azul", "local_nome": "Biblioteca", "status_atual": "DISPONIVEL"},
    {"descricao": "Caderno de Informática", "local_nome": "Sala 04", "status_atual": "DISPONIVEL"},
    {"descricao": "Carregador USB-C", "local_nome": "Refeitório", "status_atual": "RETIRADO"},
    {"descricao": "Chave", "local_nome": "Portaria", "status_atual": "PENDENTE_CONFIRMACAO"},
]


def test_lista_apenas_disponiveis():
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_disponiveis(ITENS)
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul", "Caderno de Informática"]


def test_pendente_confirmacao_nao_aparece_na_lista_disponiveis():
    # RN05 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_disponiveis(ITENS)
    assert all(i["status_atual"] != "PENDENTE_CONFIRMACAO" for i in resultado)


def test_pesquisa_por_local():
    # RN07 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(termo="Biblioteca"))
    assert [i["descricao"] for i in resultado] == ["Garrafa térmica azul"]


def test_pesquisa_por_descricao():
    # RN07 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(termo="Caderno"))
    assert [i["descricao"] for i in resultado] == ["Caderno de Informática"]


def test_filtro_por_situacao():
    # RN07, RN10 - ver docs/01-escopo-e-regras.md
    resultado = filtrar_itens(ITENS, CriteriosConsulta(situacao="RETIRADO"))
    assert [i["descricao"] for i in resultado] == ["Carregador USB-C"]
