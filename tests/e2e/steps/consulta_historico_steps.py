from urllib.parse import urlparse

from behave import given, then, when
from django.db import connection, transaction
from django.db.utils import DatabaseError
from django.urls import reverse

from src.infrastructure.models import (
    HistoricoAlteracao,
    Objeto,
    Retirada,
    SolicitacaoRetirada,
)

from autenticacao_steps import criar_usuario
from auxiliares import ir_para_inicio


def _objeto(descricao):
    return Objeto.objects.get(descricao=descricao)


def _registro(descricao):
    return HistoricoAlteracao.objects.filter(objeto__descricao=descricao).first()


@given(
    'a retirada do item "{descricao}" registra matricula_retirante "{matricula}", '
    'id_usuario_sadi "{id_usuario}", data_hora_retirada "{data_hora}" e '
    'solicitacao_retirada "{situacao}"'
)
def step_retirada_registrada(context, descricao, matricula, id_usuario, data_hora, situacao):
    # RN11, RN13, RN14 - retirada ligada à solicitação com os campos do contrato
    objeto = _objeto(descricao)
    retirante = criar_usuario(matricula, "Senha@123", "COMUNIDADE", nome="Gustavo")
    servidor = criar_usuario(id_usuario, "Senha@123", "ADMIN_SADI", nome="Servidor SADI")
    solicitacao = SolicitacaoRetirada.objects.create(
        data_solicitacao=data_hora,
        status_solicitacao=situacao,
        objeto=objeto,
        usuario_solicitando=retirante,
        usuario_analista=servidor,
    )
    context.retirada_item = Retirada.objects.create(
        data_hora_retirada=data_hora,
        solicitacao=solicitacao,
        objeto=objeto,
        matricula_retirante=matricula,
        usuario_sadi=servidor,
    )


@given(
    'historico_alteracao registra para "{descricao}" o campo "{campo}", o valor anterior '
    '"{anterior}", o valor novo "{novo}", o usuário "{id_usuario}" e a data/hora "{data_hora}"'
)
def step_historico_registrado(context, descricao, campo, anterior, novo, id_usuario, data_hora):
    # RN16 - trilha de auditoria com quem mudou, quando e o que mudou
    usuario = criar_usuario(id_usuario, "Senha@123", "ADMIN_SADI", nome="Servidor SADI")
    HistoricoAlteracao.objects.create(
        data_hora=data_hora,
        campo_alterado=campo,
        valor_anterior=anterior,
        valor_novo=novo,
        usuario=usuario,
        objeto=_objeto(descricao),
    )


@when('ele usa o botão "Ver histórico"')
def step_usa_botao_ver_historico(context):
    # RN03, RN14 - navegação normal a partir do detalhe do item
    context.page.locator("#botao-ver-historico").click()


@then('a tela "Histórico do item" mostra o bloco "{bloco}"')
def step_tela_mostra_bloco(context, bloco):
    # RN13, RN14, RN16 - a tela é somente leitura e organizada em dois blocos
    conteudo = context.page.content()
    assert "Histórico do item" in conteudo, "tela de histórico não exibida"
    assert bloco in ("Retiradas", "Alterações")
    id_bloco = "retiradas" if bloco == "Retiradas" else "alteracoes"
    assert context.page.locator(f"#bloco-{id_bloco}").count() == 1, conteudo


@then('a tela "Histórico do item" mostra "Descrição" com "{observacoes}"')
def step_historico_mostra_descricao(context, observacoes):
    # RN08, RN17 - a descrição detalhada aparece apenas na tela restrita ao SADI
    conteudo = context.page.content()
    assert "Descrição" in conteudo, "histórico não mostra o rótulo da descrição"
    assert observacoes in conteudo, "histórico não mostra as observações do item"


