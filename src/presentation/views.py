from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from src.application.autenticacao import entrar, sair
from src.application.consulta_itens import buscar_itens, listar_itens, obter_detalhe_item
from src.application.devolucao import (
    obter_item_para_devolucao,
    preparar_devolucao,
    registrar_devolucao,
)
from src.application.registrar_objeto import (
    confirmar_registro,
    listar_registros_pendentes,
    registrar_objeto,
)
from src.domain.autenticacao import CredenciaisInvalidas, PermissaoNegada, UsuarioInativo
from src.domain.consulta_itens import permite_filtro_situacao
from src.domain.devolucao import (
    MENSAGEM_AVISO_CONFERENCIA,
    MENSAGEM_SUCESSO,
    ErroDevolucao,
    pode_registrar_devolucao,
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
    situacao = request.GET.get("situacao", "").strip().upper()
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
        },
    )


@login_obrigatorio
def detalhe_item_view(request, id_objeto):
    # RN01, RN03, RN08 - ver docs/01-escopo-e-regras.md
    perfil = request.user.perfil.nome
    get_object_or_404(Objeto, id_objeto=id_objeto)
    try:
        item = obter_detalhe_item(id_objeto, perfil)
    except PermissaoNegada as erro:
        # RN03, RN08 - detalhe de item não disponível é bloqueado para a comunidade
        messages.error(request, erro.mensagem)
        return redirect("inicio")
    return render(
        request,
        "consulta/detalhe_item.html",
        {
            "item": item,
            "perfil": perfil,
            "mostrar_botao_devolucao": pode_registrar_devolucao(perfil, item["status_atual"]),
        },
    )


@login_obrigatorio
def registrar_objeto_view(request):
    # RN01, RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
    if request.method == "POST":
        descricao = request.POST.get("descricao", "")
        data_encontrado = request.POST.get("data_encontrado", "")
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
