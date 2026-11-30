from urllib.parse import urlparse

from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from src.application.alteracao_situacao import alterar_situacao
from src.application.autenticacao import entrar, sair
from src.application.consulta_historico import consultar_historico, listar_itens_com_historico
from src.application.consulta_itens import buscar_itens, listar_itens, obter_detalhe_item
from src.application.devolucao import (
    obter_item_para_devolucao,
    preparar_devolucao,
    registrar_devolucao,
)
from src.application.editar_objeto import editar_objeto, obter_objeto_para_edicao
from src.application.registrar_objeto import (
    confirmar_registro,
    listar_registros_pendentes,
    registrar_objeto,
)
from src.domain.alteracao_situacao import (
    SITUACAO_RECUSADO,
    ErroAlteracaoSituacao,
    mensagem_sucesso_alteracao,
    normalizar_situacao,
    opcoes_situacao,
)
from src.domain.autenticacao import CredenciaisInvalidas, PermissaoNegada, UsuarioInativo
from src.domain.consulta_historico import (
    DESTINO_VOLTAR_GERAL,
    destino_voltar_historico,
    pode_consultar_historico,
)
from src.domain.consulta_itens import (
    permite_busca_por_local,
    permite_filtro_situacao,
    pode_ver_local,
    pode_ver_observacoes,
)
from src.domain.devolucao import (
    MENSAGEM_AVISO_CONFERENCIA,
    MENSAGEM_SUCESSO,
    ErroDevolucao,
    pode_registrar_devolucao,
)
from src.domain.edicao_objeto import (
    MENSAGEM_SUCESSO as MENSAGEM_SUCESSO_EDICAO,
    ErroEdicaoObjeto,
    formatar_data,
    pode_editar_objeto,
)
from src.domain.registro_objeto import ErroRegistroObjeto
from src.infrastructure.models import Local, Objeto

from .decorators import admin_sadi_obrigatorio, login_obrigatorio


def login_view(request):
    # RN01 - ver docs/01-escopo-e-regras.md
    if request.user.is_authenticated:
        return redirect("inicio")
    if request.method == "POST":
        matricula = request.POST.get("matricula", "").strip()
        senha = request.POST.get("senha", "")
        try:
            entrar(request, matricula, senha)
            return redirect("inicio")
        except (CredenciaisInvalidas, UsuarioInativo) as erro:
            messages.error(request, erro.mensagem)
    return render(request, "autenticacao/login.html")


@login_obrigatorio
def inicio_view(request):
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/inicio.html", {"perfil": request.user.perfil.nome})


@login_obrigatorio
def sair_view(request):
    # RN01 - ver docs/01-escopo-e-regras.md
    if request.method == "POST":
        sair(request)
    return redirect("login")


@login_obrigatorio
def consulta_itens_view(request):
    # RN01, RN03, RN05, RN06, RN07, RN10 - ver docs/01-escopo-e-regras.md
    perfil = request.user.perfil.nome
    termo = request.GET.get("q", "").strip()
    # RN03, RN06, RN07 - qualquer parâmetro "local" enviado pelo endereço é ignorado
    situacao = request.GET.get("situacao", "").strip().upper()
    local = request.GET.get("local", "").strip() if permite_busca_por_local(perfil) else ""
    if not permite_filtro_situacao(perfil):
        # RN03, RN07 - a comunidade não filtra por situação, nem pela URL
        situacao = ""
    if termo or situacao:
        itens = buscar_itens(termo=termo, situacao=situacao, perfil=perfil)
    else:
        itens = listar_itens(perfil)
    return render(
        request,
        "consulta/consulta_itens.html",
        {
            "itens": itens,
            "termo": termo,
            "situacao": situacao,
            "mostrar_filtro_situacao": permite_filtro_situacao(perfil),
            "mostrar_busca_por_local": permite_busca_por_local(perfil),
            "mostrar_local": pode_ver_local(perfil),
            "local": local,
            "locais": Local.objects.all(),
        },
    )