@then(
    'o bloco "Retiradas" mostra a matrícula "{matricula}" em "matricula_retirante", '
    'o servidor "{servidor}" em "id_usuario_sadi", a data e a hora "{data_hora}" em '
    '"data_hora_retirada" e a situação "{situacao}" da solicitacao_retirada'
)
def step_bloco_retiradas(context, matricula, servidor, data_hora, situacao):
    # RN13, RN14 - nomes e valores do contrato na tabela de retiradas
    cabecalhos = context.page.locator("#bloco-retiradas thead th").all_inner_texts()
    for campo in (
        "matricula_retirante",
        "id_usuario_sadi",
        "data_hora_retirada",
        "status_solicitacao",
    ):
        assert campo in cabecalhos
    celulas = context.page.locator("#bloco-retiradas tbody tr").first.locator("td").all_inner_texts()
    assert celulas[0] == matricula
    assert servidor in celulas[1]
    assert celulas[2] == data_hora
    assert celulas[3] == situacao


@then('a tela "Histórico do item" é somente leitura')
def step_historico_somente_leitura(context):
    # RN14, RN16 - nenhuma ação de editar, apagar ou salvar é oferecida
    assert context.page.locator("form, input, textarea, select").count() == 0
    conteudo = context.page.content()
    for acao in ("Editar", "Excluir", "Apagar", "Salvar"):
        assert acao not in conteudo


@then(
    'o bloco "Alterações" mostra o campo "{campo}", o valor anterior "{anterior}", '
    'o valor novo "{novo}", o usuário "{usuario}" e a data/hora "{data_hora}"'
)
def step_bloco_alteracoes(context, campo, anterior, novo, usuario, data_hora):
    # RN16 - campo, valores, usuário e data/hora da alteração
    cabecalhos = context.page.locator("#bloco-alteracoes thead th").all_inner_texts()
    for rotulo in ("campo_alterado", "valor_anterior", "valor_novo", "id_usuario", "data_hora"):
        assert rotulo in cabecalhos
    celulas = context.page.locator("#bloco-alteracoes tbody tr").first.locator("td").all_inner_texts()
    assert celulas[0] == campo
    assert celulas[1] == anterior
    assert celulas[2] == novo
    assert usuario in celulas[3]
    assert celulas[4] == data_hora


@then('o histórico do item mostra a data/hora "{data_hora}"')
def step_historico_mostra_data_hora(context, data_hora):
    # RN16, RN18 - a data/hora exibida já vem convertida para Brasília
    celulas = context.page.locator("#bloco-alteracoes tbody tr").first.locator("td").all_inner_texts()
    assert celulas[4] == data_hora


@then('a tela "Histórico do item" não mostra a data/hora "{data_hora}"')
def step_historico_nao_mostra_data_hora(context, data_hora):
    # RN18 - a representação UTC não aparece na tela
    assert data_hora not in context.page.content()


@then('a alteração de "{data_antiga}" aparece depois da alteração de "{data_recente}"')
def step_ordem_alteracoes(context, data_antiga, data_recente):
    # RN16 - a trilha vem da mais recente para a mais antiga
    linhas = context.page.locator("#bloco-alteracoes tbody tr").all_inner_texts()
    indice_recente = next(i for i, linha in enumerate(linhas) if data_recente in linha)
    indice_antiga = next(i for i, linha in enumerate(linhas) if data_antiga in linha)
    assert indice_recente < indice_antiga


@then('ele não vê o botão "Ver histórico"')
def step_nao_ve_botao_ver_historico(context):
    # RN03, RN14 - a ação de histórico não aparece para a comunidade
    assert context.page.locator("#botao-ver-historico").count() == 0
    assert "Ver histórico" not in context.page.content()


@when('ele força o endereço da tela "Histórico do item" para o item "{descricao}"')
def step_forca_endereco_historico(context, descricao):
    # RN03, RN14 - cenário negativo: endereço aberto diretamente, sem botão
    url = reverse("historico_item", args=[_objeto(descricao).id_objeto])
    context.page.goto(f"{context.base_url}{url}")


@when('alguém tenta abrir o histórico do item "{descricao}" sem ter entrado no sistema')
def step_abre_historico_sem_login(context, descricao):
    # RN01, RN03 - tentativa de acesso sem sessão autenticada
    url = reverse("historico_item", args=[_objeto(descricao).id_objeto])
    context.page.goto(f"{context.base_url}{url}")


