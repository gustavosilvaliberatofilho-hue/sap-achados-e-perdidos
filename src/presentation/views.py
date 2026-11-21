from django.contrib import messages
from django.shortcuts import redirect, render

from src.application.autenticacao import entrar, sair
from src.domain.autenticacao import CredenciaisInvalidas, UsuarioInativo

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
def registrar_objeto_view(request):
    # RN01 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/area_interna.html", {"titulo": "Registrar objeto"})


@admin_sadi_obrigatorio
def registrar_devolucao_view(request):
    # RN01, RN03 - ver docs/01-escopo-e-regras.md
    return render(request, "autenticacao/area_interna.html", {"titulo": "Registrar devolução"})
