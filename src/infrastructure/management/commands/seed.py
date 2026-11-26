from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from src.infrastructure.models import (
    HistoricoAlteracao,
    Local,
    Midia,
    Objeto,
    Perfil,
    Usuario,
)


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
    {
        "matricula": "2025101002",
        "email": "dono.teste@ifma.edu.br",
        "nome": "Dono de Teste",
        "senha": "Senha@123",
        "perfil": "COMUNIDADE",
        "ativo": True,
    },
]

LOCAIS_SEED = [
    {"nome": "Biblioteca", "descricao": "Bloco principal"},
    {"nome": "Sala 04", "descricao": "Bloco de aulas"},
    {"nome": "Sala 12", "descricao": "Bloco de aulas"},
    {"nome": "Refeitório", "descricao": "Área comum"},
    {"nome": "Pátio Central", "descricao": "Área comum"},
    {"nome": "Portaria", "descricao": "Entrada do campus"},
]

OBJETOS_SEED = [
    {
        "descricao": "Garrafa térmica azul",
        "observacoes": "Garrafa Termolar de 500ml, com tampa azul e pequeno risco na lateral.",
        "data_encontrado": "2026-10-05",
        "status_atual": "DISPONIVEL",
        "local": "Biblioteca",
        "foto": "/media/garrafa.jpg",
    },
    {
        "descricao": "Caderno de Informática",
        "observacoes": "Caderno capa dura, folhas pautadas e etiqueta com o número 2026.",
        "data_encontrado": "2026-10-06",
        "status_atual": "DISPONIVEL",
        "local": "Sala 04",
        "foto": "/media/caderno.jpg",
    },
    {
        "descricao": "Calculadora científica",
        "observacoes": "Calculadora preta com capa e display com poucas marcas de uso.",
        "data_encontrado": "2026-10-11",
        "status_atual": "DISPONIVEL",
        "local": "Biblioteca",
        "foto": "/media/calculadora.jpg",
    },
    {
        "descricao": "Carregador USB-C",
        "observacoes": "Carregador preto com cabo de aproximadamente um metro.",
        "data_encontrado": "2026-10-01",
        "status_atual": "RETIRADO",
        "local": "Refeitório",
        "foto": "/media/carregador.jpg",
    },
    {
        "descricao": "Chave com chaveiro verde",
        "observacoes": "Chave única presa em chaveiro de tecido verde.",
        "data_encontrado": "2026-10-07",
        "status_atual": "SOLICITADO",
        "local": "Portaria",
        "foto": "/media/chave.jpg",
    },
    {
        "descricao": "Mochila azul",
        "observacoes": "Mochila azul com dois compartimentos e alça ajustável.",
        "data_encontrado": "2026-11-10",
        "status_atual": "SOLICITADO",
        "local": "Sala 04",
        "foto": "/media/mochila-azul.jpg",
    },
    {
        "descricao": "Mochila preta",
        "data_encontrado": "2026-10-08",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Biblioteca",
        "foto": "/media/pendente-mochila.jpg",
    },
    {
        "descricao": "Estojo pendente de confirmação",
        "data_encontrado": "2026-10-09",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Sala 12",
        "foto": "/media/pendente-estojo.jpg",
    },
    {
        "descricao": "Óculos pendentes de confirmação",
        "data_encontrado": "2026-10-10",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Pátio Central",
        "foto": "/media/pendente-oculos.jpg",
    },
]

DIAS_SOLICITACAO_SEED = {
    "Chave com chaveiro verde": 20,
    "Mochila azul": 2,
}


class Command(BaseCommand):
    help = "Cria perfis, usuários, locais e itens de teste para F01/F02/F03/F04/F05."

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
        validador = usuarios["1987654"]
        for dados in OBJETOS_SEED:
            # RN04, RN05, RN10 - ver docs/01-escopo-e-regras.md
            objeto, _ = Objeto.objects.update_or_create(
                descricao=dados["descricao"],
                data_encontrado=dados["data_encontrado"],
                defaults={
                    "status_atual": dados["status_atual"],
                    "observacoes": dados.get("observacoes", ""),
                    "local": locais[dados["local"]],
                    "usuario_cadastro": cadastrante,
                    "usuario_validador": validador
                    if dados["status_atual"] in ("DISPONIVEL", "SOLICITADO")
                    else None,
                    "criado_em": f"{dados['data_encontrado']}T00:00:00Z",
                },
            )

            Midia.objects.update_or_create(
                objeto=objeto,
                tipo_midia="FOTO",
                defaults={
                    "caminho_arquivo": dados["foto"],
                    "data_envio": f"{dados['data_encontrado']}T00:00:00Z",
                },
            )

            dias = DIAS_SOLICITACAO_SEED.get(dados["descricao"])
            if dias is not None:
                # RN10, RN16 - um histórico por item, gravado uma única vez para não alterar a auditoria
                HistoricoAlteracao.objects.get_or_create(
                    objeto=objeto,
                    campo_alterado="status_atual",
                    valor_novo="SOLICITADO",
                    defaults={
                        "valor_anterior": "DISPONIVEL",
                        "data_hora": (timezone.now() - timedelta(days=dias)).isoformat(),
                        "usuario": validador,
                    },
                )

        self.stdout.write(self.style.SUCCESS("Seed concluído."))