def _veio_de_registros_pendentes(request):
    if request.GET.get("origem") == "pendentes":
        return True
    if request.GET.get("next") == reverse("registros_pendentes"):
        return True
    referencia = urlparse(request.META.get("HTTP_REFERER", ""))
    if not referencia.path:
        return False
    return (
        not referencia.netloc or referencia.netloc == request.get_host()
    ) and referencia.path == reverse("registros_pendentes")


@login_obrigatorio
def detalhe_item_view(request, id_objeto):
    # RN01, RN03, RN08, RN17 - ver docs/01-escopo-e-regras.md
    perfil = request.user.perfil.nome
    get_object_or_404(Objeto, id_objeto=id_objeto)
    try:
        item = obter_detalhe_item(id_objeto, perfil)
    except PermissaoNegada as erro:
        # RN03, RN08 - detalhe de item não disponível é bloqueado para a comunidade
        messages.error(request, erro.mensagem)
        return redirect("inicio")
    opcoes = opcoes_situacao(item["status_atual"]) if perfil == "ADMIN_SADI" else ()
    voltar_pendentes = _veio_de_registros_pendentes(request)
    return render(
        request,
        "consulta/detalhe_item.html",
        {
            "item": item,
            "perfil": perfil,
            "voltar_url": (
                reverse("registros_pendentes") if voltar_pendentes else reverse("consulta_itens")
            ),
            "voltar_rotulo": "Registros pendentes" if voltar_pendentes else "Consulta",
            "mostrar_local": pode_ver_local(perfil),
            "mostrar_observacoes": pode_ver_observacoes(perfil),
            "mostrar_botao_devolucao": pode_registrar_devolucao(perfil, item["status_atual"]),
            "mostrar_botao_historico": pode_consultar_historico(perfil),
            "mostrar_botao_editar": pode_editar_objeto(perfil),
            "mostrar_botao_alterar_situacao": bool(opcoes),
            "opcoes_situacao": opcoes,
            "alerta_solicitado": item["alerta_solicitado"],
        },
    )


def _dados_edicao(request, id_objeto):
    # RN15, RN18 - o formulário abre com os dados atuais ou com o que foi enviado
    try:
        item = obter_objeto_para_edicao(id_objeto, request.user.perfil.nome)
    except Objeto.DoesNotExist as erro:
        raise Http404 from erro
    if request.method == "POST":
        item["descricao"] = request.POST.get("descricao", "")
        item["data_encontrado"] = request.POST.get("data_encontrado", "")
        item["data_formatada"] = formatar_data(item["data_encontrado"])
        item["observacoes"] = request.POST.get("observacoes", "")
    return item


@admin_sadi_obrigatorio
def editar_objeto_view(request, id_objeto):
    # RN01, RN03, RN04, RN15, RN16 - rota protegida, inclusive com endereço forçado
    item = _dados_edicao(request, id_objeto)
    if request.method == "POST":
        try:
            editar_objeto(
                id_objeto=id_objeto,
                descricao=request.POST.get("descricao", ""),
                data_encontrado=request.POST.get("data_encontrado", ""),
                observacoes=request.POST.get("observacoes", ""),
                arquivo_foto=request.FILES.get("foto"),
                id_usuario=request.user.id_usuario,
                perfil=request.user.perfil.nome,
            )
        except (ErroEdicaoObjeto, ErroRegistroObjeto) as erro:
            # RN04, RN18 - mensagem clara e nenhuma alteração gravada
            messages.error(request, erro.mensagem)
        else:
            messages.success(request, MENSAGEM_SUCESSO_EDICAO)
            return redirect("detalhe_item", id_objeto=id_objeto)
    return render(request, "registro/editar_objeto.html", {"item": item})


@admin_sadi_obrigatorio
def historico_geral_view(request):
    # RN01, RN03, RN14, RN16 - rota protegida e tela geral somente leitura
    termo = request.GET.get("q", "").strip()
    return render(
        request,
        "consulta/consulta_historico.html",
        {
            "itens": listar_itens_com_historico(request.user.perfil.nome, termo),
            "termo": termo,
        },
    )


