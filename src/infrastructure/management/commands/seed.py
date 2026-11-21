from django.core.management.base import BaseCommand

from src.infrastructure.models import Perfil, Usuario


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


class Command(BaseCommand):
    help = "Cria perfis e usuários de teste para a F01."

    def handle(self, *args, **options):
        perfis = {}
        for nome in ("COMUNIDADE", "ADMIN_SADI"):
            # RN02 - ver docs/01-escopo-e-regras.md
            perfil, _ = Perfil.objects.get_or_create(nome=nome)
            perfis[nome] = perfil

        for dados in USUARIOS_SEED:
            # RN01, RN02 - ver docs/01-escopo-e-regras.md
            usuario, criado = Usuario.objects.get_or_create(
                matricula=dados["matricula"],
                defaults={
                    "email": dados["email"],
                    "nome": dados["nome"],
                    "ativo": dados["ativo"],
                    "id_perfil": perfis[dados["perfil"]].id_perfil,
                },
            )
            if not criado:
                usuario.email = dados["email"]
                usuario.nome = dados["nome"]
                usuario.ativo = dados["ativo"]
                usuario.id_perfil = perfis[dados["perfil"]].id_perfil
            usuario.set_password(dados["senha"])
            usuario.save()

        self.stdout.write(self.style.SUCCESS("Seed concluído."))
