from dataclasses import dataclass
from datetime import datetime, timezone as datetime_timezone

from src.domain.registro_objeto import SITUACAO_DISPONIVEL, SITUACAO_PENDENTE

SITUACAO_SOLICITADO = "SOLICITADO"
SITUACAO_RETIRADO = "RETIRADO"
SITUACAO_RECUSADO = "RECUSADO"

PRAZO_DIAS = 14
MENSAGEM_TRANSICAO_INVALIDA = "Esta situação não pode ser alterada por esta tela."
MENSAGEM_PRAZO_VENCIDO = "Prazo de 14 dias vencido"

TRANSICOES_PERMITIDAS = {
    SITUACAO_PENDENTE: (SITUACAO_DISPONIVEL, SITUACAO_RECUSADO),
    SITUACAO_DISPONIVEL: (SITUACAO_SOLICITADO,),
    SITUACAO_SOLICITADO: (SITUACAO_DISPONIVEL,),
    SITUACAO_RETIRADO: (),
    SITUACAO_RECUSADO: (),
}

ROTULOS_SITUACAO = {
    SITUACAO_DISPONIVEL: "Disponível",
    SITUACAO_SOLICITADO: "Solicitado",
    SITUACAO_RECUSADO: "Recusado",
}


class ErroAlteracaoSituacao(Exception):
    mensagem = MENSAGEM_TRANSICAO_INVALIDA


class TransicaoInvalida(ErroAlteracaoSituacao):
    # RN09, RN10 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_TRANSICAO_INVALIDA


@dataclass(frozen=True)
class OpcaoSituacao:
    valor: str
    rotulo: str


@dataclass(frozen=True)
class AlteracaoSituacao:
    campo_alterado: str
    valor_anterior: str
    valor_novo: str
    id_usuario: int
    id_objeto: int
    data_hora: str


def normalizar_situacao(situacao: str) -> str:
    return (situacao or "").strip().upper()


def pode_alterar_situacao(situacao_atual: str, situacao_nova: str) -> bool:
    # RN09, RN10 - ver docs/01-escopo-e-regras.md
    destino = normalizar_situacao(situacao_nova)
    return destino in TRANSICOES_PERMITIDAS.get(normalizar_situacao(situacao_atual), ())


def validar_transicao(situacao_atual: str, situacao_nova: str) -> None:
    # RN09, RN10 - transições fechadas, inclusive contra requisições forçadas
    if not pode_alterar_situacao(situacao_atual, situacao_nova):
        raise TransicaoInvalida()


def opcoes_situacao(situacao_atual: str) -> tuple[OpcaoSituacao, ...]:
    # RN09 - ver docs/01-escopo-e-regras.md
    destinos = TRANSICOES_PERMITIDAS.get(normalizar_situacao(situacao_atual), ())
    return tuple(OpcaoSituacao(destino, ROTULOS_SITUACAO[destino]) for destino in destinos)


def alteracao_de_situacao(
    id_objeto: int,
    id_usuario: int,
    situacao_anterior: str,
    situacao_nova: str,
    data_hora: str,
) -> AlteracaoSituacao:
    # RN16 - ver docs/01-escopo-e-regras.md
    return AlteracaoSituacao(
        campo_alterado="status_atual",
        valor_anterior=situacao_anterior,
        valor_novo=situacao_nova,
        id_usuario=id_usuario,
        id_objeto=id_objeto,
        data_hora=data_hora,
    )


def mensagem_sucesso_alteracao(situacao_anterior: str, situacao_nova: str) -> str:
    # RN05, RN09, RN10 - ver docs/01-escopo-e-regras.md
    if situacao_anterior == SITUACAO_PENDENTE and situacao_nova == SITUACAO_DISPONIVEL:
        return "Registro confirmado. O item está disponível."
    if situacao_anterior == SITUACAO_PENDENTE and situacao_nova == SITUACAO_RECUSADO:
        return "Registro recusado."
    return "Situação atualizada com sucesso."


def _momento_de(data_hora: str | None):
    texto = (data_hora or "").strip()
    if not texto:
        return None
    if texto.endswith("Z"):
        texto = f"{texto[:-1]}+00:00"
    try:
        momento = datetime.fromisoformat(texto)
    except ValueError:
        return None
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=datetime_timezone.utc)
    return momento


def ultima_data_solicitacao(historicos) -> datetime | None:
    # RN10 - X vem somente do último histórico que passou a situação para SOLICITADO
    momentos = []
    for historico in historicos:
        if getattr(historico, "campo_alterado", None) != "status_atual":
            continue
        if getattr(historico, "valor_novo", None) != SITUACAO_SOLICITADO:
            continue
        momento = _momento_de(getattr(historico, "data_hora", None))
        if momento is not None:
            momentos.append(momento)
    return max(momentos) if momentos else None


def dias_desde(momento: datetime | None, agora: datetime) -> int | None:
    if momento is None:
        return None
    if agora.tzinfo is None:
        agora = agora.replace(tzinfo=datetime_timezone.utc)
    return max((agora - momento).days, 0)


def dias_solicitado(historicos, agora: datetime) -> int | None:
    # RN10 - contagem informativa, sem rotina automática
    return dias_desde(ultima_data_solicitacao(historicos), agora)


def alerta_solicitado(situacao_atual: str, dias: int | None) -> dict:
    # RN10 - texto e prazo vencido, nunca apenas cor
    if normalizar_situacao(situacao_atual) != SITUACAO_SOLICITADO or dias is None:
        return {
            "mostrar": False,
            "texto": "",
            "texto_dias": "",
            "texto_prazo": "",
            "prazo_vencido": False,
        }
    texto_dias = f"Solicitado há {dias} dias"
    prazo_vencido = dias > PRAZO_DIAS
    texto_prazo = MENSAGEM_PRAZO_VENCIDO if prazo_vencido else ""
    texto = f"{texto_dias} - {texto_prazo}" if texto_prazo else texto_dias
    return {
        "mostrar": True,
        "texto": texto,
        "texto_dias": texto_dias,
        "texto_prazo": texto_prazo,
        "prazo_vencido": prazo_vencido,
    }
