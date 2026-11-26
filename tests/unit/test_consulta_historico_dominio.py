from types import SimpleNamespace

import pytest

from src.application import consulta_historico as servico
from src.domain.autenticacao import PermissaoNegada
from src.domain.consulta_historico import (
    DESTINO_VOLTAR_DETALHE,
    DESTINO_VOLTAR_GERAL,
    MENSAGEM_SEM_RETIRADA,
    destino_voltar_historico,
    filtrar_itens_por_descricao,
    formatar_data_hora,
    montar_alteracao,
    montar_item_com_historico,
    montar_retirada,
    ordenar_alteracoes,
    ordenar_itens_com_historico,
    pode_consultar_historico,
    ultima_alteracao,
)


def test_apenas_admin_pode_consultar_historico():
    # RN03, RN14 - a consulta de histórico é exclusiva do ADMIN_SADI
    assert pode_consultar_historico("ADMIN_SADI") is True
    assert pode_consultar_historico("COMUNIDADE") is False


@pytest.mark.parametrize(
    "origem, esperado",
    [
        ("historico", DESTINO_VOLTAR_GERAL),
        (" historico ", DESTINO_VOLTAR_GERAL),
        (None, DESTINO_VOLTAR_DETALHE),
        ("", DESTINO_VOLTAR_DETALHE),
        ("https://example.com", DESTINO_VOLTAR_DETALHE),
        ("//example.com", DESTINO_VOLTAR_DETALHE),
        ("historico/../inicio", DESTINO_VOLTAR_DETALHE),
    ],
)
def test_destino_voltar_aceita_apenas_o_marcador_da_tela_geral(origem, esperado):
    # RN14, RN18 - qualquer outro valor volta ao detalhe, sem endereço externo
    assert destino_voltar_historico(origem) == esperado


@pytest.mark.parametrize("perfil", [None, ""])
def test_sem_login_nao_pode_consultar_historico(perfil):
    # RN01, RN03 - sem sessão não há perfil autorizado
    assert pode_consultar_historico(perfil) is False


def test_montar_retirada_com_nomes_do_contrato():
    # RN13, RN14 - matrícula, servidor, data/hora e situação da solicitação
    resultado = montar_retirada(
        "2025101001", "1987654", "Servidor SADI", "2026-10-07T14:30:00+00:00", "CONCLUIDA"
    )
    assert resultado == {
        "matricula_retirante": "2025101001",
        "id_usuario_sadi": "1987654",
        "nome_usuario_sadi": "Servidor SADI",
        "data_hora_retirada": "07/10/2026 11:30",
        "status_solicitacao": "CONCLUIDA",
    }


def test_montar_alteracao_com_nomes_do_contrato():
    # RN16 - campo alterado, valores, usuário e data/hora da auditoria
    resultado = montar_alteracao(
        "status_atual", "SOLICITADO", "RETIRADO", "1987654", "Servidor SADI", "07/10/2026 14:30", 2
    )
    assert resultado == {
        "campo_alterado": "status_atual",
        "valor_anterior": "SOLICITADO",
        "valor_novo": "RETIRADO",
        "id_usuario": "1987654",
        "nome_usuario": "Servidor SADI",
        "data_hora": "07/10/2026 14:30",
        "id_historico": 2,
    }


@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("07/10/2026 14:30", "07/10/2026 14:30"),
        ("2026-10-07T14:30:00+00:00", "07/10/2026 11:30"),
        ("2026-10-06T10:00:00Z", "06/10/2026 07:00"),
    ],
)
def test_formatar_data_hora_dos_registros(valor, esperado):
    # RN13, RN16, RN18 - registros antigos mantêm o horário local; ISO em UTC vira Brasília
    assert formatar_data_hora(valor) == esperado


def test_ordenar_alteracoes_da_mais_recente_para_a_mais_antiga():
    # RN16 - a trilha é exibida em ordem decrescente de data/hora
    alteracoes = [
        {"id_historico": 1, "data_hora": "06/10/2026 10:00"},
        {"id_historico": 3, "data_hora": "2026-10-06T11:00:00+00:00"},
        {"id_historico": 2, "data_hora": "07/10/2026 14:30"},
    ]
    assert [a["id_historico"] for a in ordenar_alteracoes(alteracoes)] == [2, 1, 3]


def test_ultima_alteracao_considera_formatos_do_contrato():
    # RN16 - a modificação mais recente pode vir em ISO ou em formato legível
    assert ultima_alteracao(["06/10/2026 10:00", "2026-10-07T14:30:00+00:00"]) == (
        "2026-10-07T14:30:00+00:00"
    )
    assert ultima_alteracao([]) == ""


