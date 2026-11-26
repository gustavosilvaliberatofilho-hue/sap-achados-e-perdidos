from dataclasses import dataclass
from datetime import datetime

from src.domain.autenticacao import usuario_pode_acessar_acao_administrativa
from src.domain.registro_objeto import validar_tamanho_nome_objeto

MENSAGEM_SUCESSO = "Objeto atualizado com sucesso."
MENSAGEM_CAMPOS_OBRIGATORIOS = "Preencha o nome do objeto e a data."

CAMPOS_EDITAVEIS = (
    "descricao",
    "data_encontrado",
    "observacoes",
    "caminho_arquivo",
)
CAMPOS_PRESERVADOS = (
    "status_atual",
    "id_usuario_validador",
    "id_usuario_cadastro",
    "criado_em",
)


class ErroEdicaoObjeto(Exception):
    mensagem = "Não foi possível editar o objeto."


class DadosEdicaoInvalidos(ErroEdicaoObjeto):
    # RN04, RN15, RN18 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_CAMPOS_OBRIGATORIOS


@dataclass(frozen=True)
class AlteracaoObjeto:
    campo_alterado: str
    valor_anterior: str | None
    valor_novo: str | None
    id_usuario: int
    id_objeto: int
    data_hora: str


def pode_editar_objeto(perfil: str) -> bool:
    # RN03, RN15 - editar objeto é ação exclusiva do ADMIN_SADI
    return usuario_pode_acessar_acao_administrativa(perfil)


def validar_dados_edicao(descricao: str, data_encontrado: str) -> None:
    # RN04, RN15, RN18 - a edição valida nome do objeto e data; o local é preservado
    if not str(descricao or "").strip() or not str(data_encontrado or "").strip():
        raise DadosEdicaoInvalidos()
    # RN04 - o nome do objeto mantém o mesmo limite do cadastro
    validar_tamanho_nome_objeto(str(descricao))


def formatar_data(data_encontrado: str) -> str:
    # RN18 - a data do formulário aparece em formato legível para o servidor
    texto = (data_encontrado or "").strip()
    try:
        return datetime.strptime(texto, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return texto


def _como_texto(valor) -> str:
    return "" if valor is None else str(valor)


def comparar_campos(
    *,
    desatualizado: dict,
    novo: dict,
    id_usuario: int,
    id_objeto: int,
    data_hora: str,
) -> tuple[AlteracaoObjeto, ...]:
    # RN15, RN16 - somente os campos editáveis e realmente modificados viram auditoria
    comparacoes = (
        ("descricao", desatualizado.get("descricao"), novo.get("descricao")),
        ("data_encontrado", desatualizado.get("data_encontrado"), novo.get("data_encontrado")),
        ("observacoes", desatualizado.get("observacoes"), novo.get("observacoes")),
        ("caminho_arquivo", desatualizado.get("caminho_arquivo"), novo.get("caminho_arquivo")),
    )
    alteracoes = []
    for campo, anterior, atual in comparacoes:
        valor_anterior = _como_texto(anterior)
        valor_novo = _como_texto(atual)
        if valor_anterior == valor_novo:
            continue
        alteracoes.append(
            AlteracaoObjeto(
                campo_alterado=campo,
                valor_anterior=valor_anterior,
                valor_novo=valor_novo,
                id_usuario=id_usuario,
                id_objeto=id_objeto,
                data_hora=data_hora,
            )
        )
    return tuple(alteracoes)
