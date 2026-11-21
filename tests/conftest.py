import pytest

from src.infrastructure.models import Perfil, Usuario


@pytest.fixture
def perfis(db):
    comunidade, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    admin, _ = Perfil.objects.get_or_create(nome="ADMIN_SADI")
    return {"COMUNIDADE": comunidade, "ADMIN_SADI": admin}


@pytest.fixture
def usuario_comunidade(db, perfis):
    return Usuario.objects.create_user(
        matricula="2025101001",
        email="comunidade@ifma.edu.br",
        nome="Usuário Comunidade",
        senha="Senha@123",
        id_perfil=perfis["COMUNIDADE"].id_perfil,
        ativo=True,
    )


@pytest.fixture
def usuario_admin(db, perfis):
    return Usuario.objects.create_user(
        matricula="1987654",
        email="admin@ifma.edu.br",
        nome="Servidor SADI",
        senha="Senha@123",
        id_perfil=perfis["ADMIN_SADI"].id_perfil,
        ativo=True,
    )


@pytest.fixture
def usuario_inativo(db, perfis):
    return Usuario.objects.create_user(
        matricula="2025101099",
        email="inativo@ifma.edu.br",
        nome="Usuário Inativo",
        senha="Senha@123",
        id_perfil=perfis["COMUNIDADE"].id_perfil,
        ativo=False,
    )