def test_montar_item_com_historico_para_qualquer_situacao():
    # RN14, RN16 - a lista geral mostra a situação e a última alteração do item
    resultado = montar_item_com_historico(3, "Fone recusado", "RECUSADO", "09/10/2026 11:00")
    assert resultado == {
        "id_objeto": 3,
        "descricao": "Fone recusado",
        "situacao": "RECUSADO",
        "data_hora_ultima_alteracao": "09/10/2026 11:00",
    }


def test_filtrar_itens_por_descricao():
    # RN14, RN18 - a pesquisa pelo nome/descrição ignora maiúsculas e mantém sem termo todos os itens
    itens = [
        montar_item_com_historico(1, "Carregador USB-C", "RETIRADO", "07/10/2026 14:30"),
        montar_item_com_historico(2, "Garrafa térmica azul", "DISPONIVEL", "08/10/2026 09:00"),
    ]
    assert [item["id_objeto"] for item in filtrar_itens_por_descricao(itens, "carregador")] == [1]
    assert len(filtrar_itens_por_descricao(itens, "")) == 2


def test_ordenar_itens_com_historico_da_mais_recente_para_a_mais_antiga():
    # RN16 - a lista geral usa a última modificação de cada item
    itens = [
        montar_item_com_historico(1, "Carregador USB-C", "RETIRADO", "07/10/2026 14:30"),
        montar_item_com_historico(2, "Fone recusado", "RECUSADO", "2026-10-09T11:00:00+00:00"),
        montar_item_com_historico(3, "Garrafa térmica azul", "DISPONIVEL", "08/10/2026 09:00"),
    ]
    assert [item["id_objeto"] for item in ordenar_itens_com_historico(itens)] == [2, 3, 1]


def _preparar_banco_falso(monkeypatch, retiradas=(), alteracoes=()):
    objeto = SimpleNamespace(
        id_objeto=9,
        descricao="Carregador USB-C",
        observacoes="Detalhes internos do SADI.",
    )
    monkeypatch.setattr(
        servico.Objeto.objects,
        "select_related",
        lambda *args, **kwargs: SimpleNamespace(get=lambda id_objeto: objeto),
    )
    monkeypatch.setattr(
        servico.Retirada.objects,
        "filter",
        lambda *args, **kwargs: SimpleNamespace(
            select_related=lambda *campos: list(retiradas)
        ),
    )
    monkeypatch.setattr(
        servico.HistoricoAlteracao.objects,
        "filter",
        lambda *args, **kwargs: SimpleNamespace(
            select_related=lambda *campos: list(alteracoes)
        ),
    )


def _retirada_falsa():
    return SimpleNamespace(
        matricula_retirante="2025101001",
        usuario_sadi=SimpleNamespace(matricula="1987654", nome="Servidor SADI"),
        data_hora_retirada="07/10/2026 14:30",
        solicitacao=SimpleNamespace(status_solicitacao="CONCLUIDA"),
    )


def _alteracao_falsa(id_historico, data_hora):
    return SimpleNamespace(
        id_historico=id_historico,
        campo_alterado="status_atual",
        valor_anterior="SOLICITADO",
        valor_novo="RETIRADO",
        usuario=SimpleNamespace(matricula="1987654", nome="Servidor SADI"),
        data_hora=data_hora,
    )


@pytest.mark.parametrize("perfil", ["COMUNIDADE", None])
def test_servico_bloqueia_antes_de_ler_o_item(monkeypatch, perfil):
    # RN03, RN14 - o servidor bloqueia mesmo sem passar pelo botão
    def nao_deve_ler(*args, **kwargs):
        raise AssertionError("a consulta não pode ler o item sem autorização")

    monkeypatch.setattr(servico.Objeto.objects, "select_related", nao_deve_ler)
    with pytest.raises(PermissaoNegada) as erro:
        servico.consultar_historico(9, perfil)
    assert erro.value.mensagem == "Você não tem permissão para acessar esta tela."


def test_servico_monta_os_blocos_para_o_admin(monkeypatch):
    # RN13, RN14, RN16 - os dois blocos saem da camada de aplicação prontos para leitura
    _preparar_banco_falso(
        monkeypatch,
        retiradas=[_retirada_falsa()],
        alteracoes=[
            _alteracao_falsa(1, "06/10/2026 10:00"),
            _alteracao_falsa(2, "07/10/2026 14:30"),
        ],
    )
    resultado = servico.consultar_historico(9, "ADMIN_SADI")

    assert resultado["item"]["descricao"] == "Carregador USB-C"
    assert resultado["item"]["observacoes"] == "Detalhes internos do SADI."
    assert resultado["retiradas"][0]["matricula_retirante"] == "2025101001"
    assert resultado["retiradas"][0]["status_solicitacao"] == "CONCLUIDA"
    assert resultado["mensagem_sem_retirada"] == ""
    assert [a["data_hora"] for a in resultado["alteracoes"]] == [
        "07/10/2026 14:30",
        "06/10/2026 10:00",
    ]


