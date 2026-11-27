import re
from datetime import datetime, timedelta

from behave import given, then, when
from django.urls import reverse
from django.utils import timezone

from src.application.consulta_itens import listar_itens
from src.infrastructure.models import (
    HistoricoAlteracao,
    Local,
    Midia,
    Objeto,
    Perfil,
    Usuario,
)

from auxiliares import (
    abrir_consulta,
    abrir_detalhe_pela_lista,
    abrir_detalhe_pendente,
    abrir_pendentes,
    foto_data_uri,
)


def _objeto(context, descricao=None):
    if descricao:
        return Objeto.objects.get(descricao=descricao)
    return context.objeto_da_situacao


def _lembrar_item(context, objeto):
    context.item_atual = objeto.descricao
    context.objeto_atual = objeto
    context.situacao_antes = objeto.status_atual
    if objeto.status_atual == "PENDENTE_CONFIRMACAO":
        context.objeto_pendente = objeto


def _abrir_detalhe(context, objeto):
    # RN08, RN09 - a tela de status é aberta a partir do detalhe do item
    _lembrar_item(context, objeto)
    if objeto.status_atual == "PENDENTE_CONFIRMACAO":
        # RN05, RN09 - uso normal: sair da tela Início e clicar em "Ver detalhe"
        abrir_detalhe_pendente(context, objeto)
        return
    if objeto.status_atual in ("DISPONIVEL", "SOLICITADO", "RETIRADO"):
        abrir_detalhe_pela_lista(context, objeto.descricao)
        return
    context.page.goto(f"{context.base_url}{reverse('detalhe_item', args=[objeto.id_objeto])}")


def _escolher_situacao(context, opcao):
    # RN09 - apenas as opções oferecidas pela situação atual
    context.page.select_option("#situacao-nova", label=opcao)
    context.page.click("#botao-alterar-situacao")
    context.page.wait_for_load_state("networkidle")


def _forcar_situacao(context, objeto, situacao):
    # RN09 - transição enviada diretamente pelo endereço
    _lembrar_item(context, objeto)
    context.page.goto(
        f"{context.base_url}{reverse('alterar_situacao_forcada', args=[objeto.id_objeto, situacao])}"
    )


def _rotulos(texto):
    return re.findall(r'"([^"]+)"', texto)


def _ultima_alteracao(context):
    objeto = Objeto.objects.get(descricao=context.item_atual)
    alteracao = (
        HistoricoAlteracao.objects.filter(objeto=objeto, campo_alterado="status_atual")
        .order_by("id_historico")
        .last()
    )
    assert alteracao is not None
    context.alteracao_status = alteracao
    return alteracao


@given('o último registro de historico_alteracao de "{descricao}" marcou "{campo}" como "{situacao}" há {dias:d} dias')
def step_historico_solicitacao(context, descricao, campo, situacao, dias):
    # RN10, RN16 - data fixa relativa ao dia do teste, sem rotina automática
    objeto = Objeto.objects.get(descricao=descricao)
    perfil, _ = Perfil.objects.get_or_create(nome="ADMIN_SADI")
    usuario, _ = Usuario.objects.get_or_create(
        matricula="1987654",
        defaults={
            "email": "admin.sadi@ifma.edu.br",
            "nome": "Servidor SADI",
            "ativo": True,
            "perfil": perfil,
        },
    )
    usuario.set_password("Senha@123")
    usuario.perfil = perfil
    usuario.ativo = True
    usuario.save()
    HistoricoAlteracao.objects.create(
        data_hora=(timezone.now() - timedelta(days=dias)).isoformat(),
        campo_alterado=campo,
        valor_anterior="DISPONIVEL",
        valor_novo=situacao,
        usuario=usuario,
        objeto=objeto,
    )


@given('que existe um objeto com situação "{situacao}"')
def step_objeto_com_situacao(context, situacao):
    # RN09, RN10 - prepara item pendente ou recusado para a tela de status
    perfil, _ = Perfil.objects.get_or_create(nome="COMUNIDADE")
    usuario, _ = Usuario.objects.get_or_create(
        matricula="2025101001",
        defaults={
            "email": "2025101001@ifma.edu.br",
            "nome": "Usuário Comunidade",
            "ativo": True,
            "perfil": perfil,
        },
    )
    local, _ = Local.objects.get_or_create(nome="Sala 12")
    descricao = (
        "Mochila aguardando confirmação"
        if situacao == "PENDENTE_CONFIRMACAO"
        else "Objeto recusado de teste"
    )
    objeto = Objeto.objects.create(
        descricao=descricao,
        data_encontrado="2026-10-08",
        status_atual=situacao,
        local=local,
        usuario_cadastro=usuario,
        criado_em="2026-10-08T00:00:00Z",
    )
    Midia.objects.create(
        objeto=objeto,
        tipo_midia="FOTO",
        caminho_arquivo=foto_data_uri(),
        data_envio="2026-10-08T00:00:00Z",
    )
    context.objeto_da_situacao = objeto
    _lembrar_item(context, objeto)


