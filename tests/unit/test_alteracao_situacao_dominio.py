from contextlib import nullcontext
from datetime import datetime, timedelta, timezone as datetime_timezone
from types import SimpleNamespace

import pytest

from src.application import alteracao_situacao as servico
from src.domain.alteracao_situacao import (
    MENSAGEM_PRAZO_VENCIDO,
    TRANSICOES_PERMITIDAS,
    TransicaoInvalida,
    alerta_solicitado,
    alteracao_de_situacao,
    dias_solicitado,
    mensagem_sucesso_alteracao,
    opcoes_situacao,
    validar_transicao,
)
from src.domain.autenticacao import PermissaoNegada

DATA_FIXA = datetime(2026, 11, 23, 12, 0, tzinfo=datetime_timezone.utc)


def historico(dias, campo="status_atual", valor="SOLICITADO", sufixo=""):
    data_hora = (DATA_FIXA - timedelta(days=dias)).isoformat()
    if sufixo:
        data_hora = data_hora.replace("+00:00", sufixo)
    return SimpleNamespace(
        campo_alterado=campo,
        valor_novo=valor,
        data_hora=data_hora,
    )


@pytest.mark.parametrize(
    "situacao_atual, esperado",
    [
        ("PENDENTE_CONFIRMACAO", {"DISPONIVEL", "RECUSADO"}),
        ("DISPONIVEL", {"SOLICITADO"}),
        ("SOLICITADO", {"DISPONIVEL"}),
        ("RETIRADO", set()),
        ("RECUSADO", set()),
    ],
)
def test_transicoes_apenas_as_aprovadas(situacao_atual, esperado):
    # RN09, RN10 - RETIRADO e RECUSADO são situações finais nesta tela
    assert set(TRANSICOES_PERMITIDAS[situacao_atual]) == esperado


@pytest.mark.parametrize(
    "situacao_atual, situacao_nova",
    [
        ("PENDENTE_CONFIRMACAO", "SOLICITADO"),
        ("PENDENTE_CONFIRMACAO", "RETIRADO"),
        ("PENDENTE_CONFIRMACAO", "PENDENTE_CONFIRMACAO"),
        ("DISPONIVEL", "RETIRADO"),
        ("DISPONIVEL", "RECUSADO"),
        ("SOLICITADO", "SOLICITADO"),
        ("RETIRADO", "DISPONIVEL"),
        ("RECUSADO", "DISPONIVEL"),
    ],
)
def test_transicao_forcada_e_recusada_no_dominio(situacao_atual, situacao_nova):
    # RN09 - o servidor recusa qualquer transição fora da lista aprovada
    with pytest.raises(TransicaoInvalida) as erro:
        validar_transicao(situacao_atual, situacao_nova)
    assert erro.value.mensagem == "Esta situação não pode ser alterada por esta tela."


@pytest.mark.parametrize(
    "situacao_atual, rotulos",
    [
        ("PENDENTE_CONFIRMACAO", ["Disponível", "Recusado"]),
        ("DISPONIVEL", ["Solicitado"]),
        ("SOLICITADO", ["Disponível"]),
        ("RETIRADO", []),
        ("RECUSADO", []),
    ],
)
def test_opcoes_oferecidas_por_situacao(situacao_atual, rotulos):
    # RN09 - a tela oferece apenas as opções válidas
    assert [opcao.rotulo for opcao in opcoes_situacao(situacao_atual)] == rotulos


def test_historico_de_recusa_tem_campos_de_auditoria():
    # RN16 - quem mudou, quando e o que mudou
    alteracao = alteracao_de_situacao(9, 42, "PENDENTE_CONFIRMACAO", "RECUSADO", DATA_FIXA.isoformat())
    assert alteracao.campo_alterado == "status_atual"
    assert alteracao.valor_anterior == "PENDENTE_CONFIRMACAO"
    assert alteracao.valor_novo == "RECUSADO"
    assert alteracao.id_usuario == 42
    assert alteracao.id_objeto == 9
    assert datetime.fromisoformat(alteracao.data_hora) == DATA_FIXA


@pytest.mark.parametrize("sufixo", ["+00:00", "Z"])
def test_dias_vem_do_ultimo_historico_de_solicitacao(sufixo):
    # RN10 - X usa o último registro em que status_atual passou a SOLICITADO
    registros = [
        historico(20, sufixo=sufixo),
        historico(2, sufixo=sufixo),
        historico(1, campo="id_usuario_validador", sufixo=sufixo),
        historico(1, valor="DISPONIVEL", sufixo=sufixo),
    ]
    assert dias_solicitado(registros, DATA_FIXA) == 2


def test_sem_historico_nao_ha_alerta_e_situacao_nao_muda():
    # RN10 - a contagem é informativa, sem rotina automática
    assert dias_solicitado([], DATA_FIXA) is None
    alerta = alerta_solicitado("SOLICITADO", dias_solicitado([], DATA_FIXA))
    assert alerta["mostrar"] is False
    assert alerta["texto"] == ""


