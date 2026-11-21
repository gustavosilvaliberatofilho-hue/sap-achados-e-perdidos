from django.contrib.auth import authenticate, login, logout

from src.domain.autenticacao import (
    CredenciaisInvalidas,
    ResultadoAutenticacao,
    UsuarioInativo,
)


def entrar(request, matricula: str, senha: str) -> ResultadoAutenticacao:
    # RN01 - ver docs/01-escopo-e-regras.md
    usuario = authenticate(request, username=matricula, password=senha)
    if usuario is None:
        from src.infrastructure.models import Usuario

        existente = Usuario.objects.filter(matricula=matricula).first()
        if existente and not existente.is_active and existente.check_password(senha):
            # RN01 - ver docs/01-escopo-e-regras.md
            raise UsuarioInativo()
        raise CredenciaisInvalidas()
    if not usuario.is_active:
        # RN01 - ver docs/01-escopo-e-regras.md
        raise UsuarioInativo()
    login(request, usuario)
    # RN02 - ver docs/01-escopo-e-regras.md
    return ResultadoAutenticacao(matricula=usuario.matricula, perfil=usuario.perfil.nome)


def sair(request) -> None:
    # RN01 - ver docs/01-escopo-e-regras.md
    logout(request)
