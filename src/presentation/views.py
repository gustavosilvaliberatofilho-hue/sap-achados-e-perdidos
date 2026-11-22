from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from src.application.autenticacao import entrar, sair
from src.application.consulta_itens import buscar_itens, listar_itens, obter_detalhe_item
from src.application.registrar_objeto import (
    confirmar_registro,
    listar_registros_pendentes,
    registrar_objeto,
)
from src.domain.autenticacao import CredenciaisInvalidas, PermissaoNegada, UsuarioInativo
from src.domain.consulta_itens import permite_filtro_situacao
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
    return render(request, "consulta/detalhe_item.html", {"item": item})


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