@when('ele abre o detalhe do item "{descricao}"')
def step_abre_detalhe_item(context, descricao):
    _abrir_detalhe(context, _objeto(context, descricao))


@when("ele abre o detalhe desse item")
def step_abre_detalhe_desse_item(context):
    _abrir_detalhe(context, context.objeto_da_situacao)


@when('ele usa o botão "Alterar situação" e escolhe "{opcao}"')
def step_usa_botao_alterar(context, opcao):
    _escolher_situacao(context, opcao)


@when('ele altera a situação de "{descricao}" de "{origem}" para "{destino}"')
def step_altera_situacao_descricao(context, descricao, origem, destino):
    # RN09, RN16 - origem conferida antes da mudança
    objeto = _objeto(context, descricao)
    assert objeto.status_atual == origem
    _abrir_detalhe(context, objeto)
    _escolher_situacao(context, {"DISPONIVEL": "Disponível", "SOLICITADO": "Solicitado"}[destino])


@when('ele força a situação "{situacao}" pelo endereço para esse item')
def step_forca_situacao_desse_item(context, situacao):
    _forcar_situacao(context, context.objeto_da_situacao, situacao)


@when('ele força a situação "{situacao}" pelo endereço para o item "{descricao}"')
def step_forca_situacao_do_item(context, situacao, descricao):
    _forcar_situacao(context, _objeto(context, descricao), situacao)


@when('ele força a alteração da situação de "{descricao}" para "{situacao}" pelo endereço')
def step_forca_alteracao_comunidade(context, descricao, situacao):
    _forcar_situacao(context, _objeto(context, descricao), situacao)


@when("ele acessa a lista de itens do SADI")
def step_acessa_lista_sadi(context):
    # RN06, RN09 - a lista é aberta pelo botão da tela Início ou por "Voltar"
    abrir_consulta(context)


@when('ele navega pelos botões da tela Início até a tela "Registros pendentes", sem abrir endereço direto')
def step_navega_para_pendentes(context):
    # RN03, RN05 - uso normal: sair da tela Início pelo botão "Registros pendentes"
    abrir_pendentes(context)


@then('ele vê os botões "Confirmar registro" e "Recusar registro" ao lado do registro pendente')
def step_ve_botoes_pendente(context):
    # RN03, RN05, RN09 - os dois botões ficam no mesmo cartão do registro
    cartao = context.page.locator("article.card", has_text=context.item_atual)
    assert cartao.get_by_role("button", name="Confirmar registro").count() == 1
    assert cartao.get_by_role("button", name="Recusar registro").count() == 1


@when('ele usa o botão "Recusar registro"')
def step_usa_botao_recusar(context):
    # RN09, RN16 - recusa pelo mesmo serviço da tela de status
    cartao = context.page.locator("article.card", has_text=context.item_atual)
    cartao.get_by_role("button", name="Recusar registro").click()
    context.page.wait_for_load_state("networkidle")


@then('o registro não aparece mais na lista "Registros pendentes"')
def step_registro_fora_da_lista_pendentes(context):
    # RN05, RN09 - item recusado sai da lista de confirmação
    assert context.item_atual not in context.page.content()


@then('ele não vê o botão "Recusar registro"')
def step_nao_ve_botao_recusar(context):
    # RN03 - a ação é restrita ao ADMIN_SADI
    assert context.page.get_by_role("button", name="Recusar registro").count() == 0


@then("nenhuma mudança fica registrada em historico_alteracao")
def step_sem_alteracao_no_historico(context):
    # RN03, RN16 - tentativa negada não grava auditoria
    objeto = context.objeto_da_situacao
    assert not HistoricoAlteracao.objects.filter(objeto=objeto).exists()


