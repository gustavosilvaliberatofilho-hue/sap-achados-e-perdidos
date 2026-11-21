from django.core.management.base import BaseCommand

from src.infrastructure.models import Local, Midia, Objeto, Perfil, Usuario


USUARIOS_SEED = [
    {
        "matricula": "2025101001",
        "email": "comunidade@ifma.edu.br",
        "nome": "Usuário Comunidade",
        "senha": "Senha@123",
        "perfil": "COMUNIDADE",
        "ativo": True,
    },
    {
        "matricula": "1987654",
        "email": "admin.sadi@ifma.edu.br",
        "nome": "Servidor SADI",
        "senha": "Senha@123",
        "perfil": "ADMIN_SADI",
        "ativo": True,
    },
]

LOCAIS_SEED = [
    {"nome": "Biblioteca", "descricao": "Bloco principal"},
    {"nome": "Sala 04", "descricao": "Bloco de aulas"},
    {"nome": "Refeitório", "descricao": "Área comum"},
    {"nome": "Portaria", "descricao": "Entrada do campus"},
]

OBJETOS_SEED = [
    {
        "descricao": "Garrafa térmica azul",
        "data_encontrado": "2026-10-05",
        "status_atual": "DISPONIVEL",
        "local": "Biblioteca",
        "foto": "/media/garrafa.jpg",
    },
    {
        "descricao": "Caderno de Informática",
        "data_encontrado": "2026-10-06",
        "status_atual": "DISPONIVEL",
        "local": "Sala 04",
        "foto": "/media/caderno.jpg",
    },
    {
        "descricao": "Carregador USB-C",
        "data_encontrado": "2026-10-01",
        "status_atual": "RETIRADO",
        "local": "Refeitório",
        "foto": "/media/carregador.jpg",
    },
    {
        "descricao": "Chave com chaveiro verde",
        "data_encontrado": "2026-10-07",
        "status_atual": "SOLICITADO",
        "local": "Portaria",
        "foto": "/media/chave.jpg",
    },
    {
        "descricao": "Mochila preta",
        "data_encontrado": "2026-10-08",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Biblioteca",
        "foto": "/media/mochila.jpg",
    },
]


class Command(BaseCommand):
    help = "Cria perfis, usuários, locais e itens de teste para F01/F02."

    def handle(self, *args, **options):
        perfis = {}
        for nome in ("COMUNIDADE", "ADMIN_SADI"):
            # RN02 - ver docs/01-escopo-e-regras.md
            perfil, _ = Perfil.objects.get_or_create(nome=nome)
            perfis[nome] = perfil

        usuarios = {}
        for dados in USUARIOS_SEED:
            # RN01, RN02 - ver docs/01-escopo-e-regras.md
            usuario, criado = Usuario.objects.get_or_create(
                matricula=dados["matricula"],
                defaults={
                    "email": dados["email"],
                    "nome": dados["nome"],
                    "ativo": dados["ativo"],
                    "perfil": perfis[dados["perfil"]],
                },
            )
            if not criado:
                usuario.email = dados["email"]
                usuario.nome = dados["nome"]
                usuario.ativo = dados["ativo"]
                usuario.perfil = perfis[dados["perfil"]]
            usuario.set_password(dados["senha"])
            usuario.save()
            usuarios[dados["matricula"]] = usuario

        locais = {}
        for dados in LOCAIS_SEED:
            local, _ = Local.objects.get_or_create(
                nome=dados["nome"],
                defaults={"descricao": dados["descricao"]},
            )
            if local.descricao != dados["descricao"]:
                local.descricao = dados["descricao"]
                local.save()
            locais[dados["nome"]] = local

        cadastrante = usuarios["2025101001"]
        for dados in OBJETOS_SEED:
            # RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
            objeto, criado = Objeto.objects.get_or_create(
                descricao=dados["descricao"],
                data_encontrado=dados["data_encontrado"],
                defaults={
                    "status_atual": dados["status_atual"],
                    "local": locais[dados["local"]],
                    "usuario_cadastro": cadastrante,
                    "criado_em": f"{dados['data_encontrado']}T00:00:00Z",
                },
            )
            if not criado:
                objeto.status_atual = dados["status_atual"]
                objeto.local = locais[dados["local"]]
                objeto.usuario_cadastro = cadastrante
                if not objeto.criado_em:
                    objeto.criado_em = f"{dados['data_encontrado']}T00:00:00Z"
                objeto.save()

            Midia.objects.get_or_create(
                objeto=objeto,
                tipo_midia="FOTO",
                caminho_arquivo=dados["foto"],
                defaults={"data_envio": f"{dados['data_encontrado']}T00:00:00Z"},
            )

        self.stdout.write(self.style.SUCCESS("Seed concluído."))