@when('alguém tenta executar UPDATE em historico_alteracao para o item "{descricao}"')
def step_tenta_update_historico(context, descricao):
    # RN16 - UPDATE direto no banco deve ser abortado pelo gatilho
    registro = _registro(descricao)
    assert registro is not None
    context.registro_historico = registro
    context.erro_banco = None
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE historico_alteracao SET valor_novo = 'ADULTERADO' "
                    "WHERE id_historico = %s",
                    [registro.id_historico],
                )
    except DatabaseError as erro:
        context.erro_banco = erro
    else:
        raise AssertionError("UPDATE em historico_alteracao deveria falhar")


@when('alguém tenta executar DELETE em historico_alteracao para o item "{descricao}"')
def step_tenta_delete_historico(context, descricao):
    # RN16 - DELETE direto no banco deve ser abortado pelo gatilho
    registro = _registro(descricao)
    assert registro is not None
    context.erro_banco = None
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM historico_alteracao WHERE id_historico = %s",
                    [registro.id_historico],
                )
    except DatabaseError as erro:
        context.erro_banco = erro
    else:
        raise AssertionError("DELETE em historico_alteracao deveria falhar")


@then("o banco rejeita a operação")
def step_banco_rejeita(context):
    # RN16 - a operação foi abortada no banco, não apenas na tela
    assert context.erro_banco is not None


@then("o registro original permanece inalterado")
def step_registro_original(context):
    # RN16 - o histórico continua com os valores originais após UPDATE e DELETE
    registro = context.registro_historico
    registro.refresh_from_db()
    assert registro.campo_alterado == "status_atual"
    assert registro.valor_anterior == "SOLICITADO"
    assert registro.valor_novo == "RETIRADO"
    assert HistoricoAlteracao.objects.filter(id_historico=registro.id_historico).exists()


def _linhas_lista_geral(context):
    return context.page.locator("#lista-historico-geral tbody tr").all_inner_texts()


@then('a tela Início mostra o botão "{botao}" ao lado de "{referencia}"')
def step_botao_inicio_ao_lado(context, botao, referencia):
    # RN03, RN14 - os botões administrativos ficam juntos e visíveis somente ao SADI
    nomes = [texto.strip() for texto in context.page.locator("#botoes-inicio > a").all_inner_texts()]
    assert botao in nomes, nomes
    assert referencia in nomes, nomes
    assert abs(nomes.index(botao) - nomes.index(referencia)) == 1, nomes


@when('ele usa o botão "{botao}" na tela Início')
def step_usa_botao_na_inicio(context, botao):
    # RN03, RN14 - a navegação normal parte dos botões da tela Início
    ir_para_inicio(context)
    context.page.get_by_role("button", name=botao, exact=True).click()


@then('a tela "Consultar histórico" mostra a lista de itens com histórico')
def step_tela_geral_mostra_lista(context):
    # RN14, RN16 - a tela geral apresenta somente leitura os itens modificados
    assert context.page.locator("#titulo-consulta-historico").inner_text() == "Consultar histórico"
    assert context.page.locator("#lista-historico-geral").count() == 1
    assert _linhas_lista_geral(context)


@then('a tela "Consultar histórico" não oferece ações de editar, apagar ou salvar dados')
def step_tela_geral_somente_leitura(context):
    # RN14, RN16 - a listagem não oferece escrita; apenas a pesquisa é permitida
    assert context.page.locator('form[method="post"]').count() == 0
    for acao in ("Editar", "Excluir", "Apagar", "Salvar"):
        assert acao not in context.page.content()


@then('a lista "Consultar histórico" mostra o item "{descricao}" com situação "{situacao}"')
def step_lista_geral_mostra_item(context, descricao, situacao):
    # RN14, RN16 - a situação aparece em texto para itens em qualquer situação
    linhas = context.page.locator("#lista-historico-geral tbody tr", has_text=descricao)
    assert linhas.count() == 1
    assert situacao in linhas.first.inner_text()


