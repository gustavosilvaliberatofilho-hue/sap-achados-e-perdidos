from django.db import transaction
from django.utils import timezone

from src.application.registrar_objeto import confirmar_registro
from src.domain.alteracao_situacao import (
    SITUACAO_DISPONIVEL,
    SITUACAO_PENDENTE,
    alteracao_de_situacao,
    normalizar_situacao,
    validar_transicao,
)
from src.domain.autenticacao import exigir_perfil_admin
from src.infrastructure.models import HistoricoAlteracao, Objeto


def alterar_situacao(*, id_objeto: int, situacao_nova: str, id_usuario: int, perfil: str) -> Objeto:
    # RN03, RN09, RN10, RN16 - somente ADMIN_SADI e transições aprovadas
    exigir_perfil_admin(perfil)
    destino = normalizar_situacao(situacao_nova)

    with transaction.atomic():
        objeto = Objeto.objects.select_for_update().get(id_objeto=id_objeto)
        validar_transicao(objeto.status_atual, destino)

        if objeto.status_atual == SITUACAO_PENDENTE and destino == SITUACAO_DISPONIVEL:
            # RN05, RN09, RN16 - reaproveita o serviço de confirmação da F03,
            # sem caminho paralelo e sem segundo registro de auditoria
            return confirmar_registro(
                id_objeto=id_objeto,
                id_usuario=id_usuario,
                perfil=perfil,
            )

        origem = objeto.status_atual
        objeto.status_atual = destino
        objeto.save(update_fields=["status_atual"])

        alteracao = alteracao_de_situacao(
            id_objeto=objeto.id_objeto,
            id_usuario=id_usuario,
            situacao_anterior=origem,
            situacao_nova=destino,
            data_hora=timezone.now().isoformat(),
        )
        # RN16 - situação e histórico na mesma transação; se falhar, nada é gravado
        HistoricoAlteracao.objects.create(
            data_hora=alteracao.data_hora,
            campo_alterado=alteracao.campo_alterado,
            valor_anterior=alteracao.valor_anterior,
            valor_novo=alteracao.valor_novo,
            usuario_id=alteracao.id_usuario,
            objeto_id=alteracao.id_objeto,
        )
    return objeto
