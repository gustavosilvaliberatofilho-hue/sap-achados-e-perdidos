from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect

from src.domain.autenticacao import PermissaoNegada, exigir_perfil_admin


def login_obrigatorio(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        # RN01 - ver docs/01-escopo-e-regras.md
        if not request.user.is_authenticated:
            messages.error(request, "Entre no sistema para continuar.")
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return _wrapped


def admin_sadi_obrigatorio(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        # RN01 - ver docs/01-escopo-e-regras.md
        if not request.user.is_authenticated:
            messages.error(request, "Entre no sistema para continuar.")
            return redirect("login")
        try:
            # RN03 - ver docs/01-escopo-e-regras.md
            exigir_perfil_admin(request.user.perfil.nome)
        except PermissaoNegada as erro:
            messages.error(request, erro.mensagem)
            return redirect("inicio")
        return view_func(request, *args, **kwargs)

    return _wrapped
