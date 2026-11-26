from django.db import transaction
from django.utils import timezone

from src.domain.autenticacao import exigir_perfil_admin
from src.domain.edicao_objeto import (
    comparar_campos,
    formatar_data,
    validar_dados_edicao,
)
from src.domain.registro_objeto import FotoObrigatoria
from src.infrastructure.armazenamento import salvar_foto
from src.infrastructure.models import HistoricoAlteracao, Objeto


def _foto_atual(objeto):
    # RN04, RN15 - uma foto já cadastrada é mantida quando não há nova imagem
    midia = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
    return midia, midia.caminho_arquivo if midia else ""


def obter_objeto_para_edicao(id_objeto, perfil):
    # RN03, RN15 - a permissão é verificada antes de qualquer leitura dos dados
    exigir_perfil_admin(perfil)
    objeto = Objeto.objects.select_related("local").prefetch_related("midias").get(id_objeto=id_objeto)
    _, caminho_arquivo = _foto_atual(objeto)
    return {
        "id_objeto": objeto.id_objeto,
        "descricao": objeto.descricao,
        "id_local": objeto.local_id,
        "local_nome": objeto.local.nome,
        "data_encontrado": objeto.data_encontrado,
        "data_formatada": formatar_data(objeto.data_encontrado),
        "observacoes": objeto.observacoes or "",
        "caminho_arquivo": caminho_arquivo,
    }


def editar_objeto(
    *,
    id_objeto: int,
    descricao: str,
    data_encontrado: str,
    observacoes: str,
    arquivo_foto,
    id_usuario: int,
    perfil: str,
) -> Objeto:
    # RN03, RN15 - somente o ADMIN_SADI corrige ou complementa o objeto
    exigir_perfil_admin(perfil)

    descricao = (descricao or "").strip()
    data_encontrado = (data_encontrado or "").strip()
    observacoes = (observacoes or "").strip()
    # RN04, RN15, RN18 - a edição valida nome do objeto e data; o local é preservado
    validar_dados_edicao(descricao, data_encontrado)

    with transaction.atomic():
        objeto = Objeto.objects.select_for_update().select_related("local").get(id_objeto=id_objeto)
        midia, caminho_anterior = _foto_atual(objeto)

        if arquivo_foto is not None and getattr(arquivo_foto, "name", ""):
            # RN04, RN15 - a nova imagem passa pelo mesmo tratamento da F03
            caminho_novo = salvar_foto(arquivo_foto)
        else:
            # RN04, RN16 - sem nova imagem, o caminho atual é mantido
            caminho_novo = caminho_anterior
        if not caminho_novo:
            # RN04 - o objeto nunca fica sem foto
            raise FotoObrigatoria()

        agora = timezone.now().isoformat()
        # RN04, RN15 - o local cadastrado não entra na comparação nem na atualização
        alteracoes = comparar_campos(
            desatualizado={
                "descricao": objeto.descricao,
                "data_encontrado": objeto.data_encontrado,
                "observacoes": objeto.observacoes or "",
                "caminho_arquivo": caminho_anterior,
            },
            novo={
                "descricao": descricao,
                "data_encontrado": data_encontrado,
                "observacoes": observacoes,
                "caminho_arquivo": caminho_novo,
            },
            id_usuario=id_usuario,
            id_objeto=objeto.id_objeto,
            data_hora=agora,
        )
        campos_alterados = {alteracao.campo_alterado for alteracao in alteracoes}

        # RN09, RN10, RN11, RN15 - situação, validador, cadastro, criado_em e retiradas ficam intactos
        campos_objeto = []
        if "descricao" in campos_alterados:
            objeto.descricao = descricao
            campos_objeto.append("descricao")
        if "data_encontrado" in campos_alterados:
            objeto.data_encontrado = data_encontrado
            campos_objeto.append("data_encontrado")
        if "observacoes" in campos_alterados:
            objeto.observacoes = observacoes
            campos_objeto.append("observacoes")
        if campos_objeto:
            objeto.save(update_fields=campos_objeto)

        if "caminho_arquivo" in campos_alterados:
            # RN04, RN15, RN16 - a mídia existente passa a apontar para a nova imagem
            midia.caminho_arquivo = caminho_novo
            midia.data_envio = agora
            midia.save(update_fields=["caminho_arquivo", "data_envio"])

        for alteracao in alteracoes:
            # RN16 - objeto e auditoria na mesma transação; se falhar, nada é confirmado
            HistoricoAlteracao.objects.create(
                data_hora=alteracao.data_hora,
                campo_alterado=alteracao.campo_alterado,
                valor_anterior=alteracao.valor_anterior,
                valor_novo=alteracao.valor_novo,
                usuario_id=alteracao.id_usuario,
                objeto_id=alteracao.id_objeto,
            )
    return objeto
