from django.db import transaction
from django.utils import timezone

from src.domain.autenticacao import exigir_perfil_admin
from src.domain.registro_objeto import (
    SITUACAO_DISPONIVEL,
    SITUACAO_PENDENTE,
    FotoObrigatoria,
    RegistroNaoPendente,
    alteracoes_da_confirmacao,
    id_validador_inicial,
    pode_confirmar_registro,
    pode_preencher_observacoes,
    situacao_inicial,
    validar_campos_obrigatorios,
    validar_tamanho_nome_objeto,
)
from src.infrastructure.armazenamento import salvar_foto
from src.infrastructure.models import HistoricoAlteracao, Local, Midia, Objeto


def registrar_objeto(
    *,
    descricao: str,
    data_encontrado: str,
    id_local: int | None,
    id_usuario_cadastro: int,
    perfil: str,
    arquivo_foto,
    observacoes: str | None = "",
) -> Objeto:
    # RN03, RN04, RN05, RN10, RN17 - ver docs/01-escopo-e-regras.md
    descricao = (descricao or "").strip()
    data_encontrado = (data_encontrado or "").strip()
    # RN04, RN17 - ambos os perfis preenchem; a leitura permanece restrita ao SADI
    observacoes = (observacoes or "").strip() if pode_preencher_observacoes(perfil) else ""
    locais_cadastrados = list(Local.objects.values_list("id_local", flat=True))
    validar_campos_obrigatorios(descricao, data_encontrado, id_local, locais_cadastrados)
    # RN04 - o nome do objeto aceita no máximo 150 caracteres
    validar_tamanho_nome_objeto(descricao)

    if arquivo_foto is None or not getattr(arquivo_foto, "name", ""):
        # RN04 - ver docs/01-escopo-e-regras.md
        raise FotoObrigatoria()

    agora = timezone.now().isoformat()
    with transaction.atomic():
        objeto = Objeto.objects.create(
            descricao=descricao,
            observacoes=observacoes,
            data_encontrado=data_encontrado,
            local_id=id_local,
            usuario_cadastro_id=id_usuario_cadastro,
            status_atual=situacao_inicial(perfil),
            usuario_validador_id=id_validador_inicial(perfil, id_usuario_cadastro),
            criado_em=agora,
        )
        caminho_foto = salvar_foto(arquivo_foto)
        Midia.objects.create(
            objeto=objeto,
            tipo_midia="FOTO",
            caminho_arquivo=caminho_foto,
            data_envio=agora,
        )
    return objeto


def listar_registros_pendentes():
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    objetos = (
        Objeto.objects.filter(status_atual=SITUACAO_PENDENTE)
        .select_related("local")
        .prefetch_related("midias")
        .order_by("criado_em", "id_objeto")
    )
    registros = []
    for objeto in objetos:
        foto = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
        registros.append(
            {
                "id_objeto": objeto.id_objeto,
                "descricao": objeto.descricao,
                # RN17 - os detalhes são exibidos apenas na tela restrita ao ADMIN_SADI
                "observacoes": objeto.observacoes or "",
                "local_nome": objeto.local.nome,
                "data_encontrado": objeto.data_encontrado,
                "foto": foto.caminho_arquivo if foto else "",
            }
        )
    return registros


def confirmar_registro(*, id_objeto: int, id_usuario: int, perfil: str) -> Objeto:
    # RN03, RN05, RN10 - ver docs/01-escopo-e-regras.md
    exigir_perfil_admin(perfil)
    with transaction.atomic():
        objeto = Objeto.objects.select_for_update().get(id_objeto=id_objeto)
        if not pode_confirmar_registro(perfil, objeto.status_atual):
            # RN05, RN10 - ver docs/01-escopo-e-regras.md
            raise RegistroNaoPendente()

        situacao_anterior = objeto.status_atual
        objeto.status_atual = SITUACAO_DISPONIVEL
        objeto.usuario_validador_id = id_usuario
        objeto.save(update_fields=["status_atual", "usuario_validador"])

        agora = timezone.now().isoformat()
        for alteracao in alteracoes_da_confirmacao(
            id_objeto=objeto.id_objeto,
            id_usuario=id_usuario,
            situacao_anterior=situacao_anterior,
            data_hora=agora,
        ):
            # RN16 - a auditoria só é gravada, nunca alterada ou apagada
            HistoricoAlteracao.objects.create(
                data_hora=alteracao.data_hora,
                campo_alterado=alteracao.campo_alterado,
                valor_anterior=alteracao.valor_anterior,
                valor_novo=alteracao.valor_novo,
                usuario_id=alteracao.id_usuario,
                objeto_id=alteracao.id_objeto,
            )
    return objeto
