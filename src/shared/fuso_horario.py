from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NOME_FUSO_BRASILIA = "America/Sao_Paulo"
FUSO_BRASILIA = ZoneInfo(NOME_FUSO_BRASILIA)
DATA_HORA_MINIMA = datetime.min.replace(tzinfo=timezone.utc)

FORMATO_DATA_HORA = "%d/%m/%Y %H:%M"
_FORMATOS_DATA_HORA_ANTIGOS = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M")


def converter_para_brasilia(valor):
    # RN18 - ver docs/01-escopo-e-regras.md
    if isinstance(valor, datetime):
        if valor.tzinfo is None:
            return valor.replace(tzinfo=FUSO_BRASILIA)
        return valor.astimezone(FUSO_BRASILIA)

    texto = str(valor or "").strip()
    if not texto:
        return None

    try:
        convertida = datetime.fromisoformat(texto)
    except ValueError:
        convertida = None

    if convertida is None:
        for formato in _FORMATOS_DATA_HORA_ANTIGOS:
            try:
                convertida = datetime.strptime(texto, formato)
                break
            except ValueError:
                continue

    if convertida is None:
        return None
    if convertida.tzinfo is None:
        return convertida.replace(tzinfo=FUSO_BRASILIA)
    return convertida.astimezone(FUSO_BRASILIA)


def formatar_data_hora_brasilia(valor):
    # RN18 - exibe qualquer data/hora registrada no horário de Brasília
    texto = str(valor or "").strip()
    convertida = converter_para_brasilia(texto)
    if convertida is None:
        return texto
    return convertida.strftime(FORMATO_DATA_HORA)
