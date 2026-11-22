from dataclasses import dataclass

MENSAGEM_MATRICULA_OBRIGATORIA = "Informe a matrícula da pessoa responsável pela retirada."
MENSAGEM_MATRICULA_NAO_ENCONTRADA = "Matrícula não encontrada."
MENSAGEM_ITEM_JA_RETIRADO = "Este item já foi retirado."
MENSAGEM_ITEM_PENDENTE = "Este item ainda não foi confirmado pelo SADI."
MENSAGEM_AVISO_CONFERENCIA = (
    "A conferência do dono do objeto é feita por você. O sistema não confirma sozinho."
)
MENSAGEM_SUCESSO = "Devolução registrada com sucesso."

SITUACAO_DISPONIVEL = "DISPONIVEL"
SITUACAO_SOLICITADO = "SOLICITADO"
SITUACAO_RETIRADO = "RETIRADO"
SITUACAO_PENDENTE_CONFIRMACAO = "PENDENTE_CONFIRMACAO"
SITUACOES_DEVOLUCAO = (SITUACAO_DISPONIVEL, SITUACAO_SOLICITADO)

PERFIL_ADMIN_SADI = "ADMIN_SADI"
STATUS_SOLICITACAO_CONCLUIDA = "CONCLUIDA"


class ErroDevolucao(Exception):
    mensagem = "Não foi possível registrar a devolução."


class MatriculaObrigatoria(ErroDevolucao):
    # RN11 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_MATRICULA_OBRIGATORIA


class MatriculaNaoEncontrada(ErroDevolucao):
    # RN11 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_MATRICULA_NAO_ENCONTRADA


class ItemJaRetirado(ErroDevolucao):
    # RN09, RN11 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_ITEM_JA_RETIRADO


class ItemPendenteConfirmacao(ErroDevolucao):
    # RN05, RN09 - ver docs/01-escopo-e-regras.md
    mensagem = MENSAGEM_ITEM_PENDENTE


@dataclass(frozen=True)
class AlteracaoDevolucao:
    campo_alterado: str
    valor_anterior: str | None
    valor_novo: str
    id_usuario: int
    id_objeto: int
    id_retirada: int
    data_hora: str


def pode_registrar_devolucao(perfil: str, situacao: str) -> bool:
    # RN03, RN11 - somente ADMIN_SADI e itens DISPONIVEL ou SOLICITADO
    return perfil == PERFIL_ADMIN_SADI and situacao in SITUACOES_DEVOLUCAO


def validar_matricula_obrigatoria(matricula: str | None) -> None:
    # RN11 - ver docs/01-escopo-e-regras.md
    if not matricula or not matricula.strip():
        raise MatriculaObrigatoria()


def validar_matricula_cadastrada(matricula: str, matriculas_cadastradas) -> None:
    # RN11 - a matrícula informada deve pertencer a um usuário cadastrado
    if matricula not in set(matriculas_cadastradas):
        raise MatriculaNaoEncontrada()


def validar_situacao_para_devolucao(situacao: str) -> None:
    # RN09, RN11 - ver docs/01-escopo-e-regras.md
    if situacao == SITUACAO_RETIRADO:
        raise ItemJaRetirado()
    if situacao not in SITUACOES_DEVOLUCAO:
        raise ItemPendenteConfirmacao()


def alteracoes_da_devolucao(
    *,
    id_objeto: int,
    id_retirada: int,
    matricula: str,
    situacao_anterior: str,
    id_usuario: int,
    data_hora: str,
) -> tuple[AlteracaoDevolucao, ...]:
    # RN16 - quem mudou, quando e o que mudou; o histórico não é alterado depois
    return (
        AlteracaoDevolucao(
            campo_alterado="status_atual",
            valor_anterior=situacao_anterior,
            valor_novo=SITUACAO_RETIRADO,
            id_usuario=id_usuario,
            id_objeto=id_objeto,
            id_retirada=id_retirada,
            data_hora=data_hora,
        ),
        AlteracaoDevolucao(
            campo_alterado="matricula_retirante",
            valor_anterior=None,
            valor_novo=matricula,
            id_usuario=id_usuario,
            id_objeto=id_objeto,
            id_retirada=id_retirada,
            data_hora=data_hora,
        ),
        AlteracaoDevolucao(
            campo_alterado="id_usuario_sadi",
            valor_anterior=None,
            valor_novo=str(id_usuario),
            id_usuario=id_usuario,
            id_objeto=id_objeto,
            id_retirada=id_retirada,
            data_hora=data_hora,
        ),
    )
