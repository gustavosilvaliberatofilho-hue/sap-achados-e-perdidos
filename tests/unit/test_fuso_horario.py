from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest
from django.conf import settings

from src.shared.fuso_horario import (
    FUSO_BRASILIA,
    NOME_FUSO_BRASILIA,
    converter_para_brasilia,
    formatar_data_hora_brasilia,
)


def test_configuracao_usa_horario_de_brasilia():
    # RN18 - ver docs/01-escopo-e-regras.md
    assert settings.TIME_ZONE == NOME_FUSO_BRASILIA
    assert settings.USE_TZ is True


@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("2026-10-07T14:30:00+00:00", datetime(2026, 10, 7, 11, 30, tzinfo=FUSO_BRASILIA)),
        ("2026-10-06T10:00:00Z", datetime(2026, 10, 6, 7, 0, tzinfo=FUSO_BRASILIA)),
        ("2026-10-07 14:30", datetime(2026, 10, 7, 14, 30, tzinfo=FUSO_BRASILIA)),
        ("07/10/2026 14:30", datetime(2026, 10, 7, 14, 30, tzinfo=FUSO_BRASILIA)),
    ],
)
def test_conversao_para_brasilia(valor, esperado):
    # RN18 - ISO em UTC e registros legados viram datas comparáveis em Brasília
    assert converter_para_brasilia(valor) == esperado


def test_conversao_recebe_objeto_datetime():
    # RN18 - objetos com fuso são deslocados e objetos sem fuso são interpretados em Brasília
    com_fuso = datetime(2026, 10, 7, 14, 30, tzinfo=timezone.utc)
    sem_fuso = datetime(2026, 10, 7, 14, 30)
    assert converter_para_brasilia(com_fuso) == datetime(2026, 10, 7, 11, 30, tzinfo=FUSO_BRASILIA)
    assert converter_para_brasilia(sem_fuso) == datetime(2026, 10, 7, 14, 30, tzinfo=FUSO_BRASILIA)
    assert FUSO_BRASILIA == ZoneInfo("America/Sao_Paulo")


def test_formato_legivel_e_valor_invalido_preservado():
    # RN18 - a saída é padronizada e valores não reconhecidos não são inventados
    assert formatar_data_hora_brasilia("2026-10-07T14:30:00+00:00") == "07/10/2026 11:30"
    assert formatar_data_hora_brasilia("data inválida") == "data inválida"