@pytest.mark.parametrize(
    "dias, vencido",
    [(0, False), (2, False), (14, False), (15, True), (20, True)],
)
def test_alerta_de_prazo_com_data_fixa(dias, vencido):
    # RN10 - "Solicitado há X dias" e, acima de 14, "Prazo de 14 dias vencido"
    alerta = alerta_solicitado("SOLICITADO", dias)
    assert alerta["mostrar"] is True
    assert alerta["texto_dias"] == f"Solicitado há {dias} dias"
    assert alerta["prazo_vencido"] is vencido
    assert (alerta["texto_prazo"] == MENSAGEM_PRAZO_VENCIDO) is vencido
    assert (MENSAGEM_PRAZO_VENCIDO in alerta["texto"]) is vencido


def test_alerta_so_aparece_em_item_solicitado():
    # RN10 - itens em outra situação não exibem o alerta
    assert alerta_solicitado("DISPONIVEL", 30)["mostrar"] is False
    assert alerta_solicitado("RETIRADO", 30)["mostrar"] is False
    assert alerta_solicitado("RECUSADO", 30)["mostrar"] is False


@pytest.mark.parametrize(
    "origem, destino, mensagem",
    [
        ("PENDENTE_CONFIRMACAO", "DISPONIVEL", "Registro confirmado. O item está disponível."),
        ("PENDENTE_CONFIRMACAO", "RECUSADO", "Registro recusado."),
        ("DISPONIVEL", "SOLICITADO", "Situação atualizada com sucesso."),
        ("SOLICITADO", "DISPONIVEL", "Situação atualizada com sucesso."),
    ],
)
def test_mensagem_por_transicao(origem, destino, mensagem):
    # RN05, RN09 - mensagens exatas de cada transição admitida
    assert mensagem_sucesso_alteracao(origem, destino) == mensagem


def test_comunidade_e_bloqueada_antes_de_ler_objeto(monkeypatch):
    # RN03 - bloqueio no servidor, não apenas no botão escondido
    def nao_deve_consultar():
        raise AssertionError("a comunidade não pode consultar o objeto")

    monkeypatch.setattr(servico.Objeto.objects, "select_for_update", nao_deve_consultar)
    with pytest.raises(PermissaoNegada) as erro:
        servico.alterar_situacao(
            id_objeto=1,
            situacao_nova="SOLICITADO",
            id_usuario=1,
            perfil="COMUNIDADE",
        )
    assert erro.value.mensagem == "Você não tem permissão para acessar esta tela."


def test_confirmacao_pela_f05_chama_servico_da_f03(monkeypatch):
    # RN05, RN09, RN16 - sem caminho paralelo de confirmação
    chamadas = []
    objeto = SimpleNamespace(id_objeto=7, status_atual="PENDENTE_CONFIRMACAO")

    def confirmar_falso(**kwargs):
        chamadas.append(kwargs)
        return "objeto-confirmado-pela-f03"

    def historico_inesperado(**kwargs):
        raise AssertionError("a F05 não deve gravar histórico paralelo na confirmação")

    monkeypatch.setattr(servico, "confirmar_registro", confirmar_falso)
    monkeypatch.setattr(servico.transaction, "atomic", nullcontext)
    monkeypatch.setattr(
        servico.Objeto.objects,
        "select_for_update",
        lambda: SimpleNamespace(get=lambda id_objeto: objeto),
    )
    monkeypatch.setattr(servico.HistoricoAlteracao.objects, "create", historico_inesperado)

    resultado = servico.alterar_situacao(
        id_objeto=7,
        situacao_nova="DISPONIVEL",
        id_usuario=42,
        perfil="ADMIN_SADI",
    )

    assert chamadas == [{"id_objeto": 7, "id_usuario": 42, "perfil": "ADMIN_SADI"}]
    assert resultado == "objeto-confirmado-pela-f03"


def test_recusa_grava_historico_com_mesmos_dados_da_alteracao(monkeypatch):
    # RN09, RN16 - situação e histórico gravados juntos
    chamadas_save = []
    chamadas_historico = []
    objeto = SimpleNamespace(
        id_objeto=7,
        status_atual="PENDENTE_CONFIRMACAO",
        save=lambda **kwargs: chamadas_save.append(kwargs),
    )

    def registrar(**kwargs):
        chamadas_historico.append(kwargs)

    monkeypatch.setattr(servico.transaction, "atomic", nullcontext)
    monkeypatch.setattr(
        servico.Objeto.objects,
        "select_for_update",
        lambda: SimpleNamespace(get=lambda id_objeto: objeto),
    )
    monkeypatch.setattr(servico.HistoricoAlteracao.objects, "create", registrar)
    monkeypatch.setattr(servico.timezone, "now", lambda: DATA_FIXA)

    servico.alterar_situacao(
        id_objeto=7,
        situacao_nova="RECUSADO",
        id_usuario=42,
        perfil="ADMIN_SADI",
    )

    assert objeto.status_atual == "RECUSADO"
    assert chamadas_save == [{"update_fields": ["status_atual"]}]
    assert chamadas_historico == [
        {
            "data_hora": DATA_FIXA.isoformat(),
            "campo_alterado": "status_atual",
            "valor_anterior": "PENDENTE_CONFIRMACAO",
            "valor_novo": "RECUSADO",
            "usuario_id": 42,
            "objeto_id": 7,
        }
    ]
