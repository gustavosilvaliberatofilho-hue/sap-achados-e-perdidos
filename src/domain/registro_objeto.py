from dataclasses import dataclass


MENSAGEM_CAMPOS_OBRIGATORIOS = "Preencha a descrição, o local e a data."
MENSAGEM_FOTO_OBRIGATORIA = "Adicione uma foto do objeto."
MENSAGEM_NOME_OBJETO_LIMITE = "O nome do objeto deve ter no máximo 150 caracteres."

LIMITE_NOME_OBJETO = 150

SITUACAO_PENDENTE = "PENDENTE_CONFIRMACAO"
SITUACAO_DISPONIVEL = "DISPONIVEL"

PERFIL_COMUNIDADE = "COMUNIDADE"
PERFIL_ADMIN_SADI = "ADMIN_SADI"


class ErroRegistroObjeto(Exception):
    mensagem = "Não foi possível registrar o objeto."


class DadosRegistroInvalidos(ErroRegistroObjeto):
    # RN04, RN10 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_CAMPOS_OBRIGATORIOS


class FotoObrigatoria(ErroRegistroObjeto):
    # RN04 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_FOTO_OBRIGATORIA


class FotoInvalida(FotoObrigatoria):
    # RN04 - ver docs/01-escopo-e-regras.md
    pass


class NomeObjetoMuitoLongo(ErroRegistroObjeto):
    # RN04 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_NOME_OBJETO_LIMITE


class RegistroNaoPendente(ErroRegistroObjeto):
    # RN05, RN10 - ver docs/01-escopo-e-regras.md
    mensagem = "Este registro já foi confirmado."


@dataclass(frozen=True)
class AlteracaoConfirmacao:
    campo_alterado: str
    valor_anterior: str | None
    valor_novo: str
    id_usuario: int
    id_objeto: int
    data_hora: str


def validar_campos_obrigatorios(
    descricao: str,
    data_encontrado: str,
    id_local: int | None,
    locais_cadastrados,
) -> None:
    # RN04, RN10 - ver docs/01-escopo-e-regras.md
    if not descricao or not descricao.strip():
        raise DadosRegistroInvalidos()
    if not data_encontrado or not data_encontrado.strip():
        raise DadosRegistroInvalidos()
    if id_local is None or id_local not in set(locais_cadastrados):
        raise DadosRegistroInvalidos()


def validar_tamanho_nome_objeto(descricao: str) -> None:
    # RN04 - o nome do objeto é a descrição curta exibida no detalhe (RN08)
    if len(descricao.strip()) > LIMITE_NOME_OBJETO:
        raise NomeObjetoMuitoLongo()


def validar_foto(caminho_arquivo: str | None) -> None:
    # RN04 - ver docs/01-escopo-e-regras.md
    if not caminho_arquivo or not caminho_arquivo.strip():
        raise FotoObrigatoria()


def situacao_inicial(perfil: str) -> str:
    # RN03, RN05, RN10 - ver docs/01-escopo-e-regras.md
    if perfil == PERFIL_ADMIN_SADI:
        return SITUACAO_DISPONIVEL
    if perfil == PERFIL_COMUNIDADE:
        return SITUACAO_PENDENTE
    raise DadosRegistroInvalidos()


def id_validador_inicial(perfil: str, id_usuario: int) -> int | None:
    # RN03, RN05 - ver docs/01-escopo-e-regras.md
    if perfil == PERFIL_ADMIN_SADI:
        return id_usuario
    if perfil == PERFIL_COMUNIDADE:
        return None
    raise DadosRegistroInvalidos()


def pode_confirmar_registro(perfil: str, situacao: str) -> bool:
    # RN03, RN05, RN10 - ver docs/01-escopo-e-regras.md
    return perfil == PERFIL_ADMIN_SADI and situacao == SITUACAO_PENDENTE


def pode_preencher_observacoes(perfil: str) -> bool:
    # RN04, RN17 - ambos os perfis preenchem a descrição detalhada; a leitura é restrita ao SADI
    return perfil in (PERFIL_COMUNIDADE, PERFIL_ADMIN_SADI)


def alteracoes_da_confirmacao(
    id_objeto: int,
    id_usuario: int,
    situacao_anterior: str,
    data_hora: str,
) -> tuple[AlteracaoConfirmacao, ...]:
    # RN16 - ver docs/01-escopo-e-regras.md
    return (
        AlteracaoConfirmacao(
            campo_alterado="status_atual",
            valor_anterior=situacao_anterior,
            valor_novo=SITUACAO_DISPONIVEL,
            id_usuario=id_usuario,
            id_objeto=id_objeto,
            data_hora=data_hora,
        ),
        AlteracaoConfirmacao(
            campo_alterado="id_usuario_validador",
            valor_anterior=None,
            valor_novo=str(id_usuario),
            id_usuario=id_usuario,
            id_objeto=id_objeto,
            data_hora=data_hora,
        ),
    )