@then('o item "{primeiro}" aparece antes do item "{segundo}" na lista "Consultar histórico"')
def step_ordem_lista_geral(context, primeiro, segundo):
    # RN16 - a lista vai da modificação mais recente para a mais antiga
    linhas = _linhas_lista_geral(context)
    indice_primeiro = next(i for i, linha in enumerate(linhas) if primeiro in linha)
    indice_segundo = next(i for i, linha in enumerate(linhas) if segundo in linha)
    assert indice_primeiro < indice_segundo, linhas


@then('a lista "Consultar histórico" não mostra o item "{descricao}"')
def step_lista_geral_nao_mostra_item(context, descricao):
    # RN14, RN16 - item sem registro em historico_alteracao não entra na lista
    assert all(descricao not in linha for linha in _linhas_lista_geral(context))


@when('ele pesquisa pelo nome do objeto "{descricao}" na tela "Consultar histórico"')
def step_pesquisa_lista_geral(context, descricao):
    # RN14, RN18 - a barra de pesquisa filtra pelo nome/descrição do objeto
    context.page.locator("#campo-pesquisa-historico").fill(descricao)
    context.page.locator("#botao-pesquisar-historico").click()


@then('a lista "Consultar histórico" mostra apenas o item "{descricao}"')
def step_lista_geral_apenas_item(context, descricao):
    # RN14, RN18 - a pesquisa deixa na lista somente o objeto correspondente
    linhas = _linhas_lista_geral(context)
    assert len(linhas) == 1, linhas
    assert descricao in linhas[0]


@when('ele abre o histórico do item "{descricao}" na lista "Consultar histórico"')
def step_abre_historico_pela_lista(context, descricao):
    # RN03, RN14 - cada item da lista abre o histórico individual do objeto
    linha = context.page.locator("#lista-historico-geral tbody tr", has_text=descricao)
    link = linha.get_by_role("link", name="Ver histórico")
    assert "origem=historico" in (link.get_attribute("href") or "")
    link.click()


@then('ele vê o botão "Ver histórico"')
def step_ve_botao_ver_historico(context):
    # RN03, RN14 - o botão do histórico individual continua no detalhe do item
    assert context.page.locator("#botao-ver-historico").count() == 1


@then('ele não vê o botão "{botao}" na tela Início')
def step_nao_ve_botao_na_inicio(context, botao):
    # RN03, RN14 - a comunidade não vê os botões administrativos na tela Início
    ir_para_inicio(context)
    assert context.page.get_by_role("button", name=botao, exact=True).count() == 0
    assert botao not in context.page.content()


@when('ele força o endereço da tela "Consultar histórico"')
def step_forca_endereco_lista_geral(context):
    # RN03, RN14 - cenário negativo: endereço aberto diretamente, sem botão
    url = reverse("consulta_historico_geral")
    context.page.goto(f"{context.base_url}{url}")


def _caminho_atual(context):
    return urlparse(context.page.url).path


@when('ele clica no botão "Voltar" na tela "Histórico do item"')
def step_clica_voltar_no_historico(context):
    # RN14, RN18 - o clique usa o destino calculado pelo servidor
    botao = context.page.locator("#botao-voltar-historico")
    assert botao.count() == 1
    assert botao.inner_text().strip() == "Voltar"
    botao.click()


@then('ele volta para a tela "Consultar histórico"')
def step_volta_para_lista_geral(context):
    # RN14, RN18 - origem=historico leva de volta à tela geral
    assert _caminho_atual(context) == reverse("consulta_historico_geral")
    assert context.page.locator("#titulo-consulta-historico").inner_text() == "Consultar histórico"


@then('ele volta para o detalhe do item "{descricao}"')
def step_volta_para_detalhe_do_item(context, descricao):
    # RN14, RN18 - sem a origem da tela geral, o retorno é o detalhe do item
    item = _objeto(descricao)
    assert _caminho_atual(context) == reverse("detalhe_item", args=[item.id_objeto])
    assert descricao in context.page.content()