def _url_voltar_historico(request, id_objeto):
    # RN14, RN18 - apenas o marcador conhecido define o destino; nunca usar valor bruto da URL
    if destino_voltar_historico(request.GET.get("origem")) == DESTINO_VOLTAR_GERAL:
        return reverse("consulta_historico_geral")
    return reverse("detalhe_item", args=[id_objeto])


@admin_sadi_obrigatorio
def historico_item_view(request, id_objeto):
    # RN01, RN03, RN14 - rota protegida no servidor, inclusive com endereço forçado
    try:
        historico = consultar_historico(id_objeto, request.user.perfil.nome)
    except Objeto.DoesNotExist as erro:
        raise Http404 from erro
    return render(
        request,
        "consulta/historico_item.html",
        {**historico, "voltar_url": _url_voltar_historico(request, id_objeto)},
    )


@login_obrigatorio
def registrar_objeto_view(request):
    # RN01, RN03, RN04, RN05, RN10, RN17 - ver docs/01-escopo-e-regras.md
    observacoes = ""
    if request.method == "POST":
        descricao = request.POST.get("descricao", "")
        data_encontrado = request.POST.get("data_encontrado", "")
        observacoes = request.POST.get("observacoes", "")
        try:
            id_local = int(request.POST.get("id_local") or 0) or None
        except (TypeError, ValueError):
            id_local = None
        try:
            registrar_objeto(
                descricao=descricao,
                data_encontrado=data_encontrado,
                id_local=id_local,
                id_usuario_cadastro=request.user.id_usuario,
                perfil=request.user.perfil.nome,
                arquivo_foto=request.FILES.get("foto"),
                observacoes=observacoes,
            )
            messages.success(
                request,
                "Objeto enviado. Ele aparecerá na lista depois da confirmação do SADI.",
            )
            return redirect("inicio")
        except ErroRegistroObjeto as erro:
            messages.error(request, erro.mensagem)
    return render(
        request,
        "registro/novo_registro.html",
        {
            "locais": Local.objects.order_by("nome"),
            "descricao": request.POST.get("descricao", ""),
            "data_encontrado": request.POST.get("data_encontrado", ""),
            "id_local": request.POST.get("id_local", ""),
            "observacoes": observacoes,
            "perfil": request.user.perfil.nome,
        },
    )


@admin_sadi_obrigatorio
def registros_pendentes_view(request):
    # RN01, RN03, RN05 - ver docs/01-escopo-e-regras.md
    return render(
        request,
        "registro/registros_pendentes.html",
        {"registros": listar_registros_pendentes()},
    )


@admin_sadi_obrigatorio
def confirmar_registro_view(request, id_objeto):
    # RN01, RN03, RN05, RN16 - ver docs/01-escopo-e-regras.md
    if request.method == "POST":
        try:
            confirmar_registro(
                id_objeto=id_objeto,
                id_usuario=request.user.id_usuario,
                perfil=request.user.perfil.nome,
            )
            messages.success(request, "Registro confirmado. O item está disponível.")
        except ErroRegistroObjeto as erro:
            messages.error(request, erro.mensagem)
    return redirect("registros_pendentes")


def _aplicar_alteracao_situacao(request, id_objeto, destino):
    # RN03, RN09, RN16 - único caminho de alteração, usado pelo detalhe e por pendentes
    objeto = get_object_or_404(Objeto, id_objeto=id_objeto)
    situacao_anterior = objeto.status_atual
    try:
        alterar_situacao(
            id_objeto=id_objeto,
            situacao_nova=destino,
            id_usuario=request.user.id_usuario,
            perfil=request.user.perfil.nome,
        )
    except (ErroAlteracaoSituacao, ErroRegistroObjeto) as erro:
        messages.error(request, erro.mensagem)
    else:
        messages.success(
            request,
            mensagem_sucesso_alteracao(situacao_anterior, normalizar_situacao(destino)),
        )