@then('a situação do item passa a ser "{situacao}"')
def step_situacao_passou_a_ser(context, situacao):
    # RN09 - conferência da situação gravada no banco
    objeto = Objeto.objects.get(descricao=context.item_atual)
    objeto.refresh_from_db()
    assert objeto.status_atual == situacao


@then('a situação continua "{situacao}"')
@then('a situação do item continua "{situacao}"')
def step_situacao_continua(context, situacao):
    # RN09, RN15 - transição recusada preserva a situação, mesmo após editar a descrição
    objeto = getattr(context, "objeto_atual", None)
    if objeto is None:
        objeto = Objeto.objects.get(descricao=context.item_atual)
    objeto.refresh_from_db()
    assert objeto.status_atual == situacao
    assert context.situacao_antes == situacao


@then("o sistema não altera o item")
def step_sistema_nao_altera(context):
    # RN09 - transição forçada não altera o item
    objeto = Objeto.objects.get(descricao=context.item_atual)
    objeto.refresh_from_db()
    assert objeto.status_atual == context.situacao_antes


@then("a lista de situações oferece apenas {opcoes}")
def step_opcoes_oferecidas(context, opcoes):
    # RN09 - a tela oferece só as opções válidas para a situação atual
    oferecidas = context.page.locator("#situacao-nova option").all_text_contents()
    assert set(oferecidas) == set(_rotulos(opcoes))


@then("a lista de situações não oferece {opcoes}")
def step_opcoes_nao_oferecidas(context, opcoes):
    # RN09 - opções inválidas não aparecem na tela
    oferecidas = context.page.locator("#situacao-nova option").all_text_contents()
    assert not set(oferecidas) & set(_rotulos(opcoes))


@then('ele não vê o botão "Alterar situação"')
def step_nao_ve_botao_alterar(context):
    # RN09 - RETIRADO e RECUSADO não têm o botão
    assert context.page.locator("#botao-alterar-situacao").count() == 0
    assert "Alterar situação" not in context.page.content()


@then("o item não aparece na consulta pública")
def step_item_fora_da_consulta(context):
    # RN10 - item recusado não aparece na consulta pública
    descricao = context.item_atual
    abrir_consulta(context)
    assert descricao not in context.page.content()
    assert descricao not in [item["descricao"] for item in listar_itens("COMUNIDADE")]


@then('ele vê a mensagem "{mensagem}"')
def step_ve_mensagem(context, mensagem):
    # RN10 - alerta em texto, não apenas por cor
    assert mensagem in context.page.content()


@then('ele não vê a mensagem "{mensagem}"')
def step_nao_ve_mensagem(context, mensagem):
    # RN10 - item recente não mostra o prazo vencido
    assert mensagem not in context.page.content()


@then("o alerta aparece em texto, não apenas por cor")
def step_alerta_em_texto(context):
    # RN10 - o alerta é legível como texto
    alerta = context.page.locator("#alerta-solicitado")
    assert alerta.count() == 1
    assert "Solicitado há" in alerta.inner_text()


@then('o item "{descricao}" mostra "{texto}"')
def step_item_mostra_texto(context, descricao, texto):
    # RN10 - a lista do SADI mostra o alerta junto do item
    bloco = context.page.locator("a.list-group-item", has_text=descricao).first
    assert texto in bloco.inner_text()


@then('historico_alteracao registra "{campo}" como "{valor}"')
def step_historico_campo(context, campo, valor):
    # RN16 - campo alterado e valores registrados
    assert getattr(_ultima_alteracao(context), campo) == valor


@then('registra "{campo}" como "{valor}"')
def step_historico_valor(context, campo, valor):
    # RN16 - valor anterior e novo registrados
    assert getattr(_ultima_alteracao(context), campo) == valor


@then('registra "id_usuario" do servidor')
def step_historico_usuario(context):
    # RN16 - quem mudou
    assert _ultima_alteracao(context).usuario.perfil.nome == "ADMIN_SADI"


@then('registra "id_objeto" da garrafa')
def step_historico_objeto(context):
    # RN16 - o que foi mudado
    assert _ultima_alteracao(context).objeto_id == Objeto.objects.get(descricao=context.item_atual).id_objeto


@then("registra a data e a hora da alteração")
def step_historico_data(context):
    # RN16 - quando foi mudado
    assert datetime.fromisoformat(_ultima_alteracao(context).data_hora)


@then("o servidor nega a operação")
def step_servidor_nega(context):
    # RN03 - COMUNIDADE é bloqueada na rota, mesmo pelo endereço
    assert "/situacao/" not in context.page.url
