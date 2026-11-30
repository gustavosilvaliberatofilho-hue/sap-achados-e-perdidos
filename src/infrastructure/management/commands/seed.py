import os
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image

from src.infrastructure.armazenamento import converter_para_data_uri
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
        "chave": "comunidade",
        "matricula": "2025101001",
        "matricula_env": ("SEED_MATRICULA_COMUNIDADE",),
        "email": "comunidade@ifma.edu.br",
        "email_env": ("SEED_EMAIL_COMUNIDADE",),
        "nome": "Usuário Comunidade",
        "senha": "Senha@123",
        "senha_env": ("SEED_SENHA_COMUNIDADE",),
        "perfil": "COMUNIDADE",
        "ativo": True,
    },
    {
        "chave": "admin_sadi",
        "matricula": "1987654",
        "matricula_env": ("SEED_MATRICULA_ADMIN_SADI", "SEED_MATRICULA_ADM"),
        "email": "admin.sadi@ifma.edu.br",
        "email_env": ("SEED_EMAIL_ADMIN_SADI", "SEED_EMAIL_ADM"),
        "nome": "Servidor SADI",
        "senha": "Senha@123",
        "senha_env": ("SEED_SENHA_ADMIN_SADI", "SEED_SENHA_ADM"),
        "perfil": "ADMIN_SADI",
        "ativo": True,
    },
    {
        "chave": "dono_teste",
        "matricula": "2025101002",
        "matricula_env": ("SEED_MATRICULA_DONO_TESTE",),
        "email": "dono.teste@ifma.edu.br",
        "email_env": ("SEED_EMAIL_DONO_TESTE",),
        "nome": "Dono de Teste",
        "senha": "Senha@123",
        "senha_env": ("SEED_SENHA_DONO_TESTE",),
        "perfil": "COMUNIDADE",
        "ativo": True,
    },
    *(
        {
            "chave": f"aluno{numero}",
            "matricula": f"Aluno{numero}",
            "matricula_env": (f"SEED_MATRICULA_ALUNO{numero}",),
            "email": f"aluno{numero}@ifma.edu.br",
            "email_env": (f"SEED_EMAIL_ALUNO{numero}",),
            "nome": f"Aluno{numero}",
            "senha": "1234",
            "senha_env": (f"SEED_SENHA_ALUNO{numero}",),
            "perfil": "COMUNIDADE",
            "ativo": True,
        }
        for numero in (23, 3, 4)
    ),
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
        "cor": "royalblue",
    },
    {
        "descricao": "Caderno de Informática",
        "observacoes": "Caderno capa dura, folhas pautadas e etiqueta com o número 2026.",
        "data_encontrado": "2026-10-06",
        "status_atual": "DISPONIVEL",
        "local": "Sala 04",
        "cor": "saddlebrown",
    },
    {
        "descricao": "Calculadora científica",
        "observacoes": "Calculadora preta com capa e display com poucas marcas de uso.",
        "data_encontrado": "2026-10-11",
        "status_atual": "DISPONIVEL",
        "local": "Biblioteca",
        "cor": "dimgray",
    },
    {
        "descricao": "Carregador USB-C",
        "observacoes": "Carregador preto com cabo de aproximadamente um metro.",
        "data_encontrado": "2026-10-01",
        "status_atual": "RETIRADO",
        "local": "Refeitório",
        "cor": "black",
    },
    {
        "descricao": "Chave com chaveiro verde",
        "observacoes": "Chave única presa em chaveiro de tecido verde.",
        "data_encontrado": "2026-10-07",
        "status_atual": "SOLICITADO",
        "local": "Portaria",
        "cor": "forestgreen",
    },
    {
        "descricao": "Mochila azul",
        "observacoes": "Mochila azul com dois compartimentos e alça ajustável.",
        "data_encontrado": "2026-11-10",
        "status_atual": "SOLICITADO",
        "local": "Sala 04",
        "cor": "steelblue",
    },
    {
        "descricao": "Mochila preta",
        "data_encontrado": "2026-10-08",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Biblioteca",
        "cor": "darkslategray",
    },
    {
        "descricao": "Estojo pendente de confirmação",
        "data_encontrado": "2026-10-09",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Sala 12",
        "cor": "darkorange",
    },
    {
        "descricao": "Óculos pendentes de confirmação",
        "data_encontrado": "2026-10-10",
        "status_atual": "PENDENTE_CONFIRMACAO",
        "local": "Pátio Central",
        "cor": "mediumpurple",
    },
]