@admin_sadi_obrigatorio
def alterar_situacao_view(request, id_objeto, situacao_nova=""):
    # RN03, RN09, RN16 - rota protegida no servidor, não apenas no botão da tela
    destino = situacao_nova or request.POST.get("situacao", "") or request.GET.get("situacao", "")
    _aplicar_alteracao_situacao(request, id_objeto, destino)
    return redirect("detalhe_item", id_objeto=id_objeto)


@admin_sadi_obrigatorio
def recusar_registro_view(request, id_objeto):
    # RN03, RN05, RN09, RN16 - recusa reaproveita o serviço de situação da F05
    if request.method == "POST":
        _aplicar_alteracao_situacao(request, id_objeto, SITUACAO_RECUSADO)
    return redirect("registros_pendentes")


@admin_sadi_obrigatorio
def registrar_devolucao_view(request):
    # RN01, RN03 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/area_interna.html", {"titulo": "Registrar devolução"})


SESSAO_DEVOLUCAO = "devolucao_pendente"


def _item_devolucao_ou_404(id_objeto):
    try:
        return obter_item_para_devolucao(id_objeto)
    except Objeto.DoesNotExist as erro:
        raise Http404 from erro


def _matricula_pendente(request, id_objeto):
    pendente = request.session.get(SESSAO_DEVOLUCAO)
    if not pendente or pendente.get("id_objeto") != id_objeto:
        return ""
    return pendente.get("matricula", "")


@admin_sadi_obrigatorio
def formulario_devolucao_view(request, id_objeto):
    # RN01, RN03, RN11, RN12 - tela do SADI, aberta pelo detalhe do item
    item = _item_devolucao_ou_404(id_objeto)
    matricula = ""
    if request.method == "POST":
        matricula = request.POST.get("matricula", "")
        try:
            preparar_devolucao(id_objeto=id_objeto, matricula=matricula)
        except ErroDevolucao as erro:
            messages.error(request, erro.mensagem)
        else:
            request.session[SESSAO_DEVOLUCAO] = {
                "id_objeto": id_objeto,
                "matricula": matricula.strip(),
            }
            return redirect("confirmar_devolucao", id_objeto=id_objeto)
    return render(
        request,
        "devolucao/formulario_devolucao.html",
        {"item": item, "matricula": matricula, "aviso": MENSAGEM_AVISO_CONFERENCIA},
    )


@admin_sadi_obrigatorio
def confirmar_devolucao_view(request, id_objeto):
    # RN03, RN11, RN12 - confirmação humana antes de gravar a devolução
    matricula = _matricula_pendente(request, id_objeto)
    if not matricula:
        return redirect("formulario_devolucao", id_objeto=id_objeto)
    if request.method == "POST":
        try:
            registrar_devolucao(
                id_objeto=id_objeto,
                matricula=matricula,
                perfil=request.user.perfil.nome,
                id_usuario_sadi=request.user.id_usuario,
            )
        except ErroDevolucao as erro:
            request.session.pop(SESSAO_DEVOLUCAO, None)
            messages.error(request, erro.mensagem)
            return redirect("formulario_devolucao", id_objeto=id_objeto)
        request.session.pop(SESSAO_DEVOLUCAO, None)
        messages.success(request, MENSAGEM_SUCESSO)
        return redirect("devolucao_concluida", id_objeto=id_objeto)
    item = _item_devolucao_ou_404(id_objeto)
    return render(
        request,
        "devolucao/confirmar_devolucao.html",
        {"item": item, "matricula": matricula, "aviso": MENSAGEM_AVISO_CONFERENCIA},
    )


@admin_sadi_obrigatorio
def devolucao_concluida_view(request, id_objeto):
    # RN11, RN12, RN16 - confirma a conferência feita pelo servidor do SADI
    item = _item_devolucao_ou_404(id_objeto)
    return render(
        request,
        "devolucao/devolucao_concluida.html",
        {"item": item, "aviso": MENSAGEM_AVISO_CONFERENCIA},
    )
