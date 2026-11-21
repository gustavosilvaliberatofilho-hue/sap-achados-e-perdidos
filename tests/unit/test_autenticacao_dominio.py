import pytest

from src.domain.autenticacao import (
    CredenciaisInvalidas,
    PermissaoNegada,
    UsuarioInativo,
    autenticar_usuario,
    exigir_perfil_admin,
    validar_credenciais,
)


def test_validar_credenciais_senha_incorreta():
    # RN01 - ver docs/01-escopo-e-regras.md
    with pytest.raises(CredenciaisInvalidas):
        validar_credenciais(usuario_ativo=True, senha_correta=False)


def test_validar_credenciais_usuario_inativo():
    # RN01 - ver docs/01-escopo-e-regras.md
    with pytest.raises(UsuarioInativo):
        validar_credenciais(usuario_ativo=False, senha_correta=True)


def test_autenticar_usuario_comunidade():
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    resultado = autenticar_usuario(True, True, True, "COMUNIDADE")
    assert resultado.perfil == "COMUNIDADE"


def test_autenticar_usuario_admin_sadi():
    # RN01, RN02 - ver docs/01-escopo-e-regras.md
    resultado = autenticar_usuario(True, True, True, "ADMIN_SADI")
    assert resultado.perfil == "ADMIN_SADI"


def test_autenticar_usuario_inexistente():
    # RN01 - ver docs/01-escopo-e-regras.md
    with pytest.raises(CredenciaisInvalidas):
        autenticar_usuario(False, False, False, "COMUNIDADE")


def test_autenticar_usuario_inativo():
    # RN01 - ver docs/01-escopo-e-regras.md
    with pytest.raises(UsuarioInativo):
        autenticar_usuario(True, False, True, "COMUNIDADE")


def test_exigir_perfil_admin_bloqueia_comunidade():
    # RN03 - ver docs/01-escopo-e-regras.md
    with pytest.raises(PermissaoNegada):
        exigir_perfil_admin("COMUNIDADE")


def test_exigir_perfil_admin_permite_admin():
    # RN03 - ver docs/01-escopo-e-regras.md
    exigir_perfil_admin("ADMIN_SADI")
