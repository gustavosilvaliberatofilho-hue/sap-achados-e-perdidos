from src.domain.autenticacao import PermissaoNegada
from src.domain.consulta_itens import (
    CriteriosConsulta,
    filtrar_itens,
    listar_itens_visiveis,
    pode_acessar_detalhe,
)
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


def _objetos_consulta():
    return Objeto.objects.select_related("local").prefetch_related("midias").all()


def listar_itens(perfil):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    itens = [_item_dict(objeto) for objeto in _objetos_consulta()]
    return listar_itens_visiveis(itens, perfil)


def buscar_itens(termo="", situacao="", perfil="COMUNIDADE"):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    itens = [_item_dict(objeto) for objeto in _objetos_consulta()]
    criterios = CriteriosConsulta(termo=termo, situacao=situacao)
    return filtrar_itens(itens, criterios, perfil)


def obter_detalhe_item(id_objeto, perfil):
    # RN03, RN08 - ver docs/01-escopo-e-regras.md
    objeto = Objeto.objects.select_related("local").prefetch_related("midias").get(id_objeto=id_objeto)
    item = _item_dict(objeto)
    if not pode_acessar_detalhe(perfil, item["status_atual"]):
        raise PermissaoNegada()
    return item
