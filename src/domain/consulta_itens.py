from dataclasses import dataclass


@dataclass(frozen=True)
class CriteriosConsulta:
    termo: str = ""
    situacao: str = ""


SITUACOES = ("PENDENTE_CONFIRMACAO", "DISPONIVEL", "SOLICITADO", "RETIRADO", "RECUSADO")
SITUACOES_COMUNIDADE = ("DISPONIVEL",)
SITUACOES_ADMIN_SADI = ("DISPONIVEL", "SOLICITADO", "RETIRADO")
SITUACOES_ADMIN_DETALHE = (
    "PENDENTE_CONFIRMACAO",
    "DISPONIVEL",
    "SOLICITADO",
    "RETIRADO",
    "RECUSADO",
)


def situacoes_visiveis(perfil: str) -> tuple[str, ...]:
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    if perfil == "ADMIN_SADI":
        return SITUACOES_ADMIN_SADI
    return SITUACOES_COMUNIDADE


def permite_filtro_situacao(perfil: str) -> bool:
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
    return perfil == "ADMIN_SADI"


def pode_ver_local(perfil: str) -> bool:
    # RN03, RN06, RN08 - o local de achado é restrito ao servidor do SADI
    return perfil == "ADMIN_SADI"


def pode_ver_observacoes(perfil: str) -> bool:
    # RN03, RN08, RN17 - as observações detalhadas são restritas ao servidor do SADI
    return perfil == "ADMIN_SADI"


def permite_busca_por_local(perfil: str) -> bool:
    # RN07 - a busca por local acompanha a restrição do local ao SADI
    return perfil == "ADMIN_SADI"


def listar_itens_disponiveis(itens):
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    return [item for item in itens if item["status_atual"] == "DISPONIVEL"]


def listar_itens_visiveis(itens, perfil: str):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    situacoes = situacoes_visiveis(perfil)
    return [item for item in itens if item["status_atual"] in situacoes]


def filtrar_itens(itens, criterios: CriteriosConsulta, perfil: str):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    resultado = listar_itens_visiveis(itens, perfil)
    termo = (criterios.termo or "").strip().lower()
    situacao = (criterios.situacao or "").strip().upper()

    if termo:
        # RN03, RN06, RN07 - a comunidade pesquisa só por descrição
        campos = ["descricao"]
        if permite_busca_por_local(perfil):
            # RN07 - somente o ADMIN_SADI busca também pelo local
            campos.append("local_nome")
        resultado = [
            item for item in resultado if any(termo in item[campo].lower() for campo in campos)
        ]

    if situacao and permite_filtro_situacao(perfil):
        # RN06, RN07, RN10 - ver docs/01-escopo-e-regras.md
        if situacao in SITUACOES_ADMIN_SADI:
            resultado = [item for item in resultado if item["status_atual"] == situacao]
        else:
            resultado = []

    return resultado


def pode_acessar_detalhe(perfil: str, situacao: str) -> bool:
    # RN03, RN08 - a comunidade só vê detalhe de item DISPONIVEL;
    # RN09, RN10 - o ADMIN_SADI abre pendentes e recusados para alterar a situação
    if perfil == "ADMIN_SADI":
        return situacao in SITUACOES_ADMIN_DETALHE
    return situacao in situacoes_visiveis(perfil)
