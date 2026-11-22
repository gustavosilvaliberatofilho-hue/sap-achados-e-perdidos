from dataclasses import dataclass


@dataclass(frozen=True)
class CriteriosConsulta:
    termo: str = ""
    situacao: str = ""


SITUACOES = ("PENDENTE_CONFIRMACAO", "DISPONIVEL", "SOLICITADO", "RETIRADO")
SITUACOES_COMUNIDADE = ("DISPONIVEL",)
SITUACOES_ADMIN_SADI = ("DISPONIVEL", "SOLICITADO", "RETIRADO")


def situacoes_visiveis(perfil: str) -> tuple[str, ...]:
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    if perfil == "ADMIN_SADI":
        return SITUACOES_ADMIN_SADI
    return SITUACOES_COMUNIDADE


def permite_filtro_situacao(perfil: str) -> bool:
    # RN03, RN07 - ver docs/01-escopo-e-regras.md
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
        # RN07 - ver docs/01-escopo-e-regras.md
        resultado = [
            item
            for item in resultado
            if termo in item["descricao"].lower() or termo in item["local_nome"].lower()
        ]

    if situacao and permite_filtro_situacao(perfil):
        # RN06, RN07, RN10 - ver docs/01-escopo-e-regras.md
        if situacao in SITUACOES_ADMIN_SADI:
            resultado = [item for item in resultado if item["status_atual"] == situacao]
        else:
            resultado = []

    return resultado


def pode_acessar_detalhe(perfil: str, situacao: str) -> bool:
    # RN03, RN08 - ver docs/01-escopo-e-regras.md
    return situacao in situacoes_visiveis(perfil)
