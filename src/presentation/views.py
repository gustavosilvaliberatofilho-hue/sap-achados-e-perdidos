from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from src.application.autenticacao import entrar, sair
from src.application.consulta_itens import buscar_itens, listar_disponiveis, obter_detalhe_item
from src.domain.autenticacao import CredenciaisInvalidas, UsuarioInativo
from src.infrastructure.models import Objeto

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
    # RN01, RN05, RN06, RN07, RN10 - ver docs/01-escopo-e-regras.md
    termo = request.GET.get("q", "").strip()
    situacao = request.GET.get("situacao", "").strip().upper()
    if termo or situacao:
        itens = buscar_itens(termo=termo, situacao=situacao)
    else:
        itens = listar_disponiveis()
    return render(
        request,
        "consulta/consulta_itens.html",
        {"itens": itens, "termo": termo, "situacao": situacao},
    )


@login_obrigatorio
def detalhe_item_view(request, id_objeto):
    # RN01, RN08 - ver docs/01-escopo-e-regras.md
    get_object_or_404(Objeto, id_objeto=id_objeto)
    item = obter_detalhe_item(id_objeto)
    return render(request, "consulta/detalhe_item.html", {"item": item})


@login_obrigatorio
def registrar_objeto_view(request):
    # RN01 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/area_interna.html", {"titulo": "Registrar objeto"})


@admin_sadi_obrigatorio
def registrar_devolucao_view(request):
    # RN01, RN03 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/area_interna.html", {"titulo": "Registrar devolução"})
