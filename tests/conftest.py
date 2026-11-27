import pytest
from PIL import Image

from src.infrastructure.armazenamento import converter_para_data_uri
from src.infrastructure.models import Local, Midia, Objeto, Perfil, Usuario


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
        perfil=perfis["COMUNIDADE"],
        ativo=True,
    )


@pytest.fixture
def usuario_admin(db, perfis):
    return Usuario.objects.create_user(
        matricula="1987654",
        email="admin@ifma.edu.br",
        nome="Servidor SADI",
        senha="Senha@123",
        perfil=perfis["ADMIN_SADI"],
        ativo=True,
    )


@pytest.fixture
def usuario_inativo(db, perfis):
    return Usuario.objects.create_user(
        matricula="2025101099",
        email="inativo@ifma.edu.br",
        nome="Usuário Inativo",
        senha="Senha@123",
        perfil=perfis["COMUNIDADE"],
        ativo=False,
    )


@pytest.fixture
def local_biblioteca(db):
    local, _ = Local.objects.get_or_create(nome="Biblioteca")
    return local


@pytest.fixture
def objeto_devolucao(db, usuario_comunidade, local_biblioteca):
    # RN04, RN05, RN10 - objeto reaproveitado de F02/F03 para F04
    objeto = Objeto.objects.create(
        descricao="Garrafa térmica azul",
        data_encontrado="2026-10-05",
        status_atual="DISPONIVEL",
        local=local_biblioteca,
        usuario_cadastro=usuario_comunidade,
        criado_em="2026-10-05T00:00:00Z",
    )
    Midia.objects.create(
        objeto=objeto,
        tipo_midia="FOTO",
        caminho_arquivo=converter_para_data_uri(Image.new("RGB", (12, 12), "green")),
        data_envio="2026-10-05T00:00:00Z",
    )
    return objeto
