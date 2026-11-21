from dataclasses import dataclass


class ErroAutenticacao(Exception):
    pass


class CredenciaisInvalidas(ErroAutenticacao):
    # RN01 - ver docs/01-escopo-e-regras.md
    mensagem = "Matrícula ou senha inválidos."


class UsuarioInativo(ErroAutenticacao):
    # RN01 - ver docs/01-escopo-e-regras.md
    mensagem = "Usuário inativo."


class PermissaoNegada(ErroAutenticacao):
    # RN03 - ver docs/01-escopo-e-regras.md
    mensagem = "Você não tem permissão para acessar esta tela."


@dataclass(frozen=True)
class ResultadoAutenticacao:
    matricula: str
    perfil: str


PERFIS_ATIVOS = ("COMUNIDADE", "ADMIN_SADI")


def validar_credenciais(usuario_ativo: bool, senha_correta: bool) -> None:
    # RN01 - ver docs/01-escopo-e-regras.md
    if not senha_correta:
        raise CredenciaisInvalidas()
    if not usuario_ativo:
        raise UsuarioInativo()


def autenticar_usuario(usuario_encontrado: bool, usuario_ativo: bool, senha_correta: bool, perfil: str) -> ResultadoAutenticacao:
    # RN01 - ver docs/01-escopo-e-regras.md
    if not usuario_encontrado or not senha_correta:
        raise CredenciaisInvalidas()
    if not usuario_ativo:
        raise UsuarioInativo()
    # RN02 - ver docs/01-escopo-e-regras.md
    if perfil not in PERFIS_ATIVOS:
        raise CredenciaisInvalidas()
    return ResultadoAutenticacao(matricula="", perfil=perfil)


def usuario_pode_acessar_acao_administrativa(perfil: str) -> bool:
    # RN03 - ver docs/01-escopo-e-regras.md
    return perfil == "ADMIN_SADI"


def exigir_perfil_admin(perfil: str) -> None:
    # RN03 - ver docs/01-escopo-e-regras.md
    if not usuario_pode_acessar_acao_administrativa(perfil):
        raise PermissaoNegada()
