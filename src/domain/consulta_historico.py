from src.domain.autenticacao import usuario_pode_acessar_acao_administrativa
from src.shared.fuso_horario import (
    DATA_HORA_MINIMA,
    FORMATO_DATA_HORA,
    converter_para_brasilia,
    formatar_data_hora_brasilia,
)

MENSAGEM_SEM_RETIRADA = "Nenhuma retirada registrada para este item."
ORIGEM_HISTORICO_GERAL = "historico"
DESTINO_VOLTAR_GERAL = "geral"
DESTINO_VOLTAR_DETALHE = "detalhe"


def destino_voltar_historico(origem: str | None) -> str:
    # RN14, RN18 - só o marcador exato da tela geral volta para a lista
    texto = (origem or "").strip()
    return DESTINO_VOLTAR_GERAL if texto == ORIGEM_HISTORICO_GERAL else DESTINO_VOLTAR_DETALHE


def pode_consultar_historico(perfil: str | None) -> bool:
    # RN03, RN14 - consultar histórico é ação exclusiva do ADMIN_SADI
    return usuario_pode_acessar_acao_administrativa(perfil or "")


def _como_data_hora(valor: str | None):
    # RN16, RN18 - datas com ou sem fuso viram objetos comparáveis em Brasília
    return converter_para_brasilia(valor)


def formatar_data_hora(valor: str | None) -> str:
    # RN13, RN16, RN18 - a data/hora do contrato aparece em formato legível
    return formatar_data_hora_brasilia(valor)


def montar_retirada(
    matricula_retirante: str,
    matricula_usuario_sadi: str,
    nome_usuario_sadi: str,
    data_hora_retirada: str,
    status_solicitacao: str,
) -> dict:
    # RN13, RN14 - somente os campos do contrato são expostos à tela
    return {
        "matricula_retirante": matricula_retirante,
        "id_usuario_sadi": matricula_usuario_sadi,
        "nome_usuario_sadi": nome_usuario_sadi,
        "data_hora_retirada": formatar_data_hora(data_hora_retirada),
        "status_solicitacao": status_solicitacao,
    }


def montar_alteracao(
    campo_alterado: str,
    valor_anterior: str | None,
    valor_novo: str | None,
    matricula_usuario: str,
    nome_usuario: str,
    data_hora: str,
    id_historico: int = 0,
) -> dict:
    # RN16 - quem mudou, quando e o que mudou, sem expor ação de edição
    return {
        "campo_alterado": campo_alterado,
        "valor_anterior": valor_anterior or "",
        "valor_novo": valor_novo or "",
        "id_usuario": matricula_usuario,
        "nome_usuario": nome_usuario,
        "data_hora": formatar_data_hora(data_hora),
        "id_historico": id_historico,
    }


def ordenar_alteracoes(alteracoes):
    # RN16 - a trilha aparece da mais recente para a mais antiga
    def chave(alteracao):
        data = _como_data_hora(alteracao.get("data_hora")) or DATA_HORA_MINIMA
        return data, alteracao.get("id_historico") or 0

    return sorted(alteracoes, key=chave, reverse=True)


def ultima_alteracao(datas_hora):
    # RN16 - a data da última alteração representa a modificação mais recente do item
    datas = [(_como_data_hora(valor), valor) for valor in datas_hora]
    if not datas:
        return ""
    return max(datas, key=lambda par: par[0] or DATA_HORA_MINIMA)[1]


def montar_item_com_historico(id_objeto, descricao, situacao, data_hora_ultima_alteracao):
    # RN14, RN16 - item da lista geral, em qualquer situação, com a última modificação
    return {
        "id_objeto": id_objeto,
        "descricao": descricao,
        "situacao": situacao,
        "data_hora_ultima_alteracao": formatar_data_hora(data_hora_ultima_alteracao),
    }


def filtrar_itens_por_descricao(itens, termo):
    # RN14, RN18 - a pesquisa usa o nome/descrição do objeto
    texto = (termo or "").strip().casefold()
    if not texto:
        return list(itens)
    return [item for item in itens if texto in (item.get("descricao") or "").casefold()]


def ordenar_itens_com_historico(itens):
    # RN16 - a lista geral vai da modificação mais recente para a mais antiga
    def chave(item):
        data = _como_data_hora(item.get("data_hora_ultima_alteracao")) or DATA_HORA_MINIMA
        return data, item.get("id_objeto") or 0

    return sorted(itens, key=chave, reverse=True)
