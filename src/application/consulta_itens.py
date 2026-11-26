from django.utils import timezone

from src.domain.alteracao_situacao import SITUACAO_SOLICITADO, alerta_solicitado, dias_solicitado
from src.domain.autenticacao import PermissaoNegada
from src.domain.consulta_itens import (
    CriteriosConsulta,
    filtrar_itens,
    listar_itens_visiveis,
    pode_acessar_detalhe,
    pode_ver_local,
    pode_ver_observacoes,
)
from src.infrastructure.models import Objeto


def _agora():
    return timezone.now()


def _item_dict(objeto, agora=None):
    midia = objeto.midias.filter(tipo_midia="FOTO").order_by("id_midia").first()
    dias = None
    alerta = alerta_solicitado(objeto.status_atual, dias)
    if objeto.status_atual == SITUACAO_SOLICITADO:
        # RN10 - o prazo é informativo: consultar não muda a situação do item
        dias = dias_solicitado(objeto.historico_alteracoes.all(), agora or _agora())
        alerta = alerta_solicitado(objeto.status_atual, dias)
    return {
        "id_objeto": objeto.id_objeto,
        "descricao": objeto.descricao,
        "data_encontrado": objeto.data_encontrado,
        "status_atual": objeto.status_atual,
        "local_nome": objeto.local.nome,
        "observacoes": objeto.observacoes or "",
        "foto": midia.caminho_arquivo if midia else "",
        "dias_solicitado": dias,
        "alerta_solicitado": alerta,
    }


def _objetos_consulta():
    return (
        Objeto.objects.select_related("local")
        .prefetch_related("midias", "historico_alteracoes")
        .all()
    )


def _sem_dados_restritos(itens):
    # RN03, RN06, RN07, RN08, RN17 - local e observações não saem da aplicação para a comunidade
    campos_restritos = {"local_nome", "observacoes"}
    return [
        {chave: valor for chave, valor in item.items() if chave not in campos_restritos}
        for item in itens
    ]


def _visible(itens, perfil):
    return (
        itens
        if pode_ver_local(perfil) and pode_ver_observacoes(perfil)
        else _sem_dados_restritos(itens)
    )


def listar_itens(perfil):
    # RN03, RN06 - ver docs/01-escopo-e-regras.md
    itens = [_item_dict(objeto) for objeto in _objetos_consulta()]
    return _visible(listar_itens_visiveis(itens, perfil), perfil)


def buscar_itens(termo="", situacao="", perfil="COMUNIDADE"):
    # RN03, RN06, RN07 - ver docs/01-escopo-e-regras.md
    itens = [_item_dict(objeto) for objeto in _objetos_consulta()]
    criterios = CriteriosConsulta(termo=termo, situacao=situacao)
    return _visible(filtrar_itens(itens, criterios, perfil), perfil)


def obter_detalhe_item(id_objeto, perfil):
    # RN03, RN08 - ver docs/01-escopo-e-regras.md
    objeto = Objeto.objects.select_related("local").prefetch_related("midias").get(id_objeto=id_objeto)
    item = _item_dict(objeto)
    if not pode_acessar_detalhe(perfil, item["status_atual"]):
        raise PermissaoNegada()
    return _visible([item], perfil)[0]