DIAS_SOLICITACAO_SEED = {
    "Chave com chaveiro verde": 20,
    "Mochila azul": 2,
}


def gerar_foto_seed(cor: str) -> str:
    # RN04, RN19 - a imagem do seed é gerada em memória, sem depender de media/
    return converter_para_data_uri(Image.new("RGB", (48, 48), cor))


def _valor_configurado(dados: dict, campo: str) -> str:
    # RN01 - o ambiente redefine os exemplos seguros de desenvolvimento/testes
    for nome_variavel in dados[f"{campo}_env"]:
        valor = os.environ.get(nome_variavel)
        if valor:
            return valor
    return dados[campo]


def _tem_configuracao(dados: dict, campo: str) -> bool:
    return any(os.environ.get(nome_variavel) for nome_variavel in dados[f"{campo}_env"])


def _criar_ou_atualizar_usuario(dados: dict, perfis: dict) -> Usuario:
    # RN01, RN02 - matrícula única, senha hasheada e perfil ativo válido
    matricula = _valor_configurado(dados, "matricula")
    senha = _valor_configurado(dados, "senha")
    atributos = {
        "email": _valor_configurado(dados, "email"),
        "nome": dados["nome"],
        "ativo": dados["ativo"],
        "perfil": perfis[dados["perfil"]],
    }
    usuario = Usuario.objects.filter(matricula=matricula).first()
    if usuario is None:
        usuario = Usuario(matricula=matricula, **atributos)
        usuario.set_password(senha)
        usuario.save()
        return usuario

    alterado = False
    for campo, valor in atributos.items():
        if getattr(usuario, campo) != valor:
            setattr(usuario, campo, valor)
            alterado = True
    # RN01, RN17 - sem variável explícita, preserva a senha já definida pelo operador
    if _tem_configuracao(dados, "senha") and not usuario.check_password(senha):
        usuario.set_password(senha)
        alterado = True
    if alterado:
        usuario.save()
    return usuario


class Command(BaseCommand):
    help = "Cria perfis, usuários, locais e itens de teste para F01/F02/F03/F04/F05."

    @transaction.atomic
    def handle(self, *args, **options):
        perfis = {}
        for nome in ("COMUNIDADE", "ADMIN_SADI"):
            # RN02 - ver docs/01-escopo-e-regras.md
            perfil, _ = Perfil.objects.get_or_create(nome=nome)
            perfis[nome] = perfil

        usuarios = {
            dados["chave"]: _criar_ou_atualizar_usuario(dados, perfis)
            for dados in USUARIOS_SEED
        }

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

        cadastrante = usuarios["comunidade"]
        validador = usuarios["admin_sadi"]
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

            foto = gerar_foto_seed(dados["cor"])
            midia = Midia.objects.filter(objeto=objeto, tipo_midia="FOTO").order_by("id_midia").first()
            if midia is None:
                Midia.objects.create(
                    objeto=objeto,
                    tipo_midia="FOTO",
                    caminho_arquivo=foto,
                    data_envio=f"{dados['data_encontrado']}T00:00:00Z",
                )
            elif midia.caminho_arquivo != foto:
                # RN16 - a troca de uma foto antiga também guarda quem mudou, quando e o que mudou
                HistoricoAlteracao.objects.create(
                    data_hora=timezone.now().isoformat(),
                    campo_alterado="caminho_arquivo",
                    valor_anterior=midia.caminho_arquivo,
                    valor_novo=foto,
                    usuario=validador,
                    objeto=objeto,
                )
                midia.caminho_arquivo = foto
                midia.data_envio = f"{dados['data_encontrado']}T00:00:00Z"
                midia.save(update_fields=["caminho_arquivo", "data_envio"])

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
