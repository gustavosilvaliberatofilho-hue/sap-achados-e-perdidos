from src.domain.autenticacao import exigir_perfil_admin
from src.domain.consulta_historico import (
    MENSAGEM_SEM_RETIRADA,
    filtrar_itens_por_descricao,
    montar_alteracao,
    montar_item_com_historico,
    montar_retirada,
    ordenar_alteracoes,
    ordenar_itens_com_historico,
    ultima_alteracao,
)
from src.infrastructure.models import HistoricoAlteracao, Objeto, Retirada


def consultar_historico(id_objeto, perfil):
    # RN03, RN14 - o bloqueio acontece na aplicação, antes de ler qualquer dado
    exigir_perfil_admin(perfil)

    objeto = Objeto.objects.select_related("local").get(id_objeto=id_objeto)

    retiradas = [
        montar_retirada(
            matricula_retirante=retirada.matricula_retirante,
            matricula_usuario_sadi=retirada.usuario_sadi.matricula,
            nome_usuario_sadi=retirada.usuario_sadi.nome,
            data_hora_retirada=retirada.data_hora_retirada,
            status_solicitacao=retirada.solicitacao.status_solicitacao,
        )
        for retirada in Retirada.objects.filter(objeto_id=id_objeto).select_related(
            "solicitacao", "usuario_sadi"
        )
    ]

    alteracoes = [
        montar_alteracao(
            campo_alterado=alteracao.campo_alterado,
            valor_anterior=alteracao.valor_anterior,
            valor_novo=alteracao.valor_novo,
            matricula_usuario=alteracao.usuario.matricula,
            nome_usuario=alteracao.usuario.nome,
            data_hora=alteracao.data_hora,
            id_historico=alteracao.id_historico,
        )
        for alteracao in HistoricoAlteracao.objects.filter(objeto_id=id_objeto).select_related(
            "usuario"
        )
    ]

    return {
        # RN08, RN17 - a descrição detalhada entra apenas no contexto restrito ao ADMIN_SADI
        "item": {
            "id_objeto": objeto.id_objeto,
            "descricao": objeto.descricao,
            "observacoes": objeto.observacoes or "",
        },
        "retiradas": retiradas,
        "mensagem_sem_retirada": MENSAGEM_SEM_RETIRADA if not retiradas else "",
        "alteracoes": ordenar_alteracoes(alteracoes),
    }


def listar_itens_com_historico(perfil, termo=""):
    # RN03, RN14, RN16 - a lista restrita ao SADI só lê o histórico, sem alterá-lo
    exigir_perfil_admin(perfil)

    objetos = {}
    datas_por_objeto = {}
    alteracoes = HistoricoAlteracao.objects.filter(objeto__isnull=False).select_related("objeto")
    for alteracao in alteracoes:
        objeto = alteracao.objeto
        objetos[objeto.id_objeto] = objeto
        datas_por_objeto.setdefault(objeto.id_objeto, []).append(alteracao.data_hora)

    itens = [
        montar_item_com_historico(
            id_objeto=id_objeto,
            descricao=objeto.descricao,
            situacao=objeto.status_atual,
            data_hora_ultima_alteracao=ultima_alteracao(datas_por_objeto[id_objeto]),
        )
        for id_objeto, objeto in objetos.items()
    ]
    return ordenar_itens_com_historico(filtrar_itens_por_descricao(itens, termo))
