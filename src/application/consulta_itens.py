from src.domain.consulta_itens import CriteriosConsulta, filtrar_itens, listar_itens_disponiveis
from src.infrastructure.models import Objeto


def _item_dict(objeto):
    midia = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
    return {
        "id_objeto": objeto.id_objeto,
        "descricao": objeto.descricao,
        "data_encontrado": objeto.data_encontrado,
        "status_atual": objeto.status_atual,
        "local_nome": objeto.local.nome,
        "foto": midia.caminho_arquivo if midia else "",
    }


def listar_disponiveis():
    # RN05, RN06 - ver docs/01-escopo-e-regras.md
    objetos = Objeto.objects.select_related("local").prefetch_related("midias").all()
    itens = [_item_dict(o) for o in objetos]
    return listar_itens_disponiveis(itens)


def buscar_itens(termo="", situacao=""):
    # RN07, RN10 - ver docs/01-escopo-e-regras.md
    objetos = Objeto.objects.select_related("local").prefetch_related("midias").all()
    itens = [_item_dict(o) for o in objetos]
    return filtrar_itens(itens, CriteriosConsulta(termo=termo, situacao=situacao))


def obter_detalhe_item(id_objeto):
    # RN08 - ver docs/01-escopo-e-regras.md
    objeto = Objeto.objects.select_related("local").prefetch_related("midias").get(id_objeto=id_objeto)
    return _item_dict(objeto)
