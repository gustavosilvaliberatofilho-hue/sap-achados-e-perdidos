from datetime import datetime

from behave import given, then, when
from django.urls import reverse

from src.infrastructure.models import HistoricoAlteracao, Objeto, Retirada, SolicitacaoRetirada

from auxiliares import abrir_detalhe_pela_lista


def _objeto(context, descricao):
    return Objeto.objects.get(descricao=descricao)


def _abrir_formulario(context, descricao, matricula=""):
    # RN03, RN11 - abre a tela do SADI a partir do detalhe do item
    objeto = _objeto(context, descricao)
    context.item_devolucao = descricao
    context.situacao_antes = objeto.status_atual
    context.matricula_devolucao = matricula
    if objeto.status_atual in ("DISPONIVEL", "SOLICITADO"):
        abrir_detalhe_pela_lista(context, descricao)
        context.page.get_by_role("link", name="Registrar devolução").click()
    else:
        context.page.goto(
            f"{context.base_url}{reverse('formulario_devolucao', args=[objeto.id_objeto])}"
        )
    return objeto


def _tentar_registrar(context, descricao, matricula):
    _abrir_formulario(context, descricao, matricula)
    context.page.fill("#matricula", matricula)
    context.page.get_by_role("button", name="Registrar devolução").click()


@when('ele registra a devolução do item "{descricao}" para a matrícula "{matricula}"')
def step_registra_devolucao(context, descricao, matricula):
    # RN03, RN11, RN12 - conferência do dono feita pelo servidor antes de salvar
    objeto = _objeto(context, descricao)
    context.item_devolucao = descricao
    context.matricula_devolucao = matricula
    context.situacao_antes = objeto.status_atual
    abrir_detalhe_pela_lista(context, descricao)
    context.page.get_by_role("link", name="Registrar devolução").click()
    context.page.fill("#matricula", matricula)
    context.page.get_by_role("button", name="Registrar devolução").click()
    context.page.get_by_role("button", name="Confirmar devolução").click()


@when('ele tenta registrar a devolução do item "{descricao}" sem informar a matrícula')
def step_sem_matricula(context, descricao):
    # RN11 - matrícula obrigatória
    _tentar_registrar(context, descricao, "")


@given('que o objeto "{descricao}" já está com situação "{situacao}"')
@given('que o objeto "{descricao}" está com situação "{situacao}"')
def step_objeto_situacao(context, descricao, situacao):
    # RN09, RN10 - prepara o item para a tentativa de devolução
    objeto = _objeto(context, descricao)
    context.item_devolucao = descricao
    context.situacao_antes = situacao
    objeto.status_atual = situacao
    objeto.save(update_fields=["status_atual"])


@when("ele tenta registrar uma nova devolução para esse mesmo item")
def step_nova_devolucao(context):
    # RN09, RN11 - item já retirado não pode ser devolvido de novo
    _tentar_registrar(context, context.item_devolucao, "2025101001")


@when('ele tenta registrar a devolução do item "{descricao}" para a matrícula "{matricula}"')
def step_tenta_devolucao_item(context, descricao, matricula):
    # RN11 - matrícula precisa ser de usuário cadastrado
    _tentar_registrar(context, descricao, matricula)


@when('ele tenta registrar a devolução desse item para a matrícula "{matricula}"')
def step_tenta_devolucao_desse_item(context, matricula):
    # RN05, RN09 - item pendente de confirmação não pode ser devolvido
    _tentar_registrar(context, context.item_devolucao, matricula)


@then('o sistema cria uma solicitacao_retirada com status "{status}" para essa matrícula')
def step_solicitacao_criada(context, status):
    # RN11 - solicitação concluída criada para o usuário da matrícula
    objeto = _objeto(context, context.item_devolucao)
    solicitacao = SolicitacaoRetirada.objects.get(
        objeto=objeto, usuario_solicitando__matricula=context.matricula_devolucao
    )
    assert solicitacao.status_solicitacao == status
    assert solicitacao.usuario_analista is not None
    assert solicitacao.usuario_analista.perfil.nome == "ADMIN_SADI"
    context.solicitacao_devolucao = solicitacao


@then("a retirada fica ligada à solicitação na mesma operação")
def step_retirada_ligada(context):
    # RN11, RN12 - retirada ligada à solicitação e ao servidor responsável
    solicitacao = context.solicitacao_devolucao
    retirada = Retirada.objects.get(solicitacao=solicitacao)
    assert retirada.objeto_id == solicitacao.objeto_id
    assert retirada.matricula_retirante == context.matricula_devolucao
    assert retirada.usuario_sadi_id == solicitacao.usuario_analista_id
    assert retirada.data_hora_retirada


@then('o sistema atualiza a situação do item para "{situacao}"')
def step_situacao_atualizada(context, situacao):
    # RN09, RN11 - ver docs/01-escopo-e-regras.md
    objeto = _objeto(context, context.item_devolucao)
    objeto.refresh_from_db()
    assert objeto.status_atual == situacao


@then("salva no histórico a matrícula \"{matricula}\", a data, a hora e o servidor responsável")
def step_historico_salvo(context, matricula):
    # RN16 - quem mudou, quando e o que mudou
    objeto = _objeto(context, context.item_devolucao)
    alteracoes = HistoricoAlteracao.objects.filter(objeto=objeto, valor_novo=matricula)
    assert alteracoes.exists()
    alteracao = alteracoes.first()
    assert alteracao.usuario.perfil.nome == "ADMIN_SADI"
    datetime.fromisoformat(alteracao.data_hora)


@then('o sistema mostra o aviso "{aviso}"')
def step_aviso_conferencia(context, aviso):
    # RN12 - aviso de conferência humana exibido na tela
    assert aviso in context.page.content()


@then("o sistema não permite concluir a devolução")
@then("o sistema não permite a operação")
def step_nao_permite(context):
    # RN11, RN16 - nenhuma alteração é gravada quando a validação falha
    objeto = _objeto(context, context.item_devolucao)
    objeto.refresh_from_db()
    assert objeto.status_atual == context.situacao_antes
    assert not SolicitacaoRetirada.objects.filter(objeto=objeto).exists()
    assert not Retirada.objects.filter(objeto=objeto).exists()
    assert not HistoricoAlteracao.objects.filter(objeto=objeto).exists()