def test_servico_mostra_mensagem_quando_nao_ha_retirada(monkeypatch):
    # RN14 - item sem retirada continua consultável e mostra a mensagem exata
    _preparar_banco_falso(monkeypatch)
    resultado = servico.consultar_historico(9, "ADMIN_SADI")
    assert resultado["retiradas"] == []
    assert resultado["mensagem_sem_retirada"] == MENSAGEM_SEM_RETIRADA
    assert resultado["alteracoes"] == []


def test_consulta_nao_altera_nem_apaga_o_historico(monkeypatch):
    # RN16 - nenhuma ação da consulta modifica a trilha de auditoria
    _preparar_banco_falso(monkeypatch, alteracoes=[_alteracao_falsa(1, "06/10/2026 10:00")])

    def nao_deve_mudar(*args, **kwargs):
        raise AssertionError("a consulta não pode alterar ou apagar o histórico")

    for operacao in ("update", "update_or_create", "delete", "bulk_update"):
        monkeypatch.setattr(
            servico.HistoricoAlteracao.objects, operacao, nao_deve_mudar, raising=False
        )

    servico.consultar_historico(9, "ADMIN_SADI")


def _alteracao_para_lista(id_objeto, descricao, situacao, data_hora):
    return SimpleNamespace(
        data_hora=data_hora,
        objeto=SimpleNamespace(
            id_objeto=id_objeto,
            descricao=descricao,
            status_atual=situacao,
        ),
    )


def _preparar_lista_falsa(monkeypatch, alteracoes):
    monkeypatch.setattr(
        servico.HistoricoAlteracao.objects,
        "filter",
        lambda *args, **kwargs: SimpleNamespace(select_related=lambda *campos: list(alteracoes)),
    )


@pytest.mark.parametrize("perfil", ["COMUNIDADE", None])
def test_servico_geral_bloqueia_antes_de_ler_o_historico(monkeypatch, perfil):
    # RN03, RN14 - a tela geral nega o acesso no servidor antes de consultar os dados
    def nao_deve_ler(*args, **kwargs):
        raise AssertionError("a lista não pode ler o histórico sem autorização")

    monkeypatch.setattr(servico.HistoricoAlteracao.objects, "filter", nao_deve_ler)
    with pytest.raises(PermissaoNegada) as erro:
        servico.listar_itens_com_historico(perfil)
    assert erro.value.mensagem == "Você não tem permissão para acessar esta tela."


def test_servico_lista_itens_com_historico_ordenados_e_filtrados(monkeypatch):
    # RN14, RN16 - todos os itens com alteração entram, inclusive RECUSADO e RETIRADO
    _preparar_lista_falsa(
        monkeypatch,
        [
            _alteracao_para_lista(1, "Carregador USB-C", "RETIRADO", "06/10/2026 10:00"),
            _alteracao_para_lista(1, "Carregador USB-C", "RETIRADO", "07/10/2026 14:30"),
            _alteracao_para_lista(2, "Fone recusado", "RECUSADO", "09/10/2026 11:00"),
            _alteracao_para_lista(3, "Garrafa térmica azul", "DISPONIVEL", "08/10/2026 09:00"),
        ],
    )
    resultado = servico.listar_itens_com_historico("ADMIN_SADI")

    assert [(item["descricao"], item["situacao"]) for item in resultado] == [
        ("Fone recusado", "RECUSADO"),
        ("Garrafa térmica azul", "DISPONIVEL"),
        ("Carregador USB-C", "RETIRADO"),
    ]
    assert resultado[-1]["data_hora_ultima_alteracao"] == "07/10/2026 14:30"
    assert [
        item["descricao"] for item in servico.listar_itens_com_historico("ADMIN_SADI", "carregador")
    ] == ["Carregador USB-C"]


def test_servico_geral_nao_altera_nem_apaga_o_historico(monkeypatch):
    # RN16 - a listagem geral não oferece escrita na trilha de auditoria
    _preparar_lista_falsa(
        monkeypatch,
        [_alteracao_para_lista(1, "Carregador USB-C", "RETIRADO", "07/10/2026 14:30")],
    )

    def nao_deve_mudar(*args, **kwargs):
        raise AssertionError("a consulta não pode alterar ou apagar o histórico")

    for operacao in ("update", "update_or_create", "delete", "bulk_update"):
        monkeypatch.setattr(
            servico.HistoricoAlteracao.objects, operacao, nao_deve_mudar, raising=False
        )

    servico.listar_itens_com_historico("ADMIN_SADI")
