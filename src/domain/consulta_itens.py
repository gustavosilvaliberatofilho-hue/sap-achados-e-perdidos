from dataclasses import dataclass


@dataclass(frozen=True)
class CriteriosConsulta:
    termo: str = ""
    situacao: str = ""


SITUACOES = ("PENDENTE_CONFIRMACAO", "DISPONIVEL", "SOLICITADO", "RETIRADO")


def listar_itens_disponiveis(itens):
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    return [item for item in itens if item["status_atual"] == "DISPONIVEL"]


def filtrar_itens(itens, criterios: CriteriosConsulta):
    # RN07, RN10 - ver docs/01-escopo-e-regras.md
    resultado = list(itens)
    termo = (criterios.termo or "").strip().lower()
    situacao = (criterios.situacao or "").strip().upper()

    if termo:
        resultado = [
            item
            for item in resultado
            if termo in item["descricao"].lower() or termo in item["local_nome"].lower()
        ]

    if situacao:
        # RN10 - ver docs/01-escopo-e-regras.md
        if situacao in SITUACOES:
            resultado = [item for item in resultado if item["status_atual"] == situacao]
        else:
            resultado = []

    return resultado
