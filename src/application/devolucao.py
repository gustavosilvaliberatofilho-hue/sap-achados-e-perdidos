from django.db import transaction
from django.utils import timezone

from src.domain.autenticacao import exigir_perfil_admin
from src.domain.devolucao import (
    STATUS_SOLICITACAO_CONCLUIDA,
    SITUACAO_RETIRADO,
    alteracoes_da_devolucao,
    validar_matricula_cadastrada,
    validar_matricula_obrigatoria,
    validar_situacao_para_devolucao,
)
from src.infrastructure.models import (
    HistoricoAlteracao,
    Objeto,
    Retirada,
    SolicitacaoRetirada,
    Usuario,
)


def obter_item_para_devolucao(id_objeto):
    # RN08, RN11 - reaproveita os dados usados na tela de detalhe de F02
    objeto = Objeto.objects.select_related("local").prefetch_related("midias").get(id_objeto=id_objeto)
    midia = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
    return {
        "id_objeto": objeto.id_objeto,
        "descricao": objeto.descricao,
        # RN08, RN17 - a descrição detalhada aparece somente nas telas do ADMIN_SADI
        "observacoes": objeto.observacoes or "",
        "local_nome": objeto.local.nome,
        "data_encontrado": objeto.data_encontrado,
        "status_atual": objeto.status_atual,
        "foto": midia.caminho_arquivo if midia else "",
    }


def _usuario_da_matricula(matricula):
    # RN11 - ver docs/01-escopo-e-regras.md
    usuario = Usuario.objects.filter(matricula=matricula).first()
    matriculas = [usuario.matricula] if usuario else []
    validar_matricula_cadastrada(matricula, matriculas)
    return usuario


def preparar_devolucao(*, id_objeto, matricula):
    # RN11, RN12 - valida os dados antes de pedir a confirmação do servidor
    matricula = (matricula or "").strip()
    validar_matricula_obrigatoria(matricula)
    item = obter_item_para_devolucao(id_objeto)
    validar_situacao_para_devolucao(item["status_atual"])
    usuario = _usuario_da_matricula(matricula)
    return {**item, "matricula": matricula, "id_usuario_solicitando": usuario.id_usuario}


def registrar_devolucao(*, id_objeto, matricula, perfil, id_usuario_sadi) -> Retirada:
    # RN03, RN11, RN12 - exclusivo do ADMIN_SADI; a conferência do dono é humana
    exigir_perfil_admin(perfil)
    matricula = (matricula or "").strip()
    validar_matricula_obrigatoria(matricula)

    with transaction.atomic():
        objeto = Objeto.objects.select_for_update().get(id_objeto=id_objeto)
        validar_situacao_para_devolucao(objeto.status_atual)
        usuario = _usuario_da_matricula(matricula)
        situacao_anterior = objeto.status_atual
        agora = timezone.now().isoformat()

        solicitacao = SolicitacaoRetirada.objects.create(
            data_solicitacao=agora,
            status_solicitacao=STATUS_SOLICITACAO_CONCLUIDA,
            objeto_id=objeto.id_objeto,
            usuario_solicitando_id=usuario.id_usuario,
            usuario_analista_id=id_usuario_sadi,
        )
        retirada = Retirada.objects.create(
            data_hora_retirada=agora,
            solicitacao_id=solicitacao.id_solicitacao,
            objeto_id=objeto.id_objeto,
            matricula_retirante=matricula,
            usuario_sadi_id=id_usuario_sadi,
        )

        objeto.status_atual = SITUACAO_RETIRADO
        objeto.save(update_fields=["status_atual"])

        for alteracao in alteracoes_da_devolucao(
            id_objeto=objeto.id_objeto,
            id_retirada=retirada.id_retirada,
            matricula=matricula,
            situacao_anterior=situacao_anterior,
            id_usuario=id_usuario_sadi,
            data_hora=agora,
        ):
            # RN16 - a auditoria é gravada na mesma transação e nunca é apagada
            HistoricoAlteracao.objects.create(
                data_hora=alteracao.data_hora,
                campo_alterado=alteracao.campo_alterado,
                valor_anterior=alteracao.valor_anterior,
                valor_novo=alteracao.valor_novo,
                usuario_id=alteracao.id_usuario,
                objeto_id=alteracao.id_objeto,
                id_retirada=alteracao.id_retirada,
            )
    return retirada
